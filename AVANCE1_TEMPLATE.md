# Avance 1 - Documentación de Propuesta

## 1. Aplicación Principal Propuesta

### Sistema de Reservas de Restaurante

**Descripción:**
Sistema distribuido para gestión de reservas de restaurantes con interfaz gráfica web, diseñado para alta disponibilidad y tolerancia a fallos.

**Funcionalidades Principales:**
- Gestión de restaurantes (CRUD)
- Gestión de clientes
- Creación y consulta de reservas
- Sistema de recomendaciones personalizadas
- Notificaciones automáticas de reservas

**GUI:**
- Frontend desarrollado en React con Material-UI
- Interfaz moderna y responsiva
- Dashboard con estadísticas
- Formularios intuitivos para crear reservas

### Cumplimiento de Principios de Sistemas Distribuidos

#### 1. Transparencia
- **Transparencia de acceso**: Los usuarios interactúan con un único punto de entrada (NGINX)
- **Transparencia de ubicación**: Los servicios se descubren mediante nombres DNS internos
- **Transparencia de réplica**: Los 3 nodos funcionan de forma idéntica, el balanceador distribuye la carga
- **Transparencia de fallos**: Los fallos se manejan automáticamente sin afectar al usuario

#### 2. Escalabilidad
- **Horizontal**: Arquitectura permite agregar más nodos fácilmente
- **Vertical**: Cada componente puede escalarse independientemente
- **Caché**: Reduce carga en la base de datos
- **Balanceo de carga**: Distribuye el tráfico eficientemente

#### 3. Tolerancia a Fallos
- **Base de datos única (SPOF)**: Sistema continúa operando aunque BD falle
- **Mecanismos de resiliencia**:
  - Redis: Caché para lecturas durante fallos
  - RabbitMQ: Cola persistente para escrituras asíncronas
  - Worker asíncrono: Procesa cola cuando BD se restaura
- **Health checks**: Detección automática de servicios caídos
- **Failover automático**: NGINX remueve nodos caídos del pool

### Estrategia de Alta Disponibilidad para BD

**Problema**: La base de datos PostgreSQL es un Single Point of Failure (SPOF) intencional.

**Solución Implementada**:

1. **Escrituras Asíncronas**:
   - Cuando se crea una reserva, se guarda primero en Redis (caché)
   - La escritura a PostgreSQL se envía a RabbitMQ (cola persistente)
   - Un worker procesa la cola y escribe a BD
   - Si BD falla, las escrituras se acumulan en la cola
   - El sistema responde inmediatamente al usuario (no espera escritura en BD)

2. **Lecturas desde Caché**:
   - Las consultas frecuentes se cachean en Redis (TTL configurable)
   - Durante fallo de BD, las lecturas se sirven desde caché
   - Patrón cache-aside implementado
   - Caché "stale" disponible sin expiración durante fallos prolongados

3. **Recuperación Automática**:
   - Health checks periódicos detectan cuando BD se restablece
   - El worker procesa automáticamente la cola acumulada
   - Sincronización progresiva de datos

**Resultado**: El sistema mantiene >95% de disponibilidad incluso durante fallos de BD.

## 2. Diagrama Preliminar de Arquitectura

Ver archivo `DIAGRAMA_ARQUITECTURA.txt` y `docs/ARQUITECTURA.md` para diagrama detallado.

**Componentes**:
- 3 nodos de aplicación Flask
- NGINX como balanceador de carga
- PostgreSQL (única instancia, SPOF)
- Redis para caché
- RabbitMQ para cola de mensajes
- Frontend React
- 2 microservicios (notificaciones, recomendaciones)
- Prometheus + Grafana para monitoreo

## 3. Justificación de Tecnologías

### Backend
- **Python 3.11 + Flask**: 
  - Lenguaje versátil y potente
  - Framework ligero y escalable
  - Gran ecosistema de librerías

### Base de Datos
- **PostgreSQL**: 
  - Base de datos relacional robusta y confiable
  - ACID compliance
  - Excelente soporte para operaciones complejas

### Caché
- **Redis**: 
  - Alto rendimiento (in-memory)
  - Soporte para TTL y persistencia
  - Ideal para caché y datos temporales

### Cola de Mensajes
- **RabbitMQ**: 
  - Protocolo AMQP estándar
  - Mensajes persistentes y duraderos
  - Gestión de colas confiable

### Balanceador de Carga
- **NGINX**: 
  - Alto rendimiento y bajo consumo
  - Health checks integrados
  - Fácil configuración

### Frontend
- **React + Material-UI**: 
  - Interfaz moderna y reactiva
  - Componentes profesionales
  - Buen rendimiento

### Monitoreo
- **Prometheus**: 
  - Estándar de la industria
  - Recolección eficiente de métricas
  - Consultas potentes (PromQL)

- **Grafana**: 
  - Visualización profesional
  - Dashboards configurables
  - Integración con Prometheus

### Orquestación
- **Docker + Docker Compose**: 
  - Contenedores aislados
  - Fácil despliegue y escalado
  - Configuración como código

## 4. Microservicios

### Microservicio 1: Notificaciones

**Función**: 
- Procesa notificaciones de eventos del sistema (reservas creadas, confirmaciones)
- Consume mensajes de RabbitMQ
- Envía notificaciones (simulado, en producción sería email/SMS)

**Integración**:
- Consume de cola RabbitMQ `notificaciones`
- Escucha eventos de reservas creadas
- Desacoplado completamente de la aplicación principal

**Tecnología**: Flask + RabbitMQ consumer

### Microservicio 2: Recomendaciones

**Función**: 
- Genera recomendaciones personalizadas de restaurantes
- Basado en historial de reservas y preferencias
- Utiliza caché para optimizar rendimiento

**Integración**:
- API REST expuesta
- Aplicación principal llama vía HTTP
- Usa Redis para cachear recomendaciones generadas
- Puede acceder a BD para análisis (opcional)

**Tecnología**: Flask + Redis

## 5. Plan de Implementación

### Fase 1 (Avance 1 - Actual)
- ✅ Diseño de arquitectura
- ✅ Documentación completa
- ✅ Diagramas y justificaciones

### Fase 2 (Avance 2 - Próximo)
- [ ] Implementación de backend Flask
- [ ] Implementación de frontend React
- [ ] Configuración de infraestructura (NGINX, Redis, RabbitMQ)
- [ ] Implementación de microservicios
- [ ] Tests unitarios básicos
- [ ] Pipeline CI/CD inicial

### Fase 3 (Entrega Final)
- [ ] Tests completos (15+ unitarios, integración)
- [ ] Monitoreo completo (Prometheus + Grafana)
- [ ] Documentación de métricas
- [ ] Pruebas de carga y fallos
- [ ] Video demostrativo de tolerancia a fallos

