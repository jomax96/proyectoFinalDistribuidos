from flask import Flask, jsonify, request
from flask_cors import CORS
from prometheus_client import make_wsgi_app, Counter
from werkzeug.middleware.dispatcher import DispatcherMiddleware
import pika
import json
import os
import logging
import threading
import time

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Métricas
NOTIFICATIONS_SENT = Counter('notifications_sent_total', 'Total notifications sent', ['type'])

# Agregar métricas
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {
    '/metrics': make_wsgi_app()
})

RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'rabbitmq')
RABBITMQ_PORT = int(os.getenv('RABBITMQ_PORT', 5672))

class NotificationService:
    def __init__(self):
        self.connection = None
        self.channel = None
        self._connect()
    
    def _connect(self):
        """Conectar a RabbitMQ"""
        try:
            self.connection = pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=RABBITMQ_HOST,
                    port=RABBITMQ_PORT,
                    heartbeat=600,
                    blocked_connection_timeout=300
                )
            )
            self.channel = self.connection.channel()
            self.channel.queue_declare(queue='notificaciones', durable=True)
            logger.info("Conectado a RabbitMQ exitosamente")
        except Exception as e:
            logger.warning(f"No se pudo conectar a RabbitMQ: {e}")
            self.connection = None
            self.channel = None
    
    def is_connected(self):
        """Verificar conexión"""
        return self.connection is not None and not self.connection.is_closed
    
    def process_notification(self, notification_data):
        """Procesar notificación (simular envío)"""
        notification_type = notification_data.get('type', 'unknown')
        
        # Simular envío de notificación
        if notification_type == 'reserva_creada':
            reserva = notification_data.get('reserva', {})
            logger.info(f"📧 Enviando notificación de reserva creada: {reserva.get('id')}")
            # Aquí se enviaría un email/SMS real
            # Por ahora solo logueamos
            NOTIFICATIONS_SENT.labels(type='reserva_creada').inc()
            return True
        
        return False
    
    def start_consumer(self):
        """Iniciar consumidor de mensajes"""
        def consume():
            while True:
                try:
                    if not self.is_connected():
                        self._connect()
                        time.sleep(5)
                        continue
                    
                    method, properties, body = self.channel.basic_get(
                        queue='notificaciones',
                        auto_ack=False
                    )
                    
                    if method:
                        try:
                            notification_data = json.loads(body)
                            if self.process_notification(notification_data):
                                self.channel.basic_ack(delivery_tag=method.delivery_tag)
                            else:
                                self.channel.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                        except Exception as e:
                            logger.error(f"Error al procesar notificación: {e}")
                            self.channel.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                    else:
                        time.sleep(1)
                        
                except pika.exceptions.AMQPConnectionError:
                    logger.warning("Conexión perdida, reintentando...")
                    self.connection = None
                    time.sleep(5)
                except Exception as e:
                    logger.error(f"Error en consumidor: {e}")
                    time.sleep(5)
        
        thread = threading.Thread(target=consume, daemon=True)
        thread.start()
        logger.info("Consumidor de notificaciones iniciado")

notification_service = NotificationService()

@app.route('/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({
        'status': 'healthy',
        'service': 'notifications',
        'rabbitmq': 'connected' if notification_service.is_connected() else 'disconnected'
    }), 200

@app.route('/api/notifications/test', methods=['POST'])
def send_test_notification():
    """Endpoint para enviar notificaciones de prueba"""
    data = request.json
    if notification_service.process_notification(data):
        return jsonify({'message': 'Notificación enviada'}), 200
    return jsonify({'error': 'Error al enviar notificación'}), 400

# Iniciar consumidor al arrancar
if __name__ == '__main__':
    notification_service.start_consumer()
    app.run(host='0.0.0.0', port=5001, debug=False)

