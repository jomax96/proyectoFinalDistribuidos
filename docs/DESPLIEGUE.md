# Guía de Despliegue

## Requisitos Previos

- Docker >= 20.10
- Docker Compose >= 2.0
- Al menos 4GB de RAM disponible
- Puertos disponibles: 80, 3000, 3001, 5432, 6379, 5672, 15672, 9090

## Despliegue Local

### 1. Clonar el Repositorio

```bash
git clone <repo-url>
cd proyecto-final
```

### 2. Iniciar el Sistema

```bash
# Construir e iniciar todos los servicios
docker-compose up -d --build

# Ver logs
docker-compose logs -f

# Ver logs de un servicio específico
docker-compose logs -f app-main-1
```

### 3. Verificar Estado de Servicios

```bash
# Estado de todos los servicios
docker-compose ps

# Health check de los nodos
curl http://localhost/health
```

### 4. Acceder a los Servicios

- **Frontend (GUI)**: http://localhost
- **Grafana**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090
- **RabbitMQ Management**: http://localhost:15672 (guest/guest)

## Despliegue en Producción

### Variables de Entorno

Crear archivo `.env` con:

```env
POSTGRES_PASSWORD=password_seguro
REDIS_PASSWORD=password_seguro
RABBITMQ_PASSWORD=password_seguro
```

### Optimizaciones para Producción

1. **Usar volúmenes persistentes** (ya configurados)
2. **Configurar límites de recursos** en docker-compose.yml
3. **Usar secrets** para contraseñas
4. **Configurar backup** de PostgreSQL
5. **Configurar SSL/TLS** en NGINX

## Simulación de Fallos

### Simular Caída de Base de Datos

```bash
# Detener PostgreSQL
docker-compose stop postgres

# El sistema debería seguir funcionando:
# - Las reservas se encolan en RabbitMQ
# - Las lecturas se sirven desde Redis (caché)
# - La aplicación sigue aceptando peticiones

# Verificar que el sistema sigue respondiendo
curl http://localhost/api/restaurantes

# Ver cola de mensajes
# Ir a http://localhost:15672 y ver la cola 'reservas'

# Restaurar PostgreSQL
docker-compose start postgres

# El worker procesará automáticamente la cola acumulada
```

### Simular Caída de un Nodo

```bash
# Detener un nodo
docker-compose stop app-main-1

# El balanceador automáticamente removerá el nodo caído
# Las peticiones se redirigirán a los nodos activos

# Verificar distribución
for i in {1..10}; do curl http://localhost/health; echo; done

# Restaurar nodo
docker-compose start app-main-1
```

## Mantenimiento

### Actualizar Código

```bash
# Reconstruir servicios específicos
docker-compose build app-main-1 app-main-2 app-main-3
docker-compose up -d app-main-1 app-main-2 app-main-3

# O reconstruir todo
docker-compose up -d --build
```

### Backup de Base de Datos

```bash
# Backup
docker-compose exec postgres pg_dump -U reservas_user reservas_db > backup.sql

# Restaurar
docker-compose exec -T postgres psql -U reservas_user reservas_db < backup.sql
```

### Limpiar el Sistema

```bash
# Detener servicios
docker-compose down

# Eliminar volúmenes (¡CUIDADO! Elimina datos)
docker-compose down -v

# Eliminar imágenes
docker-compose down --rmi all
```

## Troubleshooting

### Ver logs de errores

```bash
# Todos los servicios
docker-compose logs | grep ERROR

# Servicio específico
docker-compose logs app-main-1 | grep ERROR
```

### Verificar conectividad entre servicios

```bash
# Desde un contenedor
docker-compose exec app-main-1 ping postgres
docker-compose exec app-main-1 ping redis
docker-compose exec app-main-1 ping rabbitmq
```

### Reiniciar un servicio

```bash
docker-compose restart app-main-1
```

