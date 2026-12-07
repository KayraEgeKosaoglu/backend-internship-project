
from psycopg.types.json import Jsonb

from event_serializer import build_order_event


def add_outbox_event(
    cursor,
    event_type,
    order_id,
    details
):

    event = build_order_event(
        event_type,
        order_id,
        details
    )

    cursor.execute(
        """
        INSERT INTO outbox_events (
            event_id,
            event_type,
            order_id,
            payload
        )
        VALUES (%s, %s, %s, %s)
        RETURNING id, event_id, status;
        """,
        (
            event["event_id"],
            event["event_type"],
            event["order_id"],
            Jsonb(event)
        )
    )

    return cursor.fetchone()
