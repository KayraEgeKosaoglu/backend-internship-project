
import os

from dotenv import load_dotenv
from confluent_kafka.admin import AdminClient


load_dotenv()

KAFKA_BOOTSTRAP_SERVERS = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "localhost:9092"
)

KAFKA_TOPIC = os.getenv(
    "KAFKA_TOPIC",
    "order-events"
)


def get_kafka_config():

    return {
        "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS
    }


if __name__ == "__main__":

    admin = AdminClient(get_kafka_config())

    metadata = admin.list_topics(timeout=10)

    print("[SUCCESS] Kafka connection established.")

    print(f"Broker count: {len(metadata.brokers)}")

    print("\n[TOPICS]")

    for topic in metadata.topics:

        print(f"- {topic}")

    topic = metadata.topics.get(KAFKA_TOPIC)

    if topic is None or topic.error is not None:
        raise RuntimeError("Order events topic unavailable.")

    print(f"\nPartition count: {len(topic.partitions)}")

    print("[SUCCESS] Kafka connection test completed.")
