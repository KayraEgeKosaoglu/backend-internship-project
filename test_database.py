
from database import get_connection


def create_order(product_name, quantity, price):

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO orders
                    (product_name, quantity, price)
                VALUES (%s, %s, %s)
                RETURNING *;
                """,
                (product_name, quantity, price)
            )

            new_order = cursor.fetchone()

    return new_order


def list_orders():

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                "SELECT * FROM orders ORDER BY id;"
            )

            return cursor.fetchall()


if __name__ == "__main__":

    new_order = create_order("Headphones", 2, 1250)

    print("New order created:")
    print(new_order)

    print("\nAll orders:")

    for order in list_orders():
        print(order)
