import unittest
from unittest.mock import Mock, patch
import sys
sys.path.insert(0, '../app-main/backend')

from cache_manager import CacheManager

class TestCacheManager(unittest.TestCase):
    
    def setUp(self):
        with patch('redis.Redis') as mock_redis:
            self.cache_manager = CacheManager()
            self.mock_redis_client = Mock()
            self.cache_manager.redis_client = self.mock_redis_client
    
    def test_set_and_get(self):
        """Test básico de set y get"""
        key = 'test_key'
        value = {'test': 'data'}
        self.mock_redis_client.get.return_value = '{"test": "data"}'
        
        result = self.cache_manager.set(key, value)
        self.assertTrue(result)
        
        retrieved = self.cache_manager.get(key)
        self.assertEqual(retrieved, value)
    
    def test_get_nonexistent(self):
        """Test obtener clave que no existe"""
        self.mock_redis_client.get.return_value = None
        
        result = self.cache_manager.get('nonexistent')
        self.assertIsNone(result)
    
    def test_delete(self):
        """Test eliminar clave"""
        key = 'test_key'
        self.mock_redis_client.delete.return_value = True
        
        result = self.cache_manager.delete(key)
        self.assertTrue(result)
        self.assertEqual(self.mock_redis_client.delete.call_count, 2)  # Key + stale key

if __name__ == '__main__':
    unittest.main()

