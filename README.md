# Backend Internship Project

## Project Purpose
Learning backend development, microservices,
asynchronous communication and containerization.

## Technologies
- Python
- FastAPI
- PostgreSQL
- MongoDB
- RabbitMQ
- Apache Kafka
- Docker
- Docker Compose
- gRPC
- Git and GitHub
- ## Learning Progress
- Development environment setup completed.
- Git and GitHub configuration completed.
## REST API Implementation

- FastAPI and Uvicorn integration
- Order creation and listing
- Order retrieval by ID
- Order update using PUT
- Order status update using PATCH
- Order deletion
- Request data validation with Pydantic
- HTTP error handling
- Swagger UI testing

Currently, order data is stored in memory.
PostgreSQL integration will be implemented in the next stage.

## PostgreSQL Integration

- PostgreSQL 17 running in Docker
- Persistent storage using Docker volumes
- Port mapping (5433:5432)
- Environment-based database configuration
- Secure credential management using .env
- Python database connection using Psycopg
- Parameterized SQL queries
- Database schema initialization script
- Database constraints and generated columns
- Transaction management and ACID principles
- PostgreSQL-based CRUD operations
- Database health check and error handling
- Database failure and recovery testing
- Data persistence testing

### Database Setup

1. Copy `.env.example` to `.env`.
2. Set a strong local database password.
3. Run the PostgreSQL container:

```powershell
docker volume create order_postgres_data
docker run --name order-postgres -d --env-file .env -p 127.0.0.1:5433:5432 -v order_postgres_data:/var/lib/postgresql/data postgres:17
```

4. Wait until PostgreSQL is ready.
5. Initialize the database schema:

```powershell
Get-Content -Raw init.sql | docker exec -i order-postgres psql -v ON_ERROR_STOP=1 -U order_user -d order_db
```

6. Install Python dependencies and start the API:

```powershell
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

API documentation: http://127.0.0.1:8000/docs

Order data is now stored persistently in PostgreSQL
instead of an in-memory Python list.

### Test Results

All manual CRUD, database connectivity, persistence,
failure and recovery tests were completed successfully.

## NoSQL and MongoDB Integration

### Completed Features

- NoSQL database concepts
- SQL and NoSQL comparison
- CAP theorem and BASE principles
- MongoDB 8.0 running in Docker
- Persistent storage using Docker volumes
- MongoDB authentication
- BSON documents and ObjectId
- Collection and document management
- MongoDB CRUD operations
- Query operators and projection
- Indexing and query performance
- Aggregation pipelines
- Role-based access control (RBAC)
- Least privilege principle
- Application-specific database user
- Python integration using PyMongo
- Connection pooling
- Environment-based configuration

### Database Configuration

- Container: order-mongo
- Image: mongo:8.0
- Host: 127.0.0.1
- Port: 27017
- Database: order_logs_db
- Collection: order_events
- Volume: order_mongo_data

### MongoDB Setup

Create the persistent volume and start MongoDB:

```powershell
docker volume create order_mongo_data
docker run --name order-mongo -d --env-file .env -p 127.0.0.1:27017:27017 -v order_mongo_data:/data/db mongo:8.0
```

Connect using the administrator account:

```powershell
docker exec -it order-mongo mongosh --username mongo_admin --authenticationDatabase admin --password
```

Initialize the application database and user:

```javascript
use order_logs_db

db.createCollection("order_events")

db.createUser({
    user: "order_app_user",
    pwd: passwordPrompt(),
    roles: [
        {
            role: "readWrite",
            db: "order_logs_db"
        }
    ]
})

