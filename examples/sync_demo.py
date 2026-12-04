
import time


def process_order(order_id):
    print(f"Processing order: {order_id}")

    time.sleep(2)

    print(f"Completed order: {order_id}")


start_time = time.perf_counter()

process_order(101)
process_order(102)
process_order(103)

end_time = time.perf_counter()

print(f"\nTotal time: {end_time - start_time:.2f} seconds")
