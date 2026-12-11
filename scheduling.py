from collections import deque
from models import Process, Slice, Result


def build_results(processes, timeline):
    """Turn a Gantt timeline into waiting/turnaround/response times."""
    results = []
    for p in processes:
        my_slices = [s for s in timeline if s.pid == p.pid]
        first_start = my_slices[0].start
        completion = my_slices[-1].end

        turnaround = completion - p.arrival
        waiting = turnaround - p.burst
        response = first_start - p.arrival

        results.append(Result(p.pid, p.arrival, p.burst,
                              completion, turnaround, waiting, response))
    return results


def fcfs(processes):
    """First Come First Served: run in order of arrival."""
    ordered = sorted(processes, key=lambda p: p.arrival)
    timeline = []
    now = 0
    for p in ordered:
        if now < p.arrival:      # CPU is idle until the process arrives
            now = p.arrival
        timeline.append(Slice(p.pid, now, now + p.burst))
        now += p.burst
    return timeline
def _non_preemptive(processes, key):
    """Shared logic: at each moment, pick the best process among those that have arrived."""
    waiting = sorted(processes, key=lambda p: p.arrival)
    timeline = []
    now = 0
    while waiting:
        ready = [p for p in waiting if p.arrival <= now]
        if not ready:                    # nobody has arrived: CPU idle
            now = waiting[0].arrival
            continue
        chosen = min(ready, key=key)
        waiting.remove(chosen)
        timeline.append(Slice(chosen.pid, now, now + chosen.burst))
        now += chosen.burst
    return timeline


def sjf(processes):
    """Shortest Job First (non-preemptive)."""
    return _non_preemptive(processes, key=lambda p: (p.burst, p.arrival))


def priority(processes):
    """Priority scheduling (non-preemptive). Lower number = higher priority."""
    return _non_preemptive(processes, key=lambda p: (p.priority, p.arrival))
def round_robin(processes, quantum):
    """Each process gets at most `quantum` units of CPU, then goes to the back of the queue."""
    incoming = sorted(processes, key=lambda p: p.arrival)
    remaining = {p.pid: p.burst for p in processes}
    ready = deque()          # the ready queue
    timeline = []
    now = 0
    i = 0                    # next process in `incoming` that hasn't entered the queue

    while i < len(incoming) or ready:
        # move newly arrived processes into the ready queue
        while i < len(incoming) and incoming[i].arrival <= now:
            ready.append(incoming[i])
            i += 1

        if not ready:        # idle until next arrival
            now = incoming[i].arrival
            continue

        current = ready.popleft()
        run_for = min(quantum, remaining[current.pid])
        timeline.append(Slice(current.pid, now, now + run_for))
        now += run_for
        remaining[current.pid] -= run_for

        # processes that arrived while we were running go in BEFORE the preempted one
        while i < len(incoming) and incoming[i].arrival <= now:
            ready.append(incoming[i])
            i += 1

        if remaining[current.pid] > 0:
            ready.append(current)

    return timeline