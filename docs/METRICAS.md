# Documentación de Métricas

## Métricas Recolectadas

### Aplicación Principal

#### HTTP Metrics
- `http_requests_total`: Total de peticiones HTTP por método, endpoint y status
- `http_request_duration_seconds`: Latencia de peticiones HTTP (histograma)

#### Database Metrics
- `database_available`: Disponibilidad de la base de datos (1=up, 0=down)

#### Cache Metrics
- `cache_hits_total`: Total de aciertos en caché
- `cache_misses_total`: Total de fallos en caché

#### Queue Metrics
- `queue_size`: Tamaño de la cola de mensajes

### Microservicios

#### Notificaciones
- `notifications_sent_total`: Total de notificaciones enviadas por tipo

#### Recomendaciones
- `recommendations_generated_total`: Total de recomendaciones generadas
- `recommendation_duration_seconds`: Tiempo para generar recomendaciones

## Acceso a Métricas

### Prometheus
- URL: http://localhost:9090
- Endpoints de métricas:
  - `http://localhost:9090/api/v1/targets` - Estado de targets
  - `http://localhost:9090/graph` - PromQL Query UI

### Consultas Útiles

```promql
# Requests por segundo
sum(rate(http_requests_total[5m]))

# Latencia promedio (p95)
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))

# Tasa de aciertos de caché
rate(cache_hits_total[5m]) / (rate(cache_hits_total[5m]) + rate(cache_misses_total[5m]))

# Disponibilidad de BD
database_available

# Tamaño de cola
queue_size
```

## Métricas a Reportar

### 1. Disponibilidad del Sistema

**Cómo medir:**
```bash
# Durante fallo de BD, hacer peticiones continuas
for i in {1..100}; do 
  curl -s http://localhost/api/restaurantes | jq -r '. | length' 
done

# Calcular porcentaje de respuestas exitosas (200/503)
```

**Grafana Query:**
```promql
sum(rate(http_requests_total{status="200"}[5m])) / 
sum(rate(http_requests_total[5m])) * 100
```

### 2. Latencia Promedio con Microservicios

**Cómo medir:**
```promql
# Latencia de peticiones a microservicios
histogram_quantile(0.50, rate(http_request_duration_seconds_bucket{endpoint="get_recomendaciones"}[5m]))
```

### 3. Tiempo de Recuperación de Datos

**Cómo medir:**
1. Detener BD
2. Crear varias reservas
3. Medir tiempo desde que se restaura BD hasta que se procesan todas
4. Consultar en RabbitMQ Management UI la cola 'reservas'

**Script de prueba:**
```bash
# Ver tamaño de cola antes de restaurar BD
curl -u guest:guest http://localhost:15672/api/queues/%2F/reservas | jq .messages

# Restaurar BD y monitorear
docker-compose start postgres

# Monitorear procesamiento
watch -n 1 'curl -s -u guest:guest http://localhost:15672/api/queues/%2F/reservas | jq .messages'
```

### 4. Consumo de Recursos

**Cómo medir:**
```bash
# CPU y RAM por componente
docker stats reservas-app-1 reservas-app-2 reservas-app-3 \
  reservas-postgres reservas-redis reservas-rabbitmq

# Obtener métricas de Docker
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}"
```

**Grafana puede integrar con cAdvisor o node-exporter para métricas del sistema.**

### 5. Requests por Segundo

**Bajo carga normal:**
```bash
# Usar Apache Bench o similar
ab -n 1000 -c 10 http://localhost/api/restaurantes

# O usar wrk
wrk -t4 -c100 -d30s http://localhost/api/restaurantes
```

**Bajo fallo de BD:**
```bash
# Detener BD primero
docker-compose stop postgres

# Luego ejecutar carga
ab -n 1000 -c 10 http://localhost/api/restaurantes
```

**Grafana Query:**
```promql
sum(rate(http_requests_total[1m]))
```

### 6. Logs de Errores

**Ver errores:**
```bash
# Errores en aplicación
docker-compose logs app-main-1 | grep -i error

# Errores de conexión a BD
docker-compose logs app-main-1 | grep -i "database\|connection"

# Errores de caché
docker-compose logs app-main-1 | grep -i "redis\|cache"
```

**Métricas de errores:**
```promql
# Tasa de errores HTTP
sum(rate(http_requests_total{status=~"5.."}[5m])) / 
sum(rate(http_requests_total[5m])) * 100
```

## Dashboards de Grafana

El sistema incluye un dashboard preconfigurado en:
`infrastructure/grafana/dashboards/dashboard.json`

**Paneles incluidos:**
1. HTTP Requests Total
2. Database Availability
3. Request Latency (p95)
4. Cache Hit Rate
5. Queue Size

## Alertas Recomendadas

Configurar alertas en Prometheus/Grafana para:

1. **BD caída por más de 30 segundos**
2. **Tasa de errores > 5%**
3. **Latencia p95 > 1 segundo**
4. **Cola de mensajes > 1000 mensajes**
5. **Uso de CPU > 80%**
6. **Uso de memoria > 90%**

## Scripts de Monitoreo

Ver `scripts/monitor.sh` para script automatizado de monitoreo.

