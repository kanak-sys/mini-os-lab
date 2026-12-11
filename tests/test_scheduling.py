from models import Process
from scheduling import fcfs, sjf, priority, round_robin, build_results


def sample():
    return [
        Process("P1", 0, 5, 2),
        Process("P2", 1, 3, 1),
        Process("P3", 2, 1, 3),
    ]


def order(timeline):
    return [s.pid for s in timeline]


def test_fcfs_order():
    assert order(fcfs(sample())) == ["P1", "P2", "P3"]


def test_sjf_order():
    assert order(sjf(sample())) == ["P1", "P3", "P2"]


def test_priority_order():
    assert order(priority(sample())) == ["P1", "P2", "P3"]


def test_round_robin_order():
    assert order(round_robin(sample(), 2)) == ["P1", "P2", "P3", "P1", "P2", "P1"]


def test_fcfs_waiting_time():
    procs = sample()
    results = build_results(procs, fcfs(procs))
    waits = {r.pid: r.waiting for r in results}
    assert waits == {"P1": 0, "P2": 4, "P3": 6}


def test_idle_cpu():
    procs = [Process("A", 0, 2), Process("B", 10, 2)]
    timeline = fcfs(procs)
    assert timeline[1].start == 10   # CPU waited for B to arrive