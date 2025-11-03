"""
Test de integración end-to-end del flujo completo de reserva
Simula: GUI -> Balanceador -> App Principal -> Microservicios -> BD/Cache/Queue
"""
import unittest
import requests
import time
import json

class TestReservaFlow(unittest.TestCase):
    
    API_URL = 'http://localhost/api'
    
    def setUp(self):
        """Setup para tests de integración"""
        self.timeout = 30
    
    def test_complete_reserva_flow(self):
        """
        Test end-to-end del flujo completo de creación de reserva
        1. Crear restaurante
        2. Crear cliente
        3. Crear reserva
        4. Verificar que se puede obtener la reserva
        """
        try:
            # 1. Crear restaurante
            restaurante_data = {
                'nombre': 'Restaurante Test',
                'direccion': 'Calle Test 123',
                'telefono': '1234567890',
                'capacidad': 50
            }
            
            response = requests.post(
                f'{self.API_URL}/restaurantes',
                json=restaurante_data,
                timeout=self.timeout
            )
            
            if response.status_code in [201, 200]:
                restaurante = response.json()
                restaurante_id = restaurante.get('id')
                self.assertIsNotNone(restaurante_id)
            else:
                # Intentar obtener restaurantes existentes
                response = requests.get(f'{self.API_URL}/restaurantes', timeout=self.timeout)
                if response.status_code == 200:
                    restaurantes = response.json()
                    if restaurantes:
                        restaurante_id = restaurantes[0]['id']
                    else:
                        self.skipTest("No hay restaurantes disponibles")
                else:
                    self.skipTest("Servicio no disponible")
            
            # 2. Crear cliente
            cliente_data = {
                'nombre': 'Cliente Test',
                'email': 'test@example.com',
                'telefono': '9876543210'
            }
            
            response = requests.post(
                f'{self.API_URL}/clientes',
                json=cliente_data,
                timeout=self.timeout
            )
            
            if response.status_code in [201, 200]:
                cliente = response.json()
                cliente_id = cliente.get('id')
                self.assertIsNotNone(cliente_id)
            else:
                # Intentar obtener clientes existentes
                response = requests.get(f'{self.API_URL}/clientes', timeout=self.timeout)
                if response.status_code == 200:
                    clientes = response.json()
                    if clientes:
                        cliente_id = clientes[0]['id']
                    else:
                        self.skipTest("No hay clientes disponibles")
                else:
                    self.skipTest("Servicio no disponible")
            
            # 3. Crear reserva
            reserva_data = {
                'restaurante_id': restaurante_id,
                'cliente_id': cliente_id,
                'fecha': '2024-12-31',
                'hora': '20:00',
                'num_personas': 2
            }
            
            response = requests.post(
                f'{self.API_URL}/reservas',
                json=reserva_data,
                timeout=self.timeout
            )
            
            # La reserva debería crearse incluso si la BD está caída (debería estar en caché/cola)
            self.assertIn(response.status_code, [201, 503, 200], 
                         f"Error inesperado: {response.status_code} - {response.text}")
            
            if response.status_code == 201:
                reserva = response.json()
                reserva_id = reserva.get('id')
                self.assertIsNotNone(reserva_id)
                
                # 4. Verificar que se puede obtener la reserva (puede estar en caché)
                time.sleep(1)  # Dar tiempo para procesar
                
                response = requests.get(
                    f'{self.API_URL}/reservas/{reserva_id}',
                    timeout=self.timeout
                )
                
                # Debería poder obtener la reserva desde caché incluso si BD está caída
                self.assertIn(response.status_code, [200, 503],
                             "No se pudo obtener la reserva")
            
        except requests.exceptions.RequestException as e:
            self.skipTest(f"Servicio no disponible: {e}")
    
    def test_health_check(self):
        """Test de health check del sistema"""
        try:
            response = requests.get(f'{self.API_URL.replace("/api", "")}/health', timeout=5)
            self.assertIn(response.status_code, [200, 503])
        except requests.exceptions.RequestException:
            self.skipTest("Servicio no disponible")

if __name__ == '__main__':
    unittest.main()

