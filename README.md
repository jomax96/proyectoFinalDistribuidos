# Sistema de Reservas de Restaurante - Proyecto Final Sistemas Distribuidos

## Descripción General

Sistema distribuido de alta disponibilidad para gestión de reservas de restaurantes con tolerancia a fallos, diseñado para mantener la operación incluso cuando la base de datos principal falla.

## Arquitectura del Sistema

### Componentes Principales

1. **Aplicación Principal**: Sistema de reservas con GUI web
   - 3 nodos backend (Flask)
   - Frontend React
   - Base de datos PostgreSQL (SPOF intencional)

2. **Microservicios**:
   - **Servicio de Notificaciones**: Envía confirmaciones de reservas por email
   - **Servicio de Recomendaciones**: Genera recomendaciones personalizadas basadas en preferencias

3. **Infraestructura de Alta Disponibilidad**:
   - **NGINX**: Balanceador de carga para los 3 nodos
   - **Redis**: Caché para lecturas críticas
   - **RabbitMQ**: Cola de mensajes para escrituras asíncronas
   - **Prometheus + Grafana**: Monitoreo y métricas

4. **CI/CD**: Pipeline automatizado con GitHub Actions

## Principios de Sistemas Distribuidos Implementados

### 1. Transparencia
- **Transparencia de acceso**: Los usuarios interactúan con un único punto de entrada (balanceador)
- **Transparencia de ubicación**: Los servicios se descubren mediante nombres de servicios
- **Transparencia de réplica**: Los 3 nodos funcionan de forma idéntica

### 2. Escalabilidad
- Arquitectura horizontal con múltiples nodos
- Balanceador de carga distribuye el tráfico
- Caché reduce la carga en la base de datos

### 3. Tolerancia a Fallos
- **Mecanismo principal**: Sistema continúa operando aunque la BD falle
- **Cola de mensajes**: Escrituras se encolan cuando BD está caída
- **Caché Redis**: Lecturas se sirven desde caché durante fallos de BD
- **Health checks**: El balanceador detecta y remueve nodos caídos

## Tecnologías Elegidas

### Backend
- **Python 3.11 + Flask**: Framework ligero y escalable
- **PostgreSQL**: Base de datos relacional robusta
- **SQLAlchemy**: ORM para abstracción de base de datos

### Frontend
- **React + TypeScript**: Interfaz moderna y reactiva
- **Material-UI**: Componentes UI profesionales

### Infraestructura
- **Docker + Docker Compose**: Orquestación y despliegue
- **NGINX**: Balanceador de carga con health checks
- **Redis**: Caché en memoria de alto rendimiento
- **RabbitMQ**: Cola de mensajes AMQP confiable
- **Prometheus**: Recolección de métricas
- **Grafana**: Visualización de métricas

### CI/CD
- **GitHub Actions**: Pipeline automatizado
- **pytest**: Framework de testing para Python

## Mecanismos de Alta Disponibilidad para BD

### Estrategia de Resiliencia

1. **Escrituras Asíncronas**:
   - Cuando se crea una reserva, primero se guarda en caché Redis
   - La escritura a PostgreSQL se envía a RabbitMQ
   - Un worker procesa la cola y escribe a BD
   - Si BD falla, las escrituras se acumulan en la cola

2. **Lecturas desde Caché**:
   - Las consultas frecuentes se cachean en Redis (TTL configurable)
   - Durante fallo de BD, las lecturas se sirven desde caché
   - Patrón cache-aside implementado

3. **Recuperación Automática**:
   - Health checks periódicos detectan cuando BD se restablece
   - El worker procesa automáticamente la cola acumulada
   - Sincronización progresiva de datos

## Estructura del Proyecto

```
proyecto-final/
├── app-main/              # Aplicación principal
│   ├── backend/          # Backend Flask (3 nodos)
│   │   ├── app.py        # Aplicación Flask principal
│   │   ├── models.py     # Modelos de datos
│   │   ├── cache_manager.py
│   │   ├── queue_manager.py
│   │   ├── database_manager.py
│   │   └── worker.py     # Worker para procesar cola
│   └── frontend/         # Frontend React
│       └── src/
│           ├── App.js
│           └── components/
├── microservices/
│   ├── notifications/    # Microservicio de notificaciones
│   └── recommendations/ # Microservicio de recomendaciones
├── infrastructure/
│   ├── nginx/            # Configuración del balanceador
│   ├── prometheus/       # Configuración de Prometheus
│   └── grafana/          # Dashboards de Grafana
├── tests/                # Tests
│   ├── unit/            # Tests unitarios (15+ tests)
│   └── integration/     # Tests de integración
├── docs/                # Documentación detallada
├── scripts/             # Scripts de utilidad
├── docker-compose.yml   # Orquestación completa
└── .github/workflows/   # CI/CD pipeline
```

## Inicio Rápido

### Prerrequisitos
- Docker >= 20.10
- Docker Compose >= 2.0
- 4GB RAM disponible

### Ejecutar el Sistema

```bash
# Construir e iniciar todos los servicios
docker-compose up -d --build

# Ver logs de todos los servicios
docker-compose logs -f

# Ver logs de un servicio específico
docker-compose logs -f app-main-1

# Ver estado de servicios
docker-compose ps

# Detener servicios
docker-compose down

# Detener y eliminar volúmenes (¡CUIDADO! Elimina datos)
docker-compose down -v
```

### Acceso a Servicios

- **Frontend (GUI)**: http://localhost
- **Grafana**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090
- **RabbitMQ Management**: http://localhost:15672 (guest/guest)

## Testing

### Ejecutar Tests

```bash
# Instalar dependencias de tests
pip install -r tests/requirements.txt

# Tests unitarios (15+ tests)
cd tests
pytest tests/unit/ -v

# Tests de integración (end-to-end)
pytest tests/integration/ -v

# Todos los tests
pytest tests/ -v
```

### Tests Incluidos

**Unitarios (15+ tests):**
- `test_cache_manager.py`: Tests de gestión de caché
- `test_queue_manager.py`: Tests de gestión de colas
- `test_database_manager.py`: Tests de gestión de BD
- `test_models.py`: Tests de modelos de datos
- `test_notifications_service.py`: Tests de microservicio de notificaciones
- `test_recommendations_service.py`: Tests de microservicio de recomendaciones
- `test_resilience.py`: Tests de mecanismos de resiliencia

**Integración:**
- `test_reserva_flow.py`: Test end-to-end del flujo completo de reserva

## Métricas a Reportar

1. **Disponibilidad**: Porcentaje de tiempo operativo durante fallo de BD
2. **Latencia**: Tiempo promedio de comunicación con microservicios
3. **Tiempo de recuperación**: Procesamiento de escrituras encoladas
4. **Consumo de recursos**: CPU y RAM por componente
5. **Throughput**: Requests por segundo bajo carga normal y con BD caída

## Monitoreo

El sistema incluye métricas de:
- Disponibilidad de servicios
- Latencia de peticiones
- Tasa de errores
- Uso de recursos (CPU, RAM, disco)
- Tamaño de colas de mensajes
- Hit rate de caché

## Criterios de Evaluación Cumplidos

✅ **Arquitectura distribuida**: 3 nodos, balanceador, microservicios
✅ **Alta disponibilidad**: Tolerancia a fallos de BD con colas y caché
✅ **CI/CD**: Pipeline con tests automatizados
✅ **Monitoreo**: Prometheus + Grafana configurado
✅ **Documentación**: Diagramas y documentación completa

