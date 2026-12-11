import os

from monitor import get_snapshot, list_processes


def test_snapshot_values_are_in_range():
    s = get_snapshot(interval=0.1)
    assert 0 <= s.cpu_percent <= 100
    assert 0 <= s.memory_percent <= 100
    assert 0 <= s.disk_percent <= 100
    assert 0 < s.memory_used <= s.memory_total
    assert 0 < s.disk_used <= s.disk_total


def test_process_limit_is_respected():
    assert len(list_processes(limit=3)) <= 3


def test_processes_sorted_by_memory():
    procs = list_processes(limit=None)
    memory = [p.memory_mb for p in procs]
    assert memory == sorted(memory, reverse=True)


def test_our_own_process_is_listed():
    pids = [p.pid for p in list_processes(limit=None)]
    assert os.getpid() in pids      # the test itself is a running process