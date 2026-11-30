
import logging
import psycopg

from datetime import datetime, timezone
from decimal import Decimal
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from bson import ObjectId
from bson.decimal128 import Decimal128
from pymongo.errors import PyMongoError

from database import get_connection
from event_service import log_event, get_order_events
from mongo_database import mongo_client


logger = logging.getLogger(__name__)


app = FastAPI(
    title="Order Management API",
    version="2.1.0"
)


# ==============================
# DATA MODELS
# ==============================

class Order(BaseModel):
    product_name: str = Field(
        min_length=1,
        max_length=255
    )

    quantity: int = Field(
        gt=0,
        le=2147483647
    )

    price: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )


class OrderStatus(BaseModel):
    status: Literal[
        "created",
        "processing",
        "completed",
        "cancelled"
    ]


# ==============================
# EVENT LOGGING
# ==============================

def safe_log_event(event_type, order_id, details):

    try:
        log_event(event_type, order_id, details)
        return True

    except PyMongoError:
        logger.error(
            "MongoDB event logging failed. "
            "Event: %s, Order ID: %s",
            event_type,
            order_id
        )

        return False


# ==============================
# BSON TO JSON CONVERSION
# ==============================

def convert_bson(value):

    if isinstance(value, ObjectId):
        return str(value)

    if isinstance(value, Decimal128):
        return str(value.to_decimal())

    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)

        return value.isoformat()

    if isinstance(value, dict):
        return {
            key: convert_bson(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [
            convert_bson(item)
            for item in value
        ]

    return value


# ==============================
# ROOT ENDPOINT
# ==============================

@app.get("/")
def root():

    return {
        "message": "Welcome to Order Management API"
    }


# ==============================
# HEALTH CHECK
# ==============================

@app.get("/health")
def health_check():

    postgres_status = "disconnected"
    mongo_status = "disconnected"

    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1;")

        postgres_status = "connected"

    except psycopg.Error:
        logger.error("PostgreSQL connection failed")

    try:
        mongo_client.admin.command("ping")
        mongo_status = "connected"

    except PyMongoError:
        logger.error("MongoDB connection failed")

    result = {
        "status": "healthy",
        "postgresql": postgres_status,
        "mongodb": mongo_status
    }

    if (
        postgres_status != "connected"
        or mongo_status != "connected"
    ):
        result["status"] = "degraded"

        raise HTTPException(
            status_code=503,
            detail=result
        )

    return result


# ==============================
# GET ALL ORDERS
# ==============================

@app.get("/orders")
def get_orders():

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                "SELECT * FROM orders ORDER BY id;"
            )

            return cursor.fetchall()


# ==============================
# CREATE ORDER
# ==============================

@app.post("/orders", status_code=201)
def create_order(order: Order):

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO orders
                    (product_name, quantity, price)
                VALUES (%s, %s, %s)
                RETURNING *;
                """,
                (
                    order.product_name,
                    order.quantity,
                    order.price
                )
            )

            new_order = cursor.fetchone()

    safe_log_event(
        "ORDER_CREATED",
        new_order["id"],
        new_order
    )

    return new_order


# ==============================
# GET ORDER BY ID
# ==============================

@app.get("/orders/{order_id}")
def get_order(order_id: int):

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                "SELECT * FROM orders WHERE id = %s;",
                (order_id,)
            )

            order = cursor.fetchone()

            if order is None:
                raise HTTPException(
                    status_code=404,
                    detail="Order not found"
                )

            return order


# ==============================
# UPDATE ORDER
# ==============================

@app.put("/orders/{order_id}")
def update_order(order_id: int, data: Order):

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                UPDATE orders
                SET product_name = %s,
                    quantity = %s,
                    price = %s
                WHERE id = %s
                RETURNING *;
                """,
                (
                    data.product_name,
                    data.quantity,
                    data.price,
                    order_id
                )
            )

            order = cursor.fetchone()

            if order is None:
                raise HTTPException(
                    status_code=404,
                    detail="Order not found"
                )

    safe_log_event(
        "ORDER_UPDATED",
        order_id,
        order
    )

    return order


# ==============================
# UPDATE ORDER STATUS
# ==============================

@app.patch("/orders/{order_id}/status")
def update_order_status(
    order_id: int,
    data: OrderStatus
):

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT status
                FROM orders
                WHERE id = %s
                FOR UPDATE;
                """,
                (order_id,)
            )

            old_order = cursor.fetchone()

            if old_order is None:
                raise HTTPException(
                    status_code=404,
                    detail="Order not found"
                )

            cursor.execute(
                """
                UPDATE orders
                SET status = %s
                WHERE id = %s
                RETURNING *;
                """,
                (
                    data.status,
                    order_id
                )
            )

            order = cursor.fetchone()

    if old_order["status"] != order["status"]:
        safe_log_event(
            "ORDER_STATUS_CHANGED",
            order_id,
            {
                "old_status": old_order["status"],
                "new_status": order["status"],
                "order": order
            }
        )

    return order


# ==============================
# DELETE ORDER
# ==============================

@app.delete("/orders/{order_id}")
def delete_order(order_id: int):

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                DELETE FROM orders
                WHERE id = %s
                RETURNING *;
                """,
                (order_id,)
            )

            deleted_order = cursor.fetchone()

            if deleted_order is None:
                raise HTTPException(
                    status_code=404,
                    detail="Order not found"
                )

    safe_log_event(
        "ORDER_DELETED",
        order_id,
        deleted_order
    )

    return {
        "message": "Order deleted successfully",
        "id": order_id
    }


# ==============================
# GET ORDER EVENT HISTORY
# ==============================

@app.get("/orders/{order_id}/events")
def order_event_history(order_id: int):

    try:

        events = get_order_events(order_id)

        return {
            "order_id": order_id,
            "total_events": len(events),
            "events": convert_bson(events)
        }

    except PyMongoError:

        raise HTTPException(
            status_code=503,
            detail="MongoDB unavailable"
        )
