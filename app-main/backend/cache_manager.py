import redis
import json
import os
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class CacheManager:
    def __init__(self):
        self.redis_client = None
        self.host = os.getenv('REDIS_HOST', 'redis')
        self.port = int(os.getenv('REDIS_PORT', 6379))
        self._connect()
        self.temp_id_counter = 1000000  # IDs temporales grandes para evitar conflictos
    
    def _connect(self):
        """Conectar a Redis"""
        try:
            self.redis_client = redis.Redis(
                host=self.host,
                port=self.port,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5
            )
            # Test connection
            self.redis_client.ping()
            logger.info("Conectado a Redis exitosamente")
        except Exception as e:
            logger.warning(f"No se pudo conectar a Redis: {e}")
            self.redis_client = None
    
    def is_connected(self):
        """Verificar si Redis está conectado"""
        if not self.redis_client:
            return False
        try:
            self.redis_client.ping()
            return True
        except:
            return False
    
    def get(self, key, allow_stale=False):
        """Obtener valor de caché"""
        if not self.is_connected():
            return None
        
        try:
            value = self.redis_client.get(key)
            if value:
                return json.loads(value)
            
            # Si allow_stale, intentar obtener con prefijo stale
            if allow_stale:
                stale_value = self.redis_client.get(f"stale:{key}")
                if stale_value:
                    return json.loads(stale_value)
            
            return None
        except Exception as e:
            logger.error(f"Error al obtener de caché {key}: {e}")
            return None
    
    def set(self, key, value, ttl=300):
        """Guardar valor en caché con TTL"""
        if not self.is_connected():
            return False
        
        try:
            # Guardar también como stale (sin TTL) para uso durante fallos
            self.redis_client.set(
                f"stale:{key}",
                json.dumps(value, default=str),
                ex=None  # Sin expiración para stale
            )
            
            # Guardar con TTL normal
            self.redis_client.set(
                key,
                json.dumps(value, default=str),
                ex=ttl
            )
            return True
        except Exception as e:
            logger.error(f"Error al guardar en caché {key}: {e}")
            return False
    
    def delete(self, key):
        """Eliminar clave de caché"""
        if not self.is_connected():
            return False
        
        try:
            self.redis_client.delete(key)
            self.redis_client.delete(f"stale:{key}")
            return True
        except Exception as e:
            logger.error(f"Error al eliminar de caché {key}: {e}")
            return False
    
    def generate_temp_id(self):
        """Generar ID temporal único"""
        if not self.is_connected():
            self.temp_id_counter += 1
            return self.temp_id_counter
        
        try:
            # Usar INCR para garantizar unicidad
            return self.redis_client.incr("temp_id_counter", 1)
        except:
            self.temp_id_counter += 1
            return self.temp_id_counter

