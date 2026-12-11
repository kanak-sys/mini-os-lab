import pytest

from concurrency import (
    count_with_threads,
    producer_consumer,
    run_until_stopped,
    demo_deadlock,
)


def test_lock_gives_correct_count():
    assert count_with_threads(use_lock=True, thread_count=4, increments=200) == 800


def test_unsafe_count_never_exceeds_expected():
    assert count_with_threads(use_lock=False, thread_count=4, increments=200) <= 800


def test_single_consumer_keeps_order():
    items = list(range(10))
    consumed, _ = producer_consumer(items, buffer_size=3, consumer_count=1)
    assert consumed == items


def test_multiple_consumers_get_every_item():
    items = list(range(20))
    consumed, _ = producer_consumer(items, buffer_size=2, consumer_count=3)
    assert sorted(consumed) == items


def test_buffer_of_size_one_works():
    items = list(range(5))
    consumed, _ = producer_consumer(items, buffer_size=1, consumer_count=1)
    assert consumed == items


def test_empty_input():
    consumed, _ = producer_consumer([], buffer_size=2, consumer_count=2)
    assert consumed == []


def test_invalid_buffer_size_raises():
    with pytest.raises(ValueError):
        producer_consumer([1, 2], buffer_size=0)


def test_event_stops_the_worker():
    ticks = run_until_stopped(duration=0.3, interval=0.05)
    assert 1 <= ticks <= 10


def test_opposite_lock_order_deadlocks():
    assert len(demo_deadlock(ordered=False)) >= 1


def test_same_lock_order_avoids_deadlock():
    assert demo_deadlock(ordered=True) == []