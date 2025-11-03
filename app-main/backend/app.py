from flask import Flask, request, jsonify
from flask_cors import CORS
from prometheus_client import make_wsgi_app, Counter, Histogram, Gauge
from werkzeug.middleware.dispatcher import DispatcherMiddleware
import os
import redis
import pika
import json
import logging
from datetime import datetime
from models import db, Reserva, Restaurante, Cliente
from cache_manager import CacheManager
from queue_manager import QueueManager
from database_manager import DatabaseManager

app = Flask(__name__)
CORS(app)

# Configuración
app.config['SQLALCHEMY_DATABASE_URI'] = (
    f"postgresql://{os.getenv('DB_USER', 'reservas_user')}:"
    f"{os.getenv('DB_PASSWORD', 'reservas_pass')}@"
    f"{os.getenv('DB_HOST', 'postgres')}:"
    f"{os.getenv('DB_PORT', '5432')}/"
    f"{os.getenv('DB_NAME', 'reservas_db')}"
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializar base de datos
db.init_app(app)

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Inicializar managers
cache_manager = CacheManager()
queue_manager = QueueManager()
db_manager = DatabaseManager()
db_manager.init_app(app)

# Métricas Prometheus
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_LATENCY = Histogram('http_request_duration_seconds', 'HTTP request latency')
DB_STATUS = Gauge('database_available', 'Database availability (1=up, 0=down)')
CACHE_HITS = Counter('cache_hits_total', 'Total cache hits')
CACHE_MISSES = Counter('cache_misses_total', 'Total cache misses')
QUEUE_SIZE = Gauge('queue_size', 'Number of messages in queue')

# Agregar métricas a Flask
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {
    '/metrics': make_wsgi_app()
})

# Middleware para métricas
@app.before_request
def before_request():
    request.start_time = datetime.now()

@app.after_request
def after_request(response):
    duration = (datetime.now() - request.start_time).total_seconds()
    REQUEST_LATENCY.observe(duration)
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.endpoint or 'unknown',
        status=response.status_code
    ).inc()
    return response

# Health check
@app.route('/health', methods=['GET'])
def health():
    """Endpoint de salud para balanceador de carga"""
    db_status = db_manager.check_connection()
    DB_STATUS.set(1 if db_status else 0)
    
    return jsonify({
        'status': 'healthy',
        'node_id': os.getenv('NODE_ID', 'unknown'),
        'database': 'connected' if db_status else 'disconnected',
        'cache': 'connected' if cache_manager.is_connected() else 'disconnected',
        'queue': 'connected' if queue_manager.is_connected() else 'disconnected'
    }), 200

# Crear tablas al iniciar (usando with app.app_context())
def create_tables():
    try:
        with app.app_context():
            db.create_all()
            logger.info("Tablas creadas exitosamente")
    except Exception as e:
        logger.error(f"Error al crear tablas: {e}")

# Ejecutar al iniciar
create_tables()

# RESTAURANTES
@app.route('/api/restaurantes', methods=['GET'])
def get_restaurantes():
    """Obtener lista de restaurantes con caché"""
    cache_key = 'restaurantes:list'
    
    # Intentar obtener de caché
    cached = cache_manager.get(cache_key)
    if cached:
        CACHE_HITS.inc()
        return jsonify(cached), 200
    
    CACHE_MISSES.inc()
    
    # Si no está en caché, intentar obtener de BD
    try:
        restaurantes = db_manager.get_all_restaurantes()
        result = [r.to_dict() for r in restaurantes]
        cache_manager.set(cache_key, result, ttl=300)  # Cache por 5 minutos
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error al obtener restaurantes: {e}")
        # Intentar obtener de caché aunque esté expirado
        stale_cache = cache_manager.get(cache_key, allow_stale=True)
        if stale_cache:
            return jsonify(stale_cache), 200
        return jsonify({'error': 'Servicio temporalmente no disponible'}), 503

@app.route('/api/restaurantes', methods=['POST'])
def create_restaurante():
    """Crear nuevo restaurante"""
    data = request.json
    
    try:
        restaurante = Restaurante(
            nombre=data['nombre'],
            direccion=data['direccion'],
            telefono=data.get('telefono', ''),
            capacidad=data.get('capacidad', 50)
        )
        db_manager.create_restaurante(restaurante)
        
        # Invalidar caché
        cache_manager.delete('restaurantes:list')
        
        return jsonify(restaurante.to_dict()), 201
    except Exception as e:
        logger.error(f"Error al crear restaurante: {e}")
        return jsonify({'error': str(e)}), 400

# RESERVAS
@app.route('/api/reservas', methods=['GET'])
def get_reservas():
    """Obtener reservas con caché"""
    restaurante_id = request.args.get('restaurante_id')
    cache_key = f'reservas:list:{restaurante_id or "all"}'
    
    # Intentar obtener de caché
    cached = cache_manager.get(cache_key)
    if cached:
        CACHE_HITS.inc()
        return jsonify(cached), 200
    
    CACHE_MISSES.inc()
    
    try:
        if restaurante_id:
            reservas = db_manager.get_reservas_by_restaurante(int(restaurante_id))
        else:
            reservas = db_manager.get_all_reservas()
        
        result = [r.to_dict() for r in reservas]
        cache_manager.set(cache_key, result, ttl=60)  # Cache por 1 minuto
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error al obtener reservas: {e}")
        stale_cache = cache_manager.get(cache_key, allow_stale=True)
        if stale_cache:
            return jsonify(stale_cache), 200
        return jsonify({'error': 'Servicio temporalmente no disponible'}), 503

