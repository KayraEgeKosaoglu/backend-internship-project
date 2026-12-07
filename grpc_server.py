
import os
import grpc
import psycopg

from concurrent import futures

import order_pb2
import order_pb2_grpc

from database import get_connection


GRPC_PORT = os.getenv("GRPC_PORT", "50051")
GRPC_HOST = os.getenv("GRPC_HOST", "127.0.0.1")


def convert_order(order):

    return order_pb2.OrderResponse(
        id=order["id"],
        product_name=order["product_name"],
        quantity=order["quantity"],
        price=str(order["price"]),
        total_price=str(order["total_price"]),
        status=order["status"],
        created_at=order["created_at"].isoformat()
    )


class OrderService(order_pb2_grpc.OrderServiceServicer):

    def GetOrder(self, request, context):

        print(
            f"[gRPC] GetOrder request: "
            f"{request.order_id}"
        )

        if request.order_id <= 0:

            context.abort(
                grpc.StatusCode.INVALID_ARGUMENT,
                "Invalid order ID"
            )

        try:

            with get_connection() as conn:

                with conn.cursor() as cursor:

                    cursor.execute(
                        """
                        SELECT *
                        FROM orders
                        WHERE id = %s;
                        """,
                        (request.order_id,)
                    )

                    order = cursor.fetchone()

        except psycopg.Error:

            context.abort(
                grpc.StatusCode.UNAVAILABLE,
                "Database unavailable"
            )

        if order is None:

            context.abort(
                grpc.StatusCode.NOT_FOUND,
                "Order not found"
            )

        print("[SUCCESS] Order retrieved.")

        return convert_order(order)


    def ListOrders(self, request, context):

        print("[gRPC] ListOrders request received.")

        try:

            with get_connection() as conn:

                with conn.cursor() as cursor:

                    cursor.execute(
                        """
                        SELECT *
                        FROM orders
                        ORDER BY id;
                        """
                    )

                    orders = cursor.fetchall()

        except psycopg.Error:

            context.abort(
                grpc.StatusCode.UNAVAILABLE,
                "Database unavailable"
            )

        response = order_pb2.ListOrdersResponse(
            orders=[
                convert_order(order)
                for order in orders
            ]
        )

        print(f"[SUCCESS] {len(orders)} orders retrieved.")

        return response


def serve():

    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10)
    )

    order_pb2_grpc.add_OrderServiceServicer_to_server(
        OrderService(),
        server
    )

    server.add_insecure_port(
        f"{GRPC_HOST}:{GRPC_PORT}"
    )

    server.start()

    print("[SUCCESS] gRPC Server started.")
    print(f"[INFO] Listening on port {GRPC_PORT}")

    try:

        server.wait_for_termination()

    except KeyboardInterrupt:

        server.stop(0).wait()

        print("\n[INFO] gRPC Server stopped.")


if __name__ == "__main__":

    serve()
