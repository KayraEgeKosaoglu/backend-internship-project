
import os
import grpc

import order_pb2
import order_pb2_grpc

from dotenv import load_dotenv


load_dotenv()


GRPC_TARGET = os.getenv(
    "GRPC_TARGET",
    "localhost:50051"
)


def print_order(order):

    print(f"Order ID: {order.id}")
    print(f"Product: {order.product_name}")
    print(f"Quantity: {order.quantity}")
    print(f"Price: {order.price}")
    print(f"Total Price: {order.total_price}")
    print(f"Status: {order.status}")
    print(f"Created At: {order.created_at}")


def get_order(stub, order_id):

    request = order_pb2.GetOrderRequest(
        order_id=order_id
    )

    try:

        response = stub.GetOrder(
            request,
            timeout=10
        )

        print("\n[SUCCESS] Order received.")

        print_order(response)

    except grpc.RpcError as error:

        print(f"[ERROR] {error.code().name}")
        print(error.details())


def list_orders(stub):

    request = order_pb2.ListOrdersRequest()

    try:

        response = stub.ListOrders(
            request,
            timeout=10
        )

        print(
            f"\n[SUCCESS] Total orders: "
            f"{len(response.orders)}"
        )

        for order in response.orders:

            print("-" * 40)

            print_order(order)

    except grpc.RpcError as error:

        print(f"[ERROR] {error.code().name}")
        print(error.details())


def main():

    with grpc.insecure_channel(GRPC_TARGET) as channel:

        stub = order_pb2_grpc.OrderServiceStub(
            channel
        )

        while True:

            print("\n===== gRPC Order Client =====")
            print("1. Get order by ID")
            print("2. List all orders")
            print("3. Exit")

            choice = input("Select: ")

            if choice == "1":

                try:

                    order_id = int(
                        input("Order ID: ")
                    )

                    get_order(stub, order_id)

                except ValueError:

                    print("Invalid order ID.")

            elif choice == "2":

                list_orders(stub)

            elif choice == "3":

                print("[INFO] Client stopped.")
                break

            else:

                print("Invalid selection.")


if __name__ == "__main__":

    main()
