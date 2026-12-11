import pytest

from banker import compute_need, is_safe, request_resources


def state():
    """A fresh copy each time, so tests can't affect each other."""
    available = [3, 3, 2]
    maximum = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]]
    allocation = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]]
    return available, maximum, allocation


def test_need_is_max_minus_allocation():
    _, maximum, allocation = state()
    need = compute_need(maximum, allocation)
    assert need[1] == [1, 2, 2]
    assert need[4] == [4, 3, 1]


def test_safe_sequence():
    result = is_safe(*state())
    assert result.safe is True
    assert result.sequence == [1, 3, 4, 0, 2]


def test_unsafe_state_detected():
    _, maximum, allocation = state()
    result = is_safe([0, 0, 0], maximum, allocation)
    assert result.safe is False
    assert result.sequence == [] or len(result.sequence) < 5


def test_request_granted():
    available, maximum, allocation = state()
    result = request_resources(1, [1, 0, 2], available, maximum, allocation)
    assert result.granted is True
    assert result.available == [2, 3, 0]
    assert result.allocation[1] == [3, 0, 2]


def test_request_denied_because_unsafe():
    available, maximum, allocation = state()
    result = request_resources(4, [3, 3, 0], available, maximum, allocation)
    assert result.granted is False
    assert "unsafe" in result.reason


def test_request_must_wait():
    available, maximum, allocation = state()
    result = request_resources(0, [4, 0, 0], available, maximum, allocation)
    assert result.granted is False
    assert "wait" in result.reason


def test_request_above_maximum_denied():
    available, maximum, allocation = state()
    result = request_resources(1, [5, 0, 0], available, maximum, allocation)
    assert result.granted is False
    assert "maximum" in result.reason


def test_inputs_are_not_modified():
    available, maximum, allocation = state()
    request_resources(1, [1, 0, 2], available, maximum, allocation)
    assert available == [3, 3, 2]
    assert allocation[1] == [2, 0, 0]


def test_allocation_above_maximum_raises():
    with pytest.raises(ValueError):
        is_safe([1], [[1]], [[2]])


def test_unknown_process_raises():
    available, maximum, allocation = state()
    with pytest.raises(ValueError):
        request_resources(9, [0, 0, 0], available, maximum, allocation)