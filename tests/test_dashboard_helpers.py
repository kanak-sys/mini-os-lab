import matplotlib.pyplot as plt
import pytest

from dashboard_helpers import (
    cumulative_faults,
    gantt_figure,
    memory_rows,
    paging_rows,
    parse_numbers,
    results_to_rows,
)
from memory import first_fit
from models import Process, Slice
from paging import fifo
from scheduling import build_results, fcfs

PAGES = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2]


def test_parse_numbers_basic():
    assert parse_numbers("5 3 1") == [5, 3, 1]


def test_parse_numbers_accepts_commas():
    assert parse_numbers("5, 3,1") == [5, 3, 1]


def test_parse_numbers_rejects_text():
    with pytest.raises(ValueError):
        parse_numbers("5 x 1")


def test_parse_numbers_rejects_below_minimum():
    with pytest.raises(ValueError):
        parse_numbers("0 2", minimum=1)


def test_parse_numbers_rejects_empty():
    with pytest.raises(ValueError):
        parse_numbers("   ")


def test_results_to_rows():
    procs = [Process("P1", 0, 5, 2), Process("P2", 1, 3, 1), Process("P3", 2, 1, 3)]
    rows = results_to_rows(build_results(procs, fcfs(procs)))
    assert rows[1]["Process"] == "P2"
    assert rows[1]["Waiting"] == 4


def test_gantt_has_one_bar_per_slice():
    timeline = [Slice("P1", 0, 2), Slice("P2", 2, 4), Slice("P1", 4, 5)]
    fig = gantt_figure(timeline)
    assert len(fig.axes[0].patches) == 3
    plt.close(fig)


def test_gantt_handles_empty_timeline():
    fig = gantt_figure([])
    assert len(fig.axes[0].patches) == 0
    plt.close(fig)


def test_memory_rows_marks_unallocated():
    rows = memory_rows(first_fit([100, 500, 200, 300, 600], [212, 417, 112, 426]))
    assert rows[0]["Block"] == "B2"
    assert rows[0]["Wasted"] == "288"
    assert rows[3]["Block"] == "-"
    assert rows[3]["Wasted"] == "not allocated"


def test_paging_rows_first_row():
    rows = paging_rows(fifo(PAGES, 3))
    assert rows[0] == {"Page": 7, "Frames": "7", "Result": "FAULT"}


def test_cumulative_faults_matches_total():
    result = fifo(PAGES, 3)
    totals = cumulative_faults(result)
    assert len(totals) == len(PAGES)
    assert totals[-1] == result.faults