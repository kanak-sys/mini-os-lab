import pytest
from paging import fifo, lru, optimal

PAGES = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2]


def test_fifo_faults():
    assert fifo(PAGES, 3).faults == 10


def test_lru_faults():
    assert lru(PAGES, 3).faults == 9


def test_optimal_faults():
    assert optimal(PAGES, 3).faults == 7


def test_optimal_is_never_worse():
    best = optimal(PAGES, 3).faults
    assert best <= fifo(PAGES, 3).faults
    assert best <= lru(PAGES, 3).faults


def test_hits_plus_faults_equals_requests():
    result = lru(PAGES, 3)
    assert result.hits + result.faults == len(PAGES)


def test_beladys_anomaly_with_fifo():
    # Famous example: FIFO gets WORSE when given MORE frames
    pages = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
    assert fifo(pages, 3).faults == 9
    assert fifo(pages, 4).faults == 10


def test_zero_frames_raises():
    with pytest.raises(ValueError):
        fifo(PAGES, 0)