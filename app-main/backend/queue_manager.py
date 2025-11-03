import pika
import json
import os
import logging

logger = logging.getLogger(__name__)

class QueueManager:
    def __init__(self):
        self.connection = None
        self.channel = None
        self.host = os.getenv('RABBITMQ_HOST', 'rabbitmq')
        self.port = int(os.getenv('RABBITMQ_PORT', 5672))
        self._connect()
    
    def _connect(self):
        """Conectar a RabbitMQ"""
        try:
            self.connection = pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=self.host,
                    port=self.port,
                    heartbeat=600,
                    blocked_connection_timeout=300
                )
            )
            self.channel = self.connection.channel()
            
            # Declarar colas
            self.channel.queue_declare(queue='reservas', durable=True)
            self.channel.queue_declare(queue='notificaciones', durable=True)
            
            logger.info("Conectado a RabbitMQ exitosamente")
        except Exception as e:
            logger.warning(f"No se pudo conectar a RabbitMQ: {e}")
            self.connection = None
            self.channel = None
    
    def is_connected(self):
        """Verificar si RabbitMQ está conectado"""
        return self.connection is not None and not self.connection.is_closed
    
    def _ensure_connection(self):
        """Asegurar que hay conexión"""
        if not self.is_connected():
            self._connect()
    
    def enqueue_reserva(self, reserva_data):
        """Encolar reserva para escritura asíncrona"""
        if not self.is_connected():
            logger.error("RabbitMQ no está conectado, no se puede encolar")
            return False
        
        try:
            self.channel.basic_publish(
                exchange='',
                routing_key='reservas',
                body=json.dumps(reserva_data, default=str),
                properties=pika.BasicProperties(
                    delivery_mode=2,  # Hacer mensaje persistente
                )
            )
            logger.info(f"Reserva encolada: {reserva_data}")
            return True
        except Exception as e:
            logger.error(f"Error al encolar reserva: {e}")
            return False
    
    def enqueue_notification(self, notification_data):
        """Encolar notificación"""
        if not self.is_connected():
            logger.warning("RabbitMQ no está conectado, notificación no encolada")
            return False
        
        try:
            self._ensure_connection()
            self.channel.basic_publish(
                exchange='',
                routing_key='notificaciones',
                body=json.dumps(notification_data, default=str),
                properties=pika.BasicProperties(
                    delivery_mode=2,
                )
            )
            logger.info(f"Notificación encolada: {notification_data.get('type')}")
            return True
        except Exception as e:
            logger.error(f"Error al encolar notificación: {e}")
            return False

