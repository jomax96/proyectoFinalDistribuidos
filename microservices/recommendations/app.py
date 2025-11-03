from flask import Flask, jsonify
from flask_cors import CORS
from prometheus_client import make_wsgi_app, Counter, Histogram
from werkzeug.middleware.dispatcher import DispatcherMiddleware
import os
import redis
import logging
from datetime import datetime, timedelta

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Métricas
RECOMMENDATIONS_GENERATED = Counter('recommendations_generated_total', 'Total recommendations generated')
RECOMMENDATION_LATENCY = Histogram('recommendation_duration_seconds', 'Time to generate recommendations')

app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {
    '/metrics': make_wsgi_app()
})

# Configuración Redis
REDIS_HOST = os.getenv('REDIS_HOST', 'redis')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))

redis_client = None

def get_redis():
    """Obtener conexión a Redis"""
    global redis_client
    if redis_client is None:
        try:
            redis_client = redis.Redis(
                host=REDIS_HOST,
                port=REDIS_PORT,
                decode_responses=True,
                socket_connect_timeout=5
            )
            redis_client.ping()
            logger.info("Conectado a Redis")
        except Exception as e:
            logger.warning(f"No se pudo conectar a Redis: {e}")
            redis_client = None
    return redis_client

@app.route('/health', methods=['GET'])
def health():
    """Health check"""
    redis_conn = get_redis()
    return jsonify({
        'status': 'healthy',
        'service': 'recommendations',
        'redis': 'connected' if redis_conn else 'disconnected'
    }), 200

@app.route('/recommendations/<int:cliente_id>', methods=['GET'])
def get_recommendations(cliente_id):
    """Generar recomendaciones para un cliente"""
    with RECOMMENDATION_LATENCY.time():
        try:
            cache_key = f'recommendations:{cliente_id}'
            
            # Intentar obtener de caché
            redis_conn = get_redis()
            if redis_conn:
                try:
                    cached = redis_conn.get(cache_key)
                    if cached:
                        import json
                        return jsonify(json.loads(cached)), 200
                except:
                    pass
            
            # Generar recomendaciones (algoritmo simple)
            recommendations = generate_recommendations(cliente_id)
            
            # Guardar en caché
            if redis_conn:
                try:
                    import json
                    redis_conn.setex(cache_key, 3600, json.dumps(recommendations))  # 1 hora
                except:
                    pass
            
            RECOMMENDATIONS_GENERATED.inc()
            return jsonify(recommendations), 200
            
        except Exception as e:
            logger.error(f"Error al generar recomendaciones: {e}")
            return jsonify({'error': 'Error al generar recomendaciones'}), 500

def generate_recommendations(cliente_id):
    """Generar recomendaciones basadas en preferencias"""
    # Algoritmo simple de recomendación
    # En producción, esto usaría machine learning o análisis más complejo
    
    # Restaurantes recomendados (simulado)
    restaurantes_recomendados = [
        {
            'id': 1,
            'nombre': 'Restaurante Italiano',
            'razon': 'Basado en tus reservas anteriores',
            'puntuacion': 4.8
        },
        {
            'id': 2,
            'nombre': 'Café Gourmet',
            'razon': 'Popular entre clientes similares',
            'puntuacion': 4.6
        },
        {
            'id': 3,
            'nombre': 'Steakhouse Premium',
            'razon': 'Nuevo en tu zona',
            'puntuacion': 4.7
        }
    ]
    
    return {
        'cliente_id': cliente_id,
        'recomendaciones': restaurantes_recomendados,
        'generado_en': datetime.now().isoformat()
    }

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=False)

