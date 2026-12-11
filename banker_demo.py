from banker import compute_need, is_safe, request_resources

AVAILABLE = [3, 3, 2]
MAXIMUM = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]]
ALLOCATION = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]]


def fmt(row):
    return " ".join(f"{x:>2}" for x in row)


def sequence_text(sequence):
    return " -> ".join(f"P{i}" for i in sequence)


def show_table():
    need = compute_need(MAXIMUM, ALLOCATION)
    print(f"{'Proc':<6}{'Allocation':<14}{'Max':<14}{'Need'}")
    for i in range(len(MAXIMUM)):
        print(f"P{i:<5}{fmt(ALLOCATION[i]):<14}{fmt(MAXIMUM[i]):<14}{fmt(need[i])}")
    print("Available (A B C):", fmt(AVAILABLE))


def try_request(pid, request):
    result = request_resources(pid, request, AVAILABLE, MAXIMUM, ALLOCATION)
    print(f"\nP{pid} requests {request}")
    print("  ->", result.reason)
    if result.granted:
        print("  Safe sequence:", sequence_text(result.sequence))


def main():
    print("=== Current state (resources A, B, C) ===")
    show_table()

    safety = is_safe(AVAILABLE, MAXIMUM, ALLOCATION)
    print("\nIs the state safe?", safety.safe)
    print("Safe sequence:", sequence_text(safety.sequence))

    print("\n=== Resource requests ===")
    try_request(1, [1, 0, 2])    # should be granted
    try_request(4, [3, 3, 0])    # enough free, but leads to an unsafe state
    try_request(0, [4, 0, 0])    # not enough free right now
    try_request(1, [5, 0, 0])    # more than P1 ever declared


if __name__ == "__main__":
    main()