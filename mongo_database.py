
import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()


mongo_client = MongoClient(
    host=os.environ["MONGO_HOST"],
    port=int(os.environ["MONGO_PORT"]),
    username=os.environ["MONGO_APP_USERNAME"],
    password=os.environ["MONGO_APP_PASSWORD"],
    authSource=os.environ["MONGO_AUTH_DB"],
    serverSelectionTimeoutMS=5000
)


def get_mongo_database():
    return mongo_client[os.environ["MONGO_DB"]]


def get_events_collection():
    return get_mongo_database()["order_events"]


if __name__ == "__main__":
    try:
        mongo_client.admin.command("ping")

        collection = get_events_collection()

        event_count = collection.count_documents({})

        print("MongoDB connection successful!")
        print("Database:", os.environ["MONGO_DB"])
        print("Collection:", collection.name)
        print("Total events:", event_count)

    finally:
        mongo_client.close()
