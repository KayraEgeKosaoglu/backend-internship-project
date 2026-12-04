
from queue import Queue

order_queue = Queue()

# Producer
def produce_order(order):
    order_queue.put(order)
    print(f"[PRODUCER] Added: {order}")


# Consumer
def consume_orders():
    while not order_queue.empty():
        order = order_queue.get()

        print(f"[CONSUMER] Processing: {order}")

        order_queue.task_done()


# Add orders to the queue
produce_order("Order-101")
produce_order("Order-102")
produce_order("Order-103")

print(f"\nQueue size: {order_queue.qsize()}")

# Process orders
print("\nProcessing orders...")

consume_orders()

print(f"\nRemaining orders: {order_queue.qsize()}")
