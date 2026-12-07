
import time
import logging

import pika
import psycopg

from database import get_connection
from rabbitmq_producer import publish_event


POLL_INTERVAL = 3
RETRY_DELAY = 5
MAX_RETRIES = 10


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

logger = logging.getLogger(__name__)


def process_next_event():

    with get_connection() as conn:

        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT id, event_id, payload, retry_count
                FROM outbox_events
                WHERE status = 'pending'
                  AND next_retry_at <= NOW()
                ORDER BY id
                LIMIT 1
                FOR UPDATE SKIP LOCKED;
                """
            )

            event = cursor.fetchone()

            if event is None:
                return False

            try:

                publish_event(event["payload"])

            except (pika.exceptions.AMQPError, OSError) as error:

                retry_count = event["retry_count"] + 1

                status = (
                    "failed"
                    if retry_count >= MAX_RETRIES
                    else "pending"
                )

                cursor.execute(
                    """
                    UPDATE outbox_events
                    SET retry_count = %s,
                        status = %s,
                        last_error = %s,
                        next_retry_at = NOW()
                            + (%s * INTERVAL '1 second')
                    WHERE id = %s;
                    """,
                    (
                        retry_count,
                        status,
                        str(error)[:1000],
                        RETRY_DELAY,
                        event["id"]
                    )
                )

                logger.warning(
                    "Publish failed. Event: %s | "
                    "Retry: %s | Status: %s",
                    event["event_id"],
                    retry_count,
                    status
                )

                return True

            cursor.execute(
                """
                UPDATE outbox_events
                SET status = 'published',
                    published_at = NOW(),
                    last_error = NULL
                WHERE id = %s;
                """,
                (event["id"],)
            )

        # Commit database transaction
        conn.commit()

        logger.info(
            "Event published successfully: %s",
            event["event_id"]
        )

        return True


def start_publisher():

    logger.info("Outbox Publisher started.")
    logger.info(
        "Polling interval: %s seconds",
        POLL_INTERVAL
    )

    try:

        while True:

            try:

                processed = process_next_event()

                if not processed:
                    time.sleep(POLL_INTERVAL)

            except psycopg.Error:

                logger.exception(
                    "PostgreSQL operation failed."
                )

                time.sleep(RETRY_DELAY)

    except KeyboardInterrupt:

        logger.info("Outbox Publisher stopped.")


if __name__ == "__main__":

    start_publisher()
