
import sys
import psycopg

from pathlib import Path
from decimal import Decimal
from uuid import uuid4

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1])
)

from database import get_connection
from outbox_service import add_outbox_event


product_name = f"Rollback Test {uuid4()}"
order_id = None
event_id = None


try:

    with get_connection() as conn:

        with conn.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO orders (
                    product_name,
                    quantity,
                    price
                )
                VALUES (%s, %s, %s)
                RETURNING *;
                """,
                (
                    product_name,
                    2,
                    Decimal("1500.00")
                )
            )

            order = cursor.fetchone()
            order_id = order["id"]

            print("[SUCCESS] Order created.")
            print(f"Order ID: {order_id}")

            event = add_outbox_event(
                cursor,
                "ORDER_CREATED",
                order_id,
                order
            )

            event_id = event["event_id"]

            print("[SUCCESS] Outbox event created.")
            print(f"Event ID: {event_id}")

            # Simulate an outbox constraint violation
            print("[TEST] Simulating database failure.")

            cursor.execute(
                """
                UPDATE outbox_events
                SET status = 'invalid_status'
                WHERE event_id = %s;
                """,
                (event_id,)
            )

except psycopg.errors.CheckViolation:

    print("[EXPECTED ERROR] Invalid outbox status.")
    print("[ROLLBACK] Transaction reverted.")

else:

    raise AssertionError("Expected failure did not occur.")


with get_connection() as conn:

    with conn.cursor() as cursor:

        cursor.execute(
            "SELECT COUNT(*) AS total FROM orders WHERE id = %s;",
            (order_id,)
        )

        order_count = cursor.fetchone()["total"]

        cursor.execute(
            "SELECT COUNT(*) AS total FROM outbox_events WHERE event_id = %s;",
            (event_id,)
        )

        event_count = cursor.fetchone()["total"]

        print(f"\nRemaining order records: {order_count}")
        print(f"Remaining outbox records: {event_count}")

        assert order_count == 0
        assert event_count == 0

        print("\n[SUCCESS] Atomic rollback test passed.")
