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

FastAPI event logging integration is planned
for the next development stage.