@app.route('/api/reservas', methods=['POST'])
def create_reserva():
    """Crear nueva reserva con escritura asíncrona"""
    data = request.json
    
    try:
        # Validar datos
        restaurante_id = data.get('restaurante_id')
        cliente_id = data.get('cliente_id')
        fecha = data.get('fecha')
        hora = data.get('hora')
        num_personas = data.get('num_personas', 2)
        
        if not all([restaurante_id, cliente_id, fecha, hora]):
            return jsonify({'error': 'Datos incompletos'}), 400
        
        # Crear objeto reserva (sin guardar aún)
        reserva_data = {
            'restaurante_id': int(restaurante_id),
            'cliente_id': int(cliente_id),
            'fecha': fecha,
            'hora': hora,
            'num_personas': num_personas,
            'estado': 'pendiente'
        }
        
        # Guardar primero en caché (respuesta inmediata)
        reserva_temp = Reserva(**reserva_data)
        reserva_dict = reserva_temp.to_dict()
        reserva_dict['id'] = cache_manager.generate_temp_id()  # ID temporal
        
        cache_key = f"reserva:temp:{reserva_dict['id']}"
        cache_manager.set(cache_key, reserva_dict, ttl=3600)  # 1 hora
        
        # Intentar escribir a BD de forma síncrona primero
        db_available = db_manager.check_connection()
        
        if db_available:
            try:
                # Guardar en BD
                db_manager.create_reserva(reserva_data)
                # Invalidar caché de reservas
                cache_manager.delete('reservas:list')
                cache_manager.delete(f'reservas:list:{restaurante_id}')
            except Exception as e:
                logger.warning(f"Error al escribir en BD, encolando: {e}")
                db_available = False
        
        # Si BD no está disponible, encolar
        if not db_available:
            queue_manager.enqueue_reserva(reserva_data)
            QUEUE_SIZE.inc()
            logger.info(f"Reserva encolada: {reserva_dict['id']}")
        
        # Notificar al microservicio de notificaciones (asíncrono)
        try:
            queue_manager.enqueue_notification({
                'type': 'reserva_creada',
                'reserva': reserva_dict,
                'timestamp': datetime.now().isoformat()
            })
        except Exception as e:
            logger.error(f"Error al encolar notificación: {e}")
        
        return jsonify(reserva_dict), 201
        
    except Exception as e:
        logger.error(f"Error al crear reserva: {e}")
        return jsonify({'error': str(e)}), 400

@app.route('/api/reservas/<int:reserva_id>', methods=['GET'])
def get_reserva(reserva_id):
    """Obtener reserva por ID"""
    cache_key = f'reserva:{reserva_id}'
    
    cached = cache_manager.get(cache_key)
    if cached:
        CACHE_HITS.inc()
        return jsonify(cached), 200
    
    CACHE_MISSES.inc()
    
    try:
        reserva = db_manager.get_reserva_by_id(reserva_id)
        if reserva:
            result = reserva.to_dict()
            cache_manager.set(cache_key, result, ttl=300)
            return jsonify(result), 200
        else:
            # Buscar en caché de temporales
            temp_cache = cache_manager.get(f'reserva:temp:{reserva_id}')
            if temp_cache:
                return jsonify(temp_cache), 200
            return jsonify({'error': 'Reserva no encontrada'}), 404
    except Exception as e:
        logger.error(f"Error al obtener reserva: {e}")
        temp_cache = cache_manager.get(f'reserva:temp:{reserva_id}')
        if temp_cache:
            return jsonify(temp_cache), 200
        return jsonify({'error': 'Servicio temporalmente no disponible'}), 503

# CLIENTES
@app.route('/api/clientes', methods=['POST'])
def create_cliente():
    """Crear nuevo cliente"""
    data = request.json
    
    try:
        cliente = Cliente(
            nombre=data['nombre'],
            email=data.get('email', ''),
            telefono=data.get('telefono', '')
        )
        db_manager.create_cliente(cliente)
        return jsonify(cliente.to_dict()), 201
    except Exception as e:
        logger.error(f"Error al crear cliente: {e}")
        return jsonify({'error': str(e)}), 400

@app.route('/api/clientes', methods=['GET'])
def get_clientes():
    """Obtener lista de clientes"""
    cache_key = 'clientes:list'
    
    cached = cache_manager.get(cache_key)
    if cached:
        CACHE_HITS.inc()
        return jsonify(cached), 200
    
    CACHE_MISSES.inc()
    
    try:
        clientes = db_manager.get_all_clientes()
        result = [c.to_dict() for c in clientes]
        cache_manager.set(cache_key, result, ttl=300)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error al obtener clientes: {e}")
        stale_cache = cache_manager.get(cache_key, allow_stale=True)
        if stale_cache:
            return jsonify(stale_cache), 200
        return jsonify({'error': 'Servicio temporalmente no disponible'}), 503

# RECOMENDACIONES
@app.route('/api/recomendaciones/<int:cliente_id>', methods=['GET'])
def get_recomendaciones(cliente_id):
    """Obtener recomendaciones del microservicio"""
    import requests
    
    recommendations_url = os.getenv('RECOMMENDATIONS_SERVICE_URL', 'http://recommendations-service:5002')
    
    try:
        response = requests.get(
            f"{recommendations_url}/recommendations/{cliente_id}",
            timeout=5
        )
        if response.status_code == 200:
            return jsonify(response.json()), 200
        else:
            return jsonify({'error': 'Servicio de recomendaciones no disponible'}), 503
    except Exception as e:
        logger.error(f"Error al obtener recomendaciones: {e}")
        return jsonify({'error': 'Servicio de recomendaciones no disponible'}), 503

if __name__ == '__main__':
    with app.app_context():
        try:
            db.create_all()
        except Exception as e:
            logger.warning(f"No se pudieron crear las tablas: {e}")
    
    app.run(host='0.0.0.0', port=5000, debug=False)

