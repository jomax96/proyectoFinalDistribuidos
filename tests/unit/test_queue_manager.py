import unittest
from unittest.mock import Mock, patch
import sys
sys.path.insert(0, '../app-main/backend')

from queue_manager import QueueManager

class TestQueueManager(unittest.TestCase):
    
    def setUp(self):
        with patch('pika.BlockingConnection') as mock_connection:
            self.queue_manager = QueueManager()
            self.mock_channel = Mock()
            self.queue_manager.channel = self.mock_channel
            self.queue_manager.connection = Mock()
    
    def test_enqueue_reserva(self):
        """Test encolar reserva"""
        reserva_data = {
            'restaurante_id': 1,
            'cliente_id': 1,
            'fecha': '2024-01-01',
            'hora': '20:00',
            'num_personas': 2
        }
        
        result = self.queue_manager.enqueue_reserva(reserva_data)
        self.assertTrue(result)
        self.mock_channel.basic_publish.assert_called_once()
    
    def test_enqueue_notification(self):
        """Test encolar notificación"""
        notification_data = {
            'type': 'reserva_creada',
            'reserva': {'id': 1}
        }
        
        result = self.queue_manager.enqueue_notification(notification_data)
        self.assertTrue(result)
        self.mock_channel.basic_publish.assert_called_once()

if __name__ == '__main__':
    unittest.main()

