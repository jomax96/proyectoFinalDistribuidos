"""
Worker que procesa la cola de RabbitMQ para escribir reservas a la BD
Continúa funcionando aunque la BD esté caída (reintenta periódicamente)
"""
import pika
import json
import os
import time
import logging
import sys
sys.path.insert(0, '/app')

from app import app
from database_manager import DatabaseManager

db_manager = DatabaseManager()
db_manager.init_app(app)
from models import db, Reserva
from datetime import datetime

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'rabbitmq')
RABBITMQ_PORT = int(os.getenv('RABBITMQ_PORT', 5672))
MAX_RETRIES = 3
RETRY_DELAY = 5  # segundos

def process_reserva(reserva_data):
    """Procesar una reserva desde la cola"""
    retries = 0
    
    while retries < MAX_RETRIES:
        # Verificar si BD está disponible
        if not db_manager.check_connection():
            logger.warning(f"BD no disponible, reintentando en {RETRY_DELAY}s...")
            time.sleep(RETRY_DELAY)
            retries += 1
            continue
        
        # Intentar guardar en BD
        try:
            with app.app_context():
                from datetime import datetime as dt
                reserva = Reserva(
                    restaurante_id=int(reserva_data['restaurante_id']),
                    cliente_id=int(reserva_data['cliente_id']),
                    fecha=dt.strptime(reserva_data['fecha'], '%Y-%m-%d').date(),
                    hora=reserva_data['hora'],
                    num_personas=reserva_data.get('num_personas', 2),
                    estado=reserva_data.get('estado', 'pendiente')
                )
                db.session.add(reserva)
                db.session.commit()
                logger.info(f"Reserva procesada exitosamente: {reserva.id}")
                return True
        except Exception as e:
            logger.error(f"Error al procesar reserva (intento {retries + 1}): {e}")
            retries += 1
            if retries < MAX_RETRIES:
                time.sleep(RETRY_DELAY)
    
    logger.error(f"No se pudo procesar reserva después de {MAX_RETRIES} intentos")
    return False

def callback(ch, method, properties, body):
    """Callback para procesar mensajes de la cola"""
    try:
        reserva_data = json.loads(body)
        logger.info(f"Procesando reserva de la cola: {reserva_data}")
        
        if process_reserva(reserva_data):
            ch.basic_ack(delivery_tag=method.delivery_tag)
        else:
            # Reintentar más tarde (no hacer ACK, el mensaje volverá a la cola)
            logger.warning("Reserva no procesada, se reintentará más tarde")
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
    except Exception as e:
        logger.error(f"Error al procesar mensaje: {e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

def start_worker():
    """Iniciar el worker"""
    logger.info("Iniciando worker de reservas...")
    
    while True:
        try:
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=RABBITMQ_HOST,
                    port=RABBITMQ_PORT,
                    heartbeat=600,
                    blocked_connection_timeout=300
                )
            )
            channel = connection.channel()
            
            # Asegurar que la cola existe
            channel.queue_declare(queue='reservas', durable=True)
            
            # Configurar prefetch para procesar un mensaje a la vez
            channel.basic_qos(prefetch_count=1)
            
            # Configurar consumer
            channel.basic_consume(
                queue='reservas',
                on_message_callback=callback
            )
            
            logger.info("Worker listo, esperando mensajes...")
            channel.start_consuming()
            
        except pika.exceptions.AMQPConnectionError:
            logger.warning(f"No se pudo conectar a RabbitMQ, reintentando en {RETRY_DELAY}s...")
            time.sleep(RETRY_DELAY)
        except KeyboardInterrupt:
            logger.info("Deteniendo worker...")
            if 'channel' in locals():
                channel.stop_consuming()
            if 'connection' in locals():
                connection.close()
            break
        except Exception as e:
            logger.error(f"Error en worker: {e}")
            time.sleep(RETRY_DELAY)

if __name__ == '__main__':
    start_worker()

