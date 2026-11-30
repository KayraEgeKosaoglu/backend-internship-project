
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
from decimal import Decimal

import psycopg

from database import get_connection


app = FastAPI(
    title="Order Management API",
    version="2.0.0"
)


class Order(BaseModel):
    product_name: str = Field(
        min_length=1, max_length=255
    )
    quantity: int = Field(gt=0, le=2147483647)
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


@app.get("/")
def root():
    return {
        "message": "Welcome to Order Management API"
    }


@app.get("/health")
def health_check():
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1;")

        return {
            "status": "healthy",
            "database": "connected"
        }

    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )


@app.get("/orders")
def get_orders():
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM orders ORDER BY id;"
            )

            return cursor.fetchall()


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

            return cursor.fetchone()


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

            return order


@app.patch("/orders/{order_id}/status")
def update_order_status(
    order_id: int,
    data: OrderStatus
):
    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                UPDATE orders
                SET status = %s
                WHERE id = %s
                RETURNING *;
                """,
                (data.status, order_id)
            )

            order = cursor.fetchone()

            if order is None:
                raise HTTPException(
                    status_code=404,
                    detail="Order not found"
                )

            return order


@app.delete("/orders/{order_id}")
def delete_order(order_id: int):
    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                DELETE FROM orders
                WHERE id = %s
                RETURNING id;
                """,
                (order_id,)
            )

            deleted_order = cursor.fetchone()

            if deleted_order is None:
                raise HTTPException(
                    status_code=404,
                    detail="Order not found"
                )

            return {
                "message": "Order deleted successfully",
                "id": deleted_order["id"]
            }
