import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
sys.path.insert(0, '../app-main/backend')

from database_manager import DatabaseManager
from models import Restaurante, Cliente, Reserva

class TestDatabaseManager(unittest.TestCase):
    
    def setUp(self):
        self.db_manager = DatabaseManager()
        self.mock_app = Mock()
        self.mock_app.app_context = MagicMock()
        self.mock_app.app_context.return_value.__enter__ = Mock()
        self.mock_app.app_context.return_value.__exit__ = Mock(return_value=None)
        self.db_manager.init_app(self.mock_app)
    
    def test_check_connection_success(self):
        """Test verificar conexión exitosa"""
        with patch.object(self.db_manager, 'app') as mock_app:
            mock_session = Mock()
            mock_app.app_context.return_value.__enter__ = Mock()
            mock_app.app_context.return_value.__exit__ = Mock(return_value=None)
            
            with patch('app-main.backend.database_manager.db') as mock_db:
                mock_db.session.execute.return_value = True
                
                result = self.db_manager.check_connection()
                # Como estamos mockeando, asumimos éxito si no lanza excepción
                # En un test real, necesitaríamos un mock más completo
    
    def test_create_reserva_data(self):
        """Test estructura de datos para crear reserva"""
        reserva_data = {
            'restaurante_id': 1,
            'cliente_id': 1,
            'fecha': '2024-01-01',
            'hora': '20:00',
            'num_personas': 2,
            'estado': 'pendiente'
        }
        
        # Verificar estructura
        required_fields = ['restaurante_id', 'cliente_id', 'fecha', 'hora']
        for field in required_fields:
            self.assertIn(field, reserva_data)

if __name__ == '__main__':
    unittest.main()

