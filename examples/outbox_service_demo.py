
import sys

from pathlib import Path
from decimal import Decimal

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1])
)

from database import get_connection
from outbox_service import add_outbox_event


test_order = {
    "id": 2002,
    "product_name": "Outbox Test Product",
    "quantity": 2,
    "price": Decimal("1500.50"),
    "total_price": Decimal("3001.00"),
    "status": "created"
}


with get_connection() as conn:

    with conn.cursor() as cursor:

        result = add_outbox_event(
            cursor,
            "ORDER_CREATED",
            test_order["id"],
            test_order
        )

        print("[SUCCESS] Outbox event created.")

        print(f"Outbox ID: {result['id']}")
        print(f"Event ID: {result['event_id']}")
        print(f"Status: {result['status']}")

        cursor.execute(
            """
            SELECT payload
            FROM outbox_events
            WHERE id = %s;
            """,
            (result["id"],)
        )

        event = cursor.fetchone()

        print("\n[PAYLOAD]")
        print(event["payload"])

    conn.rollback()

    print("\n[ROLLBACK] Test transaction reverted.")
    print("[SUCCESS] Outbox service test completed.")