db.order_events.createIndex({ order_id: 1 })
```

Set the application user password in the local .env file.

Install dependencies and test the connection:

```powershell
python -m pip install -r requirements.txt
python mongo_database.py
```

### Connection Test

The Python application successfully connects to MongoDB
using a restricted application user and retrieves
the number of stored event documents.

PostgreSQL remains the primary order database.
MongoDB will be used for order event logging.


### FastAPI and MongoDB Event Logging

- Automatic order event logging
- PostgreSQL and MongoDB integration
- Polyglot persistence architecture
- Event service implementation
- BSON and JSON serialization
- Decimal128 conversion
- UTC timestamps
- Recursive data serialization
- Order event history endpoint
- Row-level locking
- Dual database health check
- Graceful error handling
- Fault tolerance and graceful degradation

### Supported Order Events

| Event | Description |
|---|---|
| ORDER_CREATED | A new order is created |
| ORDER_UPDATED | An existing order is updated |
| ORDER_STATUS_CHANGED | Order status is changed |
| ORDER_DELETED | An order is deleted |

### Event History API

GET /orders/{order_id}/events

Returns the chronological event history of an order,
including events belonging to deleted orders.

### Integration Test Results

- PostgreSQL and MongoDB connectivity
- Automatic event creation
- CRUD integration
- Event history retrieval
- Database failure testing
- Database recovery testing
- Data persistence testing

### Current Architecture

PostgreSQL is the primary source of truth for orders.
MongoDB stores order event history.

### Known Limitations

- Event logging currently uses synchronous communication.
- Failed event writes are logged but not automatically retried.
- Dual writes are not atomic across both databases.
- Event delivery is not guaranteed during MongoDB outages.

These limitations will be addressed in future development
using RabbitMQ, retry mechanisms, and the
Transactional Outbox pattern.


## Docker Containerization

### Completed Features

- Docker Client, Daemon and Engine
- Container lifecycle management
- Container resource monitoring
- Image layers and base images
- Docker build cache
- Custom Dockerfile implementation
- Build context management
- Sensitive file exclusion using .dockerignore
- Custom FastAPI Docker image

### Docker Image Configuration

- Image name: order-api
- Image tag: 1.0
- Base image: python:3.14-slim
- Working directory: /app
- Application port: 8000

### Build the Docker Image

```powershell
docker build -t order-api:1.0 .
```

### List Docker Images

```powershell
docker images
```

### Inspect Image Layers

```powershell
docker history order-api:1.0
```

### Security

Sensitive environment variables are excluded
from the Docker build context.

Only required application source files are
copied into the Docker image.

Database credentials are not embedded
in the Docker image.


### Docker Networking

Create a user-defined bridge network:

```powershell
docker network create --driver bridge order-network
```

Connect existing database containers:

```powershell
docker network connect order-network order-postgres
docker network connect order-network order-mongo
```

### Run the FastAPI Container

```powershell
docker run -d --name order-api --network order-network --env-file .env -e DB_HOST=order-postgres -e DB_PORT=5432 -e MONGO_HOST=order-mongo -e MONGO_PORT=27017 -p 127.0.0.1:8000:8000 order-api:1.0
```

API documentation:

http://127.0.0.1:8000/docs

### Container Architecture

| Container | Purpose | Internal Port | Host Port |
|---|---|---|---|
| order-api | FastAPI | 8000 | 8000 |
| order-postgres | PostgreSQL | 5432 | 5433 |
| order-mongo | MongoDB | 27017 | 27017 |

All containers communicate through the order-network
bridge network.

### Storage Management

- Docker volumes
- Persistent database storage
- Bind mounts
- Read-only and read-write mounts
- Stateless API architecture

### Integration Test Results

- Container-to-container communication
- PostgreSQL and MongoDB connectivity
- CRUD operations
- Automatic event logging
- Container restart testing
- API container recreation testing
- Data persistence after API recreation

### Container Management

```powershell
docker ps
docker logs order-api
docker stats --no-stream
docker restart order-api
```

## Docker Compose Integration

The application is managed as a multi-container system
using Docker Compose.

### Services

| Service | Technology | Port |
|---|---|---|
| api | FastAPI | 8000 |
| postgres | PostgreSQL 17 | 5433 |
| mongo | MongoDB 8.0 | 27017 |

### Features

- Multi-container orchestration
- YAML-based configuration
- Service discovery
- Environment variable management
- Health checks
- Service dependencies
- Automatic restart policies
- External Docker network
- Persistent database volumes

### Required Existing Resources

This configuration uses the following external resources:

- order-network
- order_postgres_data
- order_mongo_data

Existing database initialization and MongoDB application
user configuration are required.

### Start the Application

```bash
docker compose up -d --build
```

### Stop the Application

```bash
docker compose stop
```

### Restart the Application

```bash
docker compose restart
```

### Remove Containers

```bash
docker compose down
```

External database volumes and networks are preserved.

### Monitoring

```bash
docker compose ps
docker compose logs
docker compose logs -f api
```

### Completed Tests

- Service connectivity
- Database connectivity
- Health checks
- Service restart
- Container recreation
- Persistent data verification
- Docker Compose lifecycle management

## Queue and Asynchronous Communication

### Completed Topics

- FIFO queue structure
- Producer and Consumer pattern
- Synchronous communication
- Asynchronous communication
- Python asyncio
- Multithreading
- Blocking and non-blocking operations
- Concurrent task execution

### Practical Examples

- examples/queue_demo.py
- examples/sync_demo.py
- examples/async_demo.py
- examples/threading_demo.py


## RabbitMQ Message Broker Integration

### Configuration

- RabbitMQ 4.4.1
- Python Pika library
- AMQP protocol
- Management interface
- Docker Compose integration
- Persistent RabbitMQ volume

### Ports

| Port | Purpose |
|---|---|
| 5672 | AMQP communication |
| 15672 | Management interface |

### Completed Features

- Producer and Consumer implementation
- Asynchronous message communication
- Queue declaration
- Manual message acknowledgment
- ACK and NACK mechanisms
- Message redelivery
- Durable queues
- Persistent messages
- Publisher confirms
- Consumer prefetch
- Work queues
- Consumer recovery testing
- Message persistence testing
- Dead Letter Exchange
- Dead Letter Queue

### Run Producer

```bash
python rabbitmq_producer.py
```

### Run Consumer

```bash
python rabbitmq_consumer.py
```

### Run NACK Test

```bash
python examples/rabbitmq_nack_demo.py
```

### Run Dead Letter Queue Test

```bash
python examples/rabbitmq_dlq_demo.py
```

### Management Interface

http://127.0.0.1:15672

### Current Limitations

RabbitMQ communication currently uses demonstration events.

Production database integration, bounded retry mechanisms,
idempotent consumers and transactional outbox implementation
are planned for the next development stage.

### Next Development Stage

- FastAPI and RabbitMQ integration
- PostgreSQL order event publishing
- MongoDB asynchronous event logging
- Transactional Outbox Pattern

## PostgreSQL and RabbitMQ Integration

The Order Management API implements an event-driven
architecture using PostgreSQL, RabbitMQ and MongoDB.

### Architecture

FastAPI
  -> PostgreSQL (orders + outbox_events)
  -> Outbox Publisher
  -> RabbitMQ
  -> Consumer Worker
  -> MongoDB

### API Version

3.1.0

### Docker Compose Services

| Service | Responsibility |
|---|---|
| order-api | REST API and order management |
| order-postgres | Order and outbox storage |
| order-mongo | Event history and audit trail |
| order-rabbitmq | Message broker |
| order-worker | Asynchronous event processing |
| order-publisher | Outbox event publishing |

### Supported Events

- ORDER_CREATED
- ORDER_UPDATED
- ORDER_STATUS_CHANGED
- ORDER_DELETED

### Reliability Features

- Transactional Outbox Pattern
- Atomic database transactions
- Publisher confirmations
- Persistent messages
- Durable queues
- Manual message acknowledgment
- Idempotent consumer
- Unique event identifiers
- Duplicate message prevention
- Worker recovery
- Delayed retries
- Dead Letter Queue
- Eventual consistency

### Outbox Publisher

The publisher periodically reads pending events
from PostgreSQL and publishes them to RabbitMQ.

- Polling interval: 3 seconds
- Retry delay: 5 seconds
- Maximum failed attempts: 10
- Row locking: FOR UPDATE SKIP LOCKED

Outbox statuses:

- pending
- published
- failed

### RabbitMQ Queues

| Queue | Purpose |
|---|---|
| order_events | Main event queue |
| order_events_retry | Delayed retry queue |
| order_events_dead | Dead letter queue |

Consumer retry delay: 5 seconds.

Maximum consumer retries: 3.

### Database Migration

Run the following command from PowerShell
after PostgreSQL is running:

```powershell
Get-Content -Raw migrations/001_create_outbox_events.sql | docker compose exec -T postgres psql -U order_user -d order_db -v ON_ERROR_STOP=1
```

### Test Scenarios

- CRUD operations
- Event serialization
- Producer and consumer communication
- Duplicate message handling
- Worker offline and recovery
- Outbox event publishing
- Atomic transaction rollback
- RabbitMQ outage and recovery
- MongoDB outage and retry
- Invalid message handling
- Dead letter queue routing

### Start Application

```powershell
docker compose up -d --build
```

### Stop Application

```powershell
docker compose stop
```

### Monitoring

```powershell
docker compose ps
docker compose logs --tail 30 publisher
docker compose logs --tail 30 worker
```

### Service Interfaces

- Swagger: http://127.0.0.1:8000/docs
- RabbitMQ: http://127.0.0.1:15672

### Known Limitations

- Classic queue retry forwarding does not guarantee
  delivery under every broker failure scenario.
- Failed outbox events require manual recovery.
- Dead letter messages require manual inspection
  and controlled replay.
- Database migrations are currently applied manually.
- External PostgreSQL and MongoDB volumes and the
  shared Docker network must exist before startup.
- Exactly-once message delivery is not guaranteed.
  Consumer idempotency prevents duplicate event records.

### Next Development Stage

- Apache Kafka integration
- gRPC service communication
- Final system integration

## Apache Kafka Integration

Apache Kafka is used for event streaming and
independent consumption of order events.

### Configuration

- Apache Kafka 4.1.2
- KRaft architecture
- Confluent Kafka Python client
- Docker Compose integration
- Persistent Kafka storage

### Connection

- Host address: localhost:9092
- Docker address: kafka:29092
- Topic: order-events
- Partitions: 3
- Replication factor: 1
- Consumer group: order-analytics-group

### Implemented Features

- Kafka Producer and Consumer
- Topic and partition management
- Event replay
- Consumer groups
- Manual offset commits
- Consumer lag monitoring
- Producer idempotence
- Delivery confirmation
- RabbitMQ to Kafka event forwarding
- Order ID based partitioning

### Event Flow

FastAPI
  -> PostgreSQL
  -> Transactional Outbox
  -> RabbitMQ
  -> Consumer Worker
      -> MongoDB
      -> Kafka
          -> Analytics Consumer

### New Docker Services

| Service | Responsibility |
|---|---|
| order-kafka | Event streaming broker |
| order-kafka-consumer | Order event consumption |

### Monitoring

```powershell
docker compose logs --tail 30 kafka-consumer
```

### Known Limitations

- Single Kafka broker for local development.
- PLAINTEXT communication in the development environment.
- End-to-end exactly-once delivery is not guaranteed.
- Duplicate Kafka events may occur after message redelivery.
- Analytics consumer currently displays events without
  persistent analytical processing.

### Next Development Stage

- gRPC service communication
- Final system integration and testing

## gRPC Integration

The project includes a gRPC service for synchronous
communication between applications and microservices.

### Technologies

- gRPC
- Protocol Buffers
- Python grpcio
- PostgreSQL
- Docker Compose
- HTTP/2

### Available RPC Methods

| Method | Description |
|---|---|
| GetOrder | Retrieves an order by its ID |
| ListOrders | Retrieves all available orders |

### Connection Addresses

- Host: localhost:50051
- Docker network: grpc:50051

### Implemented Features

- Protocol Buffers service definition
- Automatic Python code generation
- gRPC Server and Client
- PostgreSQL integration
- Concurrent request processing
- Request validation
- gRPC status code handling
- Docker container communication
- Connection readiness health check

### Known Limitations

- Insecure gRPC connection for local development.
- Authentication and authorization are not implemented.
- ListOrders does not currently support pagination.

### Running the Client

Local client:

    python grpc_client.py

Docker network client:

    docker compose exec -e GRPC_TARGET=grpc:50051 api python grpc_client.py

## Final Project Status

The Backend Internship Project is a containerized
order management system that combines synchronous
and asynchronous communication technologies.

### Completed Development

- REST API with FastAPI
- PostgreSQL relational database
- MongoDB NoSQL database
- Docker and Docker Compose
- Git and GitHub version control
- Synchronous and asynchronous queues
- RabbitMQ message processing
- Transactional Outbox Pattern
- Retry and Dead Letter Queue mechanisms
- Apache Kafka event streaming
- Consumer groups and offset management
- gRPC service communication
- Protocol Buffers
- Docker network communication
- Environment variable management

### System Architecture

REST Client -> FastAPI -> PostgreSQL

PostgreSQL -> Transactional Outbox
           -> Outbox Publisher
           -> RabbitMQ
           -> Consumer Worker
               -> MongoDB
               -> Apache Kafka
                   -> Analytics Consumer

gRPC Client -> gRPC Server -> PostgreSQL

### Docker Services

| Container | Responsibility |
|---|---|
| order-api | REST API |
| order-postgres | Relational database |
| order-mongo | NoSQL event storage |
| order-rabbitmq | Message broker |
| order-worker | Asynchronous event processing |
| order-publisher | Transactional outbox publishing |
| order-kafka | Event streaming |
| order-kafka-consumer | Kafka event consumption |
| order-grpc | gRPC service |

### Service Addresses

| Service | Address |
|---|---|
| REST API | localhost:8000 |
| Swagger UI | localhost:8000/docs |
| PostgreSQL | localhost:5433 |
| MongoDB | localhost:27017 |
| RabbitMQ | localhost:5672 |
| RabbitMQ Management | localhost:15672 |
| Kafka | localhost:9092 |
| gRPC | localhost:50051 |

### Starting the Existing Environment

    docker compose up -d --build

### Checking Services

    docker compose ps

### Stopping the Environment

    docker compose stop

### Security

- Environment variables are stored in the .env file.
- Sensitive credentials are excluded from Git.
- The .env.example file provides configuration templates.
- Published service ports are restricted to localhost.

### Known Limitations

- The system is designed for local development.
- Production authentication and TLS are not implemented.
- Kafka operates with a single broker.
- End-to-end exactly-once delivery is not guaranteed.
- Fresh installations require initial database,
  network, volume, user and Kafka topic configuration.
- Final end-to-end update and delete regression tests
  were not repeated after the last integration.

### Conclusion

This project demonstrates the integration of modern
backend technologies, database systems, message brokers,
event streaming, containerization and inter-service
communication within a single backend architecture.

Developed by Kayra Ege Kosaoglu as part of an
internship learning and development project.
