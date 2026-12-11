import queue
import threading
import time


# ---------- 1. Race condition ----------

def _bump(counter):
    """Read, wait a tiny moment, then write. The gap is where threads collide."""
    current = counter["value"]
    time.sleep(0.0001)               # gives other threads a chance to run
    counter["value"] = current + 1


def count_with_threads(use_lock, thread_count=4, increments=500):
    """Several threads add 1 to a shared counter. Expected: thread_count * increments."""
    counter = {"value": 0}
    lock = threading.Lock()

    def work():
        for _ in range(increments):
            if use_lock:
                with lock:           # only one thread inside at a time (critical section)
                    _bump(counter)
            else:
                _bump(counter)

    threads = [threading.Thread(target=work) for _ in range(thread_count)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()                     # wait for all threads to finish
    return counter["value"]


# ---------- 2. Producer-consumer (bounded buffer) ----------

def producer_consumer(items, buffer_size=3, consumer_count=1,
                      produce_delay=0.0, consume_delay=0.0):
    """One producer puts items into a buffer of limited size.
    Consumers take them out. Returns (consumed_items, log_lines)."""
    if buffer_size < 1 or consumer_count < 1:
        raise ValueError("buffer_size and consumer_count must be at least 1")

    buffer = queue.Queue(maxsize=buffer_size)   # put() blocks when full, get() blocks when empty
    stop = object()                             # special "no more items" marker
    consumed = []
    log = []
    lock = threading.Lock()
    start = time.time()

    def note(text):
        with lock:
            log.append(f"[{time.time() - start:4.2f}s] {text}")

    def producer():
        for item in items:
            time.sleep(produce_delay)
            buffer.put(item)                    # waits here if the buffer is full
            note(f"Produced {item}")
        for _ in range(consumer_count):
            buffer.put(stop)                    # one stop marker per consumer

    def consumer(name):
        while True:
            item = buffer.get()                 # waits here if the buffer is empty
            if item is stop:
                break
            time.sleep(consume_delay)
            with lock:
                consumed.append(item)
            note(f"Consumer {name} consumed {item}")

    threads = [threading.Thread(target=producer)]
    for n in range(1, consumer_count + 1):
        threads.append(threading.Thread(target=consumer, args=(n,)))
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return consumed, log


# ---------- 3. Event: telling a thread to stop ----------

def run_until_stopped(duration=0.3, interval=0.05):
    """A worker 'ticks' repeatedly until the main thread sets the stop Event."""
    stop = threading.Event()
    ticks = []

    def worker():
        while not stop.is_set():
            ticks.append(1)
            stop.wait(interval)      # sleeps, but wakes up immediately if stop is set

    thread = threading.Thread(target=worker)
    thread.start()
    time.sleep(duration)
    stop.set()                       # signal the worker
    thread.join()
    return len(ticks)


# ---------- 4. CPU-heavy work (used for multiprocessing) ----------

def sum_of_squares(n):
    return sum(i * i for i in range(n))


# ---------- 5. Deadlock ----------

def demo_deadlock(ordered):
    """Two threads each need lock A and lock B.
    ordered=False: they take the locks in opposite order -> deadlock.
    ordered=True:  both take A then B -> no deadlock.
    Uses timeouts so the program never really freezes.
    Returns the names of threads that got stuck."""
    lock_a = threading.Lock()
    lock_b = threading.Lock()
    barrier = threading.Barrier(2, timeout=5)   # makes both threads hold their first lock
    stuck = []

    def worker(name, first, second, sync):
        with first:
            if sync:
                barrier.wait()
            got_it = second.acquire(timeout=0.5)
            if got_it:
                second.release()
            else:
                stuck.append(name)               # waited too long: deadlock

    if ordered:
        t1 = threading.Thread(target=worker, args=("T1", lock_a, lock_b, False))
        t2 = threading.Thread(target=worker, args=("T2", lock_a, lock_b, False))
    else:
        t1 = threading.Thread(target=worker, args=("T1", lock_a, lock_b, True))
        t2 = threading.Thread(target=worker, args=("T2", lock_b, lock_a, True))

    t1.start()
    t2.start()
    t1.join()
    t2.join()
    return stuck