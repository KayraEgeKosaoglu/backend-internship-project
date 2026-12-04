
import time
import threading
from queue import Queue

order_queue = Queue()


def producer():
    for order_id in range(101, 104):

        order_queue.put(order_id)

        print(f"[PRODUCER] Added: {order_id}")

        time.sleep(1)

    order_queue.put(None)


def consumer():
    while True:

        order_id = order_queue.get()

        if order_id is None:
            order_queue.task_done()
            break

        print(f"[CONSUMER] Processing: {order_id}")

        time.sleep(2)

        print(f"[CONSUMER] Completed: {order_id}")

        order_queue.task_done()


producer_thread = threading.Thread(target=producer)
consumer_thread = threading.Thread(target=consumer)

producer_thread.start()
consumer_thread.start()

producer_thread.join()
consumer_thread.join()

print("\nAll orders processed successfully.")
