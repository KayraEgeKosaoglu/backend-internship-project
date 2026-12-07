
FROM python:3.14-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

COPY main.py .
COPY database.py .
COPY mongo_database.py .
COPY event_service.py .

COPY event_serializer.py .
COPY rabbitmq_connection.py .
COPY rabbitmq_producer.py .
COPY rabbitmq_consumer.py .

COPY outbox_service.py .
COPY outbox_publisher.py .

COPY kafka_connection.py .
COPY kafka_producer.py .
COPY kafka_consumer.py .

COPY grpc_server.py .
COPY grpc_client.py .
COPY proto/ ./proto/

RUN python -m grpc_tools.protoc -I./proto --python_out=. --grpc_python_out=. ./proto/order.proto

EXPOSE 8000
EXPOSE 50051

CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
