# Diagrama de Arquitectura

## Vista General del Sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                         INTERNET/USUARIO                        │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
                    ┌────────────────┐
                    │   NGINX (80)   │  ← Balanceador de Carga
                    │  Load Balancer │
                    └────────┬───────┘
                             │
                ┌────────────┼────────────┐
                │            │            │
                ▼            ▼            ▼
        ┌───────────┐ ┌───────────┐ ┌───────────┐
        │ App Node 1│ │ App Node 2│ │ App Node 3│
        │  (Flask)  │ │  (Flask)  │ │  (Flask)  │
        └─────┬─────┘ └─────┬─────┘ └─────┬─────┘
              │             │             │
              └─────────────┼─────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  PostgreSQL  │    │    Redis     │    │   RabbitMQ   │
│   (SPOF)     │    │   (Cache)    │    │   (Queue)    │
└──────────────┘    └──────────────┘    └──────────────┘
        │                   │                   │
        │                   │                   │
        └───────────────────┴───────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
┌──────────────────┐  ┌──────────────────┐
│ Notifications    │  │ Recommendations  │
│  Microservice    │  │   Microservice   │
└──────────────────┘  └──────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                      MONITOREO                                  │
│  ┌──────────────┐          ┌──────────────┐                    │
│  │  Prometheus  │─────────▶│   Grafana    │                    │
│  │   (9090)     │          │   (3001)     │                    │
│  └──────────────┘          └──────────────┘                    │
└─────────────────────────────────────────────────────────────────┘
```

## Flujo de Datos

### Creación de Reserva (Escritura)

```
1. Usuario → NGINX → App Node
2. App Node:
   a. Guarda en Redis (caché) ← Respuesta inmediata al usuario
   b. Encola en RabbitMQ (escritura asíncrona)
   c. Si BD disponible: Worker procesa cola → PostgreSQL
   d. Si BD caída: Cola acumula mensajes
3. App Node → RabbitMQ → Notifications Service
```

### Consulta de Reservas (Lectura)

```
1. Usuario → NGINX → App Node
2. App Node:
   a. Consulta Redis (caché) primero
   b. Si no está en caché:
      - Si BD disponible: Consulta PostgreSQL → Guarda en caché
      - Si BD caída: Usa caché stale (sin expiración)
```

## Componentes Detallados

### 1. Balanceador de Carga (NGINX)

- **Función**: Distribuir peticiones entre los 3 nodos
- **Estrategia**: Least Connection
- **Health Checks**: Remueve nodos caídos automáticamente
- **Puerto**: 80 (exterior)

### 2. Aplicación Principal (3 Nodos)

- **Tecnología**: Flask (Python)
- **Funcionalidad**:
  - API REST para restaurantes, reservas, clientes
  - Integración con caché (Redis)
  - Integración con cola (RabbitMQ)
  - Health checks
  - Métricas Prometheus

### 3. Base de Datos (PostgreSQL)

- **Configuración**: Única instancia (SPOF intencional)
- **Función**: Almacenamiento persistente
- **Tolerancia a Fallos**: 
  - Sistema continúa operando cuando está caída
  - Escrituras se encolan en RabbitMQ
  - Lecturas se sirven desde Redis

### 4. Redis (Caché)

- **Función**: 
  - Caché de lecturas frecuentes
  - Almacenamiento temporal de reservas durante fallos
  - Caché stale para fallos prolongados
- **TTL**: Configurable por tipo de dato

### 5. RabbitMQ (Cola de Mensajes)

- **Colas**:
  - `reservas`: Escrituras pendientes de BD
  - `notificaciones`: Notificaciones a enviar
- **Persistencia**: Mensajes durables
- **Función**: Desacoplamiento de escrituras asíncronas

### 6. Microservicios

#### Notificaciones
- **Puerto**: 5001
- **Función**: Procesar notificaciones de reservas
- **Comunicación**: Consume de RabbitMQ

#### Recomendaciones
- **Puerto**: 5002
- **Función**: Generar recomendaciones personalizadas
- **Comunicación**: API REST
- **Caché**: Redis para recomendaciones generadas

### 7. Monitoreo

#### Prometheus
- **Puerto**: 9090
- **Función**: Recolectar métricas de todos los servicios
- **Scrape Interval**: 15 segundos

#### Grafana
- **Puerto**: 3001
- **Función**: Visualización de métricas
- **Datasource**: Prometheus

## Mecanismos de Alta Disponibilidad

### 1. Balanceador de Carga
- Distribución de carga entre 3 nodos
- Remoción automática de nodos caídos
- Reintento automático en otros nodos

### 2. Caché (Redis)
- **Cache-aside pattern**
- Datos stale disponibles durante fallos
- TTL configurable
- Invalidación automática

### 3. Cola de Mensajes (RabbitMQ)
- Mensajes persistentes
- Reintentos automáticos
- Worker procesa cuando BD se restaura

### 4. Worker Asíncrono
- Procesa cola de reservas
- Reintentos automáticos
- Continúa funcionando aunque BD esté caída

## Escalabilidad

- **Horizontal**: Agregar más nodos de aplicación (actualizar NGINX upstream)
- **Vertical**: Aumentar recursos de contenedores
- **Microservicios**: Escalar independientemente

## Seguridad

- Contenedores en red aislada
- Variables de entorno para credenciales
- Health checks para detectar intrusos
- En producción: SSL/TLS, secrets management

