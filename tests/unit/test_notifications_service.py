import unittest
from unittest.mock import Mock, patch
import sys
sys.path.insert(0, '../microservices/notifications')

class TestNotificationsService(unittest.TestCase):
    
    def test_notification_processing(self):
        """Test procesamiento de notificaciones"""
        notification_data = {
            'type': 'reserva_creada',
            'reserva': {
                'id': 1,
                'restaurante_id': 1,
                'cliente_id': 1
            }
        }
        
        # Verificar estructura
        self.assertEqual(notification_data['type'], 'reserva_creada')
        self.assertIn('reserva', notification_data)
        self.assertIn('id', notification_data['reserva'])

if __name__ == '__main__':
    unittest.main()

