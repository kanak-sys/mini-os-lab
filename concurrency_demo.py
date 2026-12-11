import time
from multiprocessing import Pool

from concurrency import (
    count_with_threads,
    producer_consumer,
    run_until_stopped,
    sum_of_squares,
    demo_deadlock,
)


def section(title):
    print(f"\n=== {title} ===")


def main():
    section("1. Race condition (4 threads x 500 increments)")
    print("Expected:    2000")
    print("Without lock:", count_with_threads(use_lock=False))
    print("With lock:   ", count_with_threads(use_lock=True))

    section("2. Producer-consumer (buffer size 2, slow consumer)")
    consumed, log = producer_consumer(
        list(range(1, 7)), buffer_size=2, consumer_count=1,
        produce_delay=0.05, consume_delay=0.15,
    )
    for line in log:
        print(line)
    print("Consumed:", consumed)

    section("3. Event: stopping a worker thread")
    print("Worker ticked", run_until_stopped(), "times, then stopped cleanly")

    section("4. Deadlock")
    print("Opposite lock order -> stuck threads:", demo_deadlock(ordered=False))
    print("Same lock order     -> stuck threads:", demo_deadlock(ordered=True))

    section("5. Multiprocessing vs one process (4 heavy tasks)")
    n = 2_000_000
    start = time.time()
    [sum_of_squares(n) for _ in range(4)]
    print(f"One process:   {time.time() - start:.2f}s")

    start = time.time()
    with Pool(4) as pool:
        pool.map(sum_of_squares, [n] * 4)
    print(f"4 processes:   {time.time() - start:.2f}s")


if __name__ == "__main__":
    main()