from dataclasses import dataclass


@dataclass
class SafetyResult:
    safe: bool
    sequence: list      # order in which processes can finish (empty if unsafe)


@dataclass
class RequestResult:
    granted: bool
    reason: str
    sequence: list      # safe sequence found (empty if not granted)
    available: list     # available resources after this decision
    allocation: list    # allocation table after this decision


def _fits(a, b):
    """True if every number in a is <= the matching number in b."""
    return all(x <= y for x, y in zip(a, b))


def _copy(table):
    return [list(row) for row in table]


def _validate(available, maximum, allocation):
    if len(maximum) != len(allocation):
        raise ValueError("maximum and allocation need the same number of processes")
    kinds = len(available)
    for row in list(maximum) + list(allocation):
        if len(row) != kinds:
            raise ValueError("every row must have one number per resource type")
    if any(x < 0 for x in available):
        raise ValueError("numbers cannot be negative")
    for m_row, a_row in zip(maximum, allocation):
        if any(x < 0 for x in m_row + a_row):
            raise ValueError("numbers cannot be negative")
        if not _fits(a_row, m_row):
            raise ValueError("a process cannot hold more than its maximum")


def compute_need(maximum, allocation):
    """Need = Max - Allocation, for every process."""
    return [[m - a for m, a in zip(m_row, a_row)]
            for m_row, a_row in zip(maximum, allocation)]


def is_safe(available, maximum, allocation):
    """The safety algorithm: can all processes finish in some order?"""
    _validate(available, maximum, allocation)
    need = compute_need(maximum, allocation)
    count = len(maximum)

    work = list(available)            # resources we could hand out right now
    finished = [False] * count
    sequence = []

    progress = True
    while progress:
        progress = False
        for i in range(count):
            if not finished[i] and _fits(need[i], work):
                # process i can finish, then it gives back everything it holds
                work = [w + a for w, a in zip(work, allocation[i])]
                finished[i] = True
                sequence.append(i)
                progress = True

    return SafetyResult(len(sequence) == count, sequence)


def request_resources(pid, request, available, maximum, allocation):
    """Decide whether process `pid` may have `request` right now.
    The input tables are never changed. The new tables are in the result."""
    _validate(available, maximum, allocation)
    if not 0 <= pid < len(maximum):
        raise ValueError("no such process")
    if len(request) != len(available) or any(x < 0 for x in request):
        raise ValueError("request must have one non-negative number per resource type")

    same_available = list(available)
    same_allocation = _copy(allocation)
    need = compute_need(maximum, allocation)

    # Check 1: the process may not ask for more than it declared
    if not _fits(request, need[pid]):
        return RequestResult(False, "denied: request exceeds the process's maximum claim",
                             [], same_available, same_allocation)

    # Check 2: the resources must actually be free
    if not _fits(request, available):
        return RequestResult(False, "must wait: not enough resources available",
                             [], same_available, same_allocation)

    # Check 3: pretend to grant it, then test if the system is still safe
    new_available = [a - r for a, r in zip(available, request)]
    new_allocation = _copy(allocation)
    new_allocation[pid] = [a + r for a, r in zip(allocation[pid], request)]

    check = is_safe(new_available, maximum, new_allocation)
    if check.safe:
        return RequestResult(True, "granted: system stays safe",
                             check.sequence, new_available, new_allocation)
    return RequestResult(False, "denied: would leave the system in an unsafe state",
                         [], same_available, same_allocation)