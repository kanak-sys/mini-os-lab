import concurrency_demo
import memory_demo
import monitor_demo
import paging_demo
from banker import compute_need, is_safe, request_resources
from main import show as show_schedule
from memory import best_fit, first_fit, worst_fit
from models import Process
from monitor import get_snapshot, list_processes
from paging import fifo, lru, optimal
from scheduling import fcfs, priority, round_robin, sjf

MENU = """
===== MINI OS LAB =====
1. CPU scheduling
2. Memory allocation
3. Page replacement
4. System monitor
5. Concurrency demos
6. Banker's algorithm
0. Exit"""

# Banker's example data (the textbook state from Phase 6)
BANKER_AVAILABLE = [3, 3, 2]
BANKER_MAX = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]]
BANKER_ALLOC = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]]


# ---------- input helpers ----------

def read_numbers(prompt, default, minimum=0):
    """Ask for a list of whole numbers. Pressing Enter uses the default."""
    shown = " ".join(str(x) for x in default)
    while True:
        text = input(f"{prompt} [Enter = {shown}]: ").strip()
        if text == "":
            return list(default)
        try:
            values = [int(x) for x in text.replace(",", " ").split()]
        except ValueError:
            print("Please type whole numbers separated by spaces.")
            continue
        if not values:
            print("Please type at least one number.")
            continue
        if any(v < minimum for v in values):
            print(f"Every number must be at least {minimum}.")
            continue
        return values


def read_number(prompt, default, minimum=0, maximum=None):
    """Ask for one whole number. Pressing Enter uses the default."""
    while True:
        text = input(f"{prompt} [Enter = {default}]: ").strip()
        if text == "":
            return default
        try:
            value = int(text)
        except ValueError:
            print("Please type a whole number.")
            continue
        if value < minimum or (maximum is not None and value > maximum):
            print(f"Please choose a number from {minimum} to {maximum}.")
            continue
        return value


# ---------- one function per menu option ----------

def run_scheduling():
    print("\nEnter one value per process, separated by spaces.")
    arrivals = read_numbers("Arrival times", [0, 1, 2])
    bursts = read_numbers("Burst times", [5, 3, 1], minimum=1)
    priorities = read_numbers("Priorities (lower = more important)", [2, 1, 3])

    if not (len(arrivals) == len(bursts) == len(priorities)):
        print("The three lists must have the same number of values. Try again.")
        return

    processes = [Process(f"P{i + 1}", a, b, p)
                 for i, (a, b, p) in enumerate(zip(arrivals, bursts, priorities))]

    choice = read_number("Algorithm: 1=FCFS 2=SJF 3=Priority 4=Round Robin",
                         1, minimum=1, maximum=4)
    if choice == 1:
        show_schedule("FCFS", processes, fcfs(processes))
    elif choice == 2:
        show_schedule("SJF", processes, sjf(processes))
    elif choice == 3:
        show_schedule("Priority", processes, priority(processes))
    else:
        quantum = read_number("Time quantum", 2, minimum=1)
        show_schedule(f"Round Robin (quantum={quantum})", processes,
                      round_robin(processes, quantum))


def run_memory():
    blocks = read_numbers("Memory block sizes", [100, 500, 200, 300, 600], minimum=1)
    sizes = read_numbers("Process sizes", [212, 417, 112, 426], minimum=1)
    print("\nBlocks:   ", blocks)
    print("Processes:", sizes)
    memory_demo.show("First Fit", first_fit(blocks, sizes))
    memory_demo.show("Best Fit", best_fit(blocks, sizes))
    memory_demo.show("Worst Fit", worst_fit(blocks, sizes))


def run_paging():
    pages = read_numbers("Page reference string",
                         [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2])
    frames = read_number("Number of frames", 3, minimum=1)
    print("\nReference string:", pages)
    print("Frames:", frames)
    paging_demo.show("FIFO", fifo(pages, frames))
    paging_demo.show("LRU", lru(pages, frames))
    paging_demo.show("Optimal", optimal(pages, frames))


def run_monitor():
    print()
    monitor_demo.show_snapshot(get_snapshot(interval=1))
    monitor_demo.show_processes(list_processes(limit=10))


def run_concurrency():
    print("\nThis takes a few seconds...")
    concurrency_demo.main()


def run_banker():
    need = compute_need(BANKER_MAX, BANKER_ALLOC)

    def fmt(row):
        return " ".join(f"{x:>2}" for x in row)

    print(f"\n{'Proc':<6}{'Allocation':<14}{'Max':<14}{'Need'}")
    for i in range(len(BANKER_MAX)):
        print(f"P{i:<5}{fmt(BANKER_ALLOC[i]):<14}{fmt(BANKER_MAX[i]):<14}{fmt(need[i])}")
    print("Available (A B C):", fmt(BANKER_AVAILABLE))

    safety = is_safe(BANKER_AVAILABLE, BANKER_MAX, BANKER_ALLOC)
    print("\nIs the state safe?", safety.safe)
    print("Safe sequence:", " -> ".join(f"P{i}" for i in safety.sequence))

    pid = read_number("\nWhich process makes a request (0-4)", 1, minimum=0, maximum=4)
    request = read_numbers("Request for A B C", [1, 0, 2])
    if len(request) != 3:
        print("A request needs exactly 3 numbers (A, B, C).")
        return

    try:
        result = request_resources(pid, request, BANKER_AVAILABLE,
                                   BANKER_MAX, BANKER_ALLOC)
    except ValueError as error:
        print("Invalid request:", error)
        return

    print(f"\nP{pid} requests {request}")
    print("  ->", result.reason)
    if result.granted:
        print("  Safe sequence:", " -> ".join(f"P{i}" for i in result.sequence))


# ---------- the menu loop ----------

def main():
    actions = {
        "1": run_scheduling,
        "2": run_memory,
        "3": run_paging,
        "4": run_monitor,
        "5": run_concurrency,
        "6": run_banker,
    }
    while True:
        print(MENU)
        choice = input("Choose 0-6: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action is None:
            print("Please type a number from 0 to 6.")
            continue
        try:
            action()
        except KeyboardInterrupt:
            print("\nStopped.")


if __name__ == "__main__":
    main()