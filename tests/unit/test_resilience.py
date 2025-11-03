"""
Tests para verificar mecanismos de resiliencia cuando BD está caída
"""
import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
sys.path.insert(0, '../app-main/backend')

from cache_manager import CacheManager
from queue_manager import QueueManager

class TestResilience(unittest.TestCase):
    
    def test_cache_serves_data_when_db_down(self):
        """Test que caché sirve datos cuando BD está caída"""
        cache_manager = CacheManager()
        mock_redis = Mock()
        cache_manager.redis_client = mock_redis
        
        # Simular datos en caché
        mock_redis.get.return_value = '{"id": 1, "nombre": "Test"}'
        mock_redis.ping.return_value = True
        
        # Obtener de caché
        result = cache_manager.get('test_key')
        self.assertIsNotNone(result)
        self.assertEqual(result['id'], 1)
    
    def test_queue_enqueues_when_db_down(self):
        """Test que cola encola cuando BD está caída"""
        queue_manager = QueueManager()
        mock_channel = Mock()
        queue_manager.channel = mock_channel
        queue_manager.connection = Mock()
        
        reserva_data = {
            'restaurante_id': 1,
            'cliente_id': 1,
            'fecha': '2024-01-01',
            'hora': '20:00'
        }
        
        # Encolar reserva (simula BD caída)
        result = queue_manager.enqueue_reserva(reserva_data)
        self.assertTrue(result)
        mock_channel.basic_publish.assert_called_once()
    
    def test_stale_cache_fallback(self):
        """Test que usa caché stale cuando caché normal expira pero BD está caída"""
        cache_manager = CacheManager()
        mock_redis = Mock()
        cache_manager.redis_client = mock_redis
        
        # Caché normal expirado, pero stale disponible
        mock_redis.get.side_effect = [
            None,  # Primera llamada (caché normal expirado)
            '{"stale": "data"}'  # Segunda llamada (stale)
        ]
        
        result = cache_manager.get('test_key', allow_stale=True)
        # Debería usar stale
        self.assertIsNotNone(result)

if __name__ == '__main__':
    unittest.main()

