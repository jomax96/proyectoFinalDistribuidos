from flask import Flask
from models import db, Reserva, Restaurante, Cliente
import logging
import os

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.app = None
    
    def init_app(self, app):
        """Inicializar con la aplicación Flask"""
        self.app = app
    
    def check_connection(self):
        """Verificar si la base de datos está disponible"""
        if not self.app:
            return False
        
        try:
            with self.app.app_context():
                db.session.execute(db.text('SELECT 1'))
                return True
        except Exception as e:
            logger.warning(f"BD no disponible: {e}")
            return False
    
    def get_all_restaurantes(self):
        """Obtener todos los restaurantes"""
        with self.app.app_context():
            return Restaurante.query.all()
    
    def create_restaurante(self, restaurante):
        """Crear restaurante"""
        with self.app.app_context():
            db.session.add(restaurante)
            db.session.commit()
            return restaurante
    
    def get_all_reservas(self):
        """Obtener todas las reservas"""
        with self.app.app_context():
            return Reserva.query.all()
    
    def get_reservas_by_restaurante(self, restaurante_id):
        """Obtener reservas por restaurante"""
        with self.app.app_context():
            return Reserva.query.filter_by(restaurante_id=restaurante_id).all()
    
    def get_reserva_by_id(self, reserva_id):
        """Obtener reserva por ID"""
        with self.app.app_context():
            return Reserva.query.get(reserva_id)
    
    def create_reserva(self, reserva_data):
        """Crear reserva"""
        with self.app.app_context():
            from datetime import datetime
            reserva = Reserva(
                restaurante_id=reserva_data['restaurante_id'],
                cliente_id=reserva_data['cliente_id'],
                fecha=datetime.strptime(reserva_data['fecha'], '%Y-%m-%d').date(),
                hora=reserva_data['hora'],
                num_personas=reserva_data.get('num_personas', 2),
                estado=reserva_data.get('estado', 'pendiente')
            )
            db.session.add(reserva)
            db.session.commit()
            return reserva
    
    def get_all_clientes(self):
        """Obtener todos los clientes"""
        with self.app.app_context():
            return Cliente.query.all()
    
    def create_cliente(self, cliente):
        """Crear cliente"""
        with self.app.app_context():
            db.session.add(cliente)
            db.session.commit()
            return cliente

# Instancia global
_db_manager = DatabaseManager()

def get_db_manager(app):
    """Obtener instancia del database manager"""
    _db_manager.init_app(app)
    return _db_manager

