# Instrucciones de Uso - Proyecto Final Sistemas Distribuidos

## Inicio Rápido

### 1. Iniciar el Sistema Completo

```bash
docker-compose up -d --build
```

Esto iniciará todos los servicios:
- 3 nodos de la aplicación principal
- Base de datos PostgreSQL
- Redis (caché)
- RabbitMQ (cola de mensajes)
- NGINX (balanceador de carga)
- Frontend React
- Microservicio de notificaciones
- Microservicio de recomendaciones
- Prometheus (monitoreo)
- Grafana (visualización)

### 2. Acceder a la Aplicación

- **Frontend (GUI)**: http://localhost
- **Grafana**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090
- **RabbitMQ Management**: http://localhost:15672 (guest/guest)

### 3. Verificar Estado

```bash
# Ver estado de todos los servicios
docker-compose ps

# Ver logs
docker-compose logs -f

# Health check
curl http://localhost/health
```

## Demostración de Tolerancia a Fallos

### Simular Caída de Base de Datos

1. **Detener PostgreSQL:**
   ```bash
   docker-compose stop postgres
   ```

2. **Verificar que el sistema sigue funcionando:**
   ```bash
   # El sistema debería seguir respondiendo
   curl http://localhost/api/restaurantes
   
   # Crear una reserva (se encolará)
   curl -X POST http://localhost/api/reservas \
     -H "Content-Type: application/json" \
     -d '{
       "restaurante_id": 1,
       "cliente_id": 1,
       "fecha": "2024-12-31",
       "hora": "20:00",
       "num_personas": 2
     }'
   ```

3. **Verificar cola en RabbitMQ:**
   - Ir a http://localhost:15672
   - Login: guest/guest
   - Ver cola "reservas" con mensajes acumulados

4. **Restaurar PostgreSQL:**
   ```bash
   docker-compose start postgres
   ```

5. **Verificar procesamiento automático:**
   - El worker procesará automáticamente la cola
   - Los mensajes se reducirán en RabbitMQ
   - Las reservas se guardarán en BD

## Ejecutar Tests

### Tests Unitarios

```bash
# Instalar dependencias de tests
pip install -r tests/requirements.txt

# Ejecutar tests unitarios
cd tests
pytest tests/unit/ -v

# Ejecutar todos los tests
pytest tests/ -v
```

### Tests de Integración

```bash
# Asegurarse de que el sistema esté corriendo
docker-compose up -d

# Ejecutar tests de integración
cd tests
pytest tests/integration/ -v
```

## Monitoreo y Métricas

### Ver Métricas en Grafana

1. Acceder a http://localhost:3001
2. Login: admin/admin
3. Ir a Dashboards → Sistema de Reservas

### Consultar Métricas Directamente

```bash
# Métricas de un nodo
curl http://localhost/metrics

# O desde Prometheus UI
# Ir a http://localhost:9090 y usar PromQL
```

### Consultas Útiles en Prometheus

```promql
# Requests por segundo
sum(rate(http_requests_total[5m]))

# Disponibilidad de BD
database_available

# Tasa de aciertos de caché
rate(cache_hits_total[5m]) / (rate(cache_hits_total[5m]) + rate(cache_misses_total[5m]))
```

## Estructura del Proyecto

```
proyecto-final/
├── app-main/              # Aplicación principal
│   ├── backend/          # Backend Flask (3 nodos)
│   └── frontend/         # Frontend React
├── microservices/        # Microservicios
│   ├── notifications/    # Servicio de notificaciones
│   └── recommendations/  # Servicio de recomendaciones
├── infrastructure/       # Infraestructura
│   ├── nginx/           # Configuración NGINX
│   ├── prometheus/       # Configuración Prometheus
│   └── grafana/         # Dashboards Grafana
├── tests/               # Tests
│   ├── unit/           # Tests unitarios
│   └── integration/    # Tests de integración
├── scripts/            # Scripts de utilidad
├── docs/              # Documentación
└── docker-compose.yml  # Orquestación completa
```

## Características Implementadas

✅ **Aplicación Principal** con GUI React
✅ **3 Nodos** de la aplicación backend
✅ **Balanceador de Carga** NGINX con health checks
✅ **Base de Datos Única** PostgreSQL (SPOF)
✅ **Tolerancia a Fallos**:
   - Redis para caché de lecturas
   - RabbitMQ para escrituras asíncronas
   - Sistema continúa operando si BD falla
✅ **2 Microservicios**:
   - Notificaciones (RabbitMQ)
   - Recomendaciones (API REST)
✅ **Monitoreo**:
   - Prometheus para métricas
   - Grafana para visualización
✅ **CI/CD**:
   - Pipeline GitHub Actions
   - Tests automatizados (15+ tests)
✅ **Documentación Completa**

## Criterios de Evaluación Cumplidos

- ✅ Arquitectura distribuida (3 nodos, balanceador, microservicios)
- ✅ Alta disponibilidad (tolerancia a fallos de BD)
- ✅ CI/CD configurado con tests
- ✅ Monitoreo con Prometheus y Grafana
- ✅ Diagrama de despliegue
- ✅ Interfaz gráfica funcional
- ✅ Documentación completa

