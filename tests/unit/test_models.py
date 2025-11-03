import unittest
import sys
sys.path.insert(0, '../app-main/backend')

from models import Restaurante, Cliente, Reserva

class TestModels(unittest.TestCase):
    
    def test_restaurante_to_dict(self):
        """Test conversión de Restaurante a dict"""
        restaurante = Restaurante(
            id=1,
            nombre='Test Restaurant',
            direccion='123 Test St',
            telefono='1234567890',
            capacidad=50
        )
        
        result = restaurante.to_dict()
        self.assertEqual(result['id'], 1)
        self.assertEqual(result['nombre'], 'Test Restaurant')
        self.assertEqual(result['direccion'], '123 Test St')
        self.assertEqual(result['telefono'], '1234567890')
        self.assertEqual(result['capacidad'], 50)
    
    def test_cliente_to_dict(self):
        """Test conversión de Cliente a dict"""
        cliente = Cliente(
            id=1,
            nombre='John Doe',
            email='john@example.com',
            telefono='1234567890'
        )
        
        result = cliente.to_dict()
        self.assertEqual(result['id'], 1)
        self.assertEqual(result['nombre'], 'John Doe')
        self.assertEqual(result['email'], 'john@example.com')
    
    def test_reserva_to_dict(self):
        """Test conversión de Reserva a dict"""
        from datetime import date
        reserva = Reserva(
            id=1,
            restaurante_id=1,
            cliente_id=1,
            fecha=date(2024, 1, 1),
            hora='20:00',
            num_personas=2,
            estado='pendiente'
        )
        
        result = reserva.to_dict()
        self.assertEqual(result['id'], 1)
        self.assertEqual(result['restaurante_id'], 1)
        self.assertEqual(result['cliente_id'], 1)
        self.assertEqual(result['hora'], '20:00')
        self.assertEqual(result['num_personas'], 2)
        self.assertEqual(result['estado'], 'pendiente')

if __name__ == '__main__':
    unittest.main()

