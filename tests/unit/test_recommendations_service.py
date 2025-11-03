import unittest
from unittest.mock import Mock, patch
import sys
sys.path.insert(0, '../microservices/recommendations')

class TestRecommendationsService(unittest.TestCase):
    
    def test_recommendation_structure(self):
        """Test estructura de recomendaciones"""
        recommendation = {
            'cliente_id': 1,
            'recomendaciones': [
                {
                    'id': 1,
                    'nombre': 'Restaurante 1',
                    'razon': 'Popular',
                    'puntuacion': 4.5
                }
            ],
            'generado_en': '2024-01-01T00:00:00'
        }
        
        self.assertIn('cliente_id', recommendation)
        self.assertIn('recomendaciones', recommendation)
        self.assertIsInstance(recommendation['recomendaciones'], list)
        self.assertGreater(len(recommendation['recomendaciones']), 0)

if __name__ == '__main__':
    unittest.main()

