
import asyncio
import time


async def process_order(order_id):
    print(f"Processing order: {order_id}")

    await asyncio.sleep(2)

    print(f"Completed order: {order_id}")


async def main():
    start_time = time.perf_counter()

    await asyncio.gather(
        process_order(101),
        process_order(102),
        process_order(103)
    )

    end_time = time.perf_counter()

    print(f"\nTotal time: {end_time - start_time:.2f} seconds")


asyncio.run(main())
