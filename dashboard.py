import matplotlib.pyplot as plt
import streamlit as st

from banker import compute_need, is_safe, request_resources
from concurrency import count_with_threads, demo_deadlock
from dashboard_helpers import (
    cumulative_faults,
    gantt_figure,
    memory_rows,
    paging_rows,
    parse_numbers,
    results_to_rows,
)
from memory import best_fit, first_fit, worst_fit
from models import Process
from monitor import get_snapshot, list_processes
from paging import fifo, lru, optimal
from scheduling import build_results, fcfs, priority, round_robin, sjf

GB = 1024 ** 3

BANKER_AVAILABLE = [3, 3, 2]
BANKER_MAX = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]]
BANKER_ALLOC = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]]

st.set_page_config(page_title="Mini OS Lab", layout="wide")
st.title("Mini OS Lab")
st.caption("Operating system algorithms you built, plus a read-only monitor of your real computer.")

tab_sched, tab_mem, tab_page, tab_mon, tab_bank, tab_conc = st.tabs([
    "CPU Scheduling", "Memory", "Page Replacement",
    "System Monitor", "Banker's Algorithm", "Concurrency",
])


# ---------------- CPU scheduling ----------------
with tab_sched:
    st.subheader("CPU scheduling")
    c1, c2, c3 = st.columns(3)
    arrivals_text = c1.text_input("Arrival times", "0 1 2")
    bursts_text = c2.text_input("Burst times", "5 3 1")
    priorities_text = c3.text_input("Priorities (lower = more important)", "2 1 3")
    algo = st.selectbox("Algorithm", ["FCFS", "SJF", "Priority", "Round Robin"])
    quantum = 2
    if algo == "Round Robin":
        quantum = int(st.number_input("Time quantum", min_value=1, value=2, step=1))

    try:
        arrivals = parse_numbers(arrivals_text, 0, "Arrival times")
        bursts = parse_numbers(bursts_text, 1, "Burst times")
        priorities = parse_numbers(priorities_text, 0, "Priorities")
        if not (len(arrivals) == len(bursts) == len(priorities)):
            raise ValueError("The three lists must have the same number of values")
    except ValueError as error:
        st.error(str(error))
    else:
        processes = [Process(f"P{i + 1}", a, b, p)
                     for i, (a, b, p) in enumerate(zip(arrivals, bursts, priorities))]
        if algo == "FCFS":
            timeline = fcfs(processes)
        elif algo == "SJF":
            timeline = sjf(processes)
        elif algo == "Priority":
            timeline = priority(processes)
        else:
            timeline = round_robin(processes, quantum)

        results = build_results(processes, timeline)
        m1, m2, m3 = st.columns(3)
        m1.metric("Average waiting time", f"{sum(r.waiting for r in results) / len(results):.2f}")
        m2.metric("Average turnaround time", f"{sum(r.turnaround for r in results) / len(results):.2f}")
        m3.metric("Average response time", f"{sum(r.response for r in results) / len(results):.2f}")

        st.markdown("**Gantt chart**")
        fig = gantt_figure(timeline)
        st.pyplot(fig)
        plt.close(fig)
        st.dataframe(results_to_rows(results))


# ---------------- Memory ----------------
with tab_mem:
    st.subheader("Memory allocation (fixed partitions)")
    m1, m2 = st.columns(2)
    blocks_text = m1.text_input("Memory block sizes", "100 500 200 300 600")
    sizes_text = m2.text_input("Process sizes", "212 417 112 426")
    try:
        blocks = parse_numbers(blocks_text, 1, "Block sizes")
        sizes = parse_numbers(sizes_text, 1, "Process sizes")
    except ValueError as error:
        st.error(str(error))
    else:
        columns = st.columns(3)
        for column, name, algorithm in zip(
            columns, ["First Fit", "Best Fit", "Worst Fit"], [first_fit, best_fit, worst_fit]
        ):
            allocations = algorithm(blocks, sizes)
            with column:
                st.markdown(f"**{name}**")
                st.metric("Wasted (internal fragmentation)", sum(a.wasted for a in allocations))
                st.metric("Processes not allocated",
                          sum(1 for a in allocations if a.block_index is None))
                st.dataframe(memory_rows(allocations))


# ---------------- Page replacement ----------------
with tab_page:
    st.subheader("Page replacement")
    p1, p2 = st.columns([3, 1])
    pages_text = p1.text_input("Page reference string", "7 0 1 2 0 3 0 4 2 3 0 3 2")
    frame_count = int(p2.number_input("Frames", min_value=1, value=3, step=1))
    try:
        pages = parse_numbers(pages_text, 0, "Reference string")
    except ValueError as error:
        st.error(str(error))
    else:
        outcomes = {"FIFO": fifo(pages, frame_count),
                    "LRU": lru(pages, frame_count),
                    "Optimal": optimal(pages, frame_count)}
        columns = st.columns(3)
        for column, (name, result) in zip(columns, outcomes.items()):
            with column:
                st.markdown(f"**{name}**")
                st.metric("Page faults", result.faults)
                st.metric("Hit ratio", f"{result.hits / len(pages):.2f}")
                st.dataframe(paging_rows(result))

        st.markdown("**Cumulative page faults**")
        st.line_chart({name: cumulative_faults(result) for name, result in outcomes.items()})


# ---------------- System monitor ----------------
def draw_monitor(snap, procs, history=None):
    a, b, c = st.columns(3)
    a.metric("CPU", f"{snap.cpu_percent:.1f}%")
    b.metric("Memory", f"{snap.memory_used / GB:.1f} / {snap.memory_total / GB:.1f} GB")
    c.metric("Disk", f"{snap.disk_used / GB:.0f} / {snap.disk_total / GB:.0f} GB")
    if history is not None:
        st.line_chart(history)
    st.dataframe([{"PID": p.pid, "Name": p.name, "Status": p.status,
                   "Memory (MB)": round(p.memory_mb, 1)} for p in procs])


with tab_mon:
    st.subheader("System monitor (read-only)")
    updates = st.slider("Number of live updates (about 1 second each)", 5, 60, 20)
    if st.button("Start live monitor"):
        history = {"CPU %": [], "Memory %": []}
        area = st.empty()
        for _ in range(updates):
            snap = get_snapshot(interval=1)
            history["CPU %"].append(snap.cpu_percent)
            history["Memory %"].append(snap.memory_percent)
            with area.container():
                draw_monitor(snap, list_processes(limit=10), history)
        st.success("Live monitor finished. Clicking anything in the page also stops it.")
    else:
        draw_monitor(get_snapshot(interval=0.3), list_processes(limit=10))


# ---------------- Banker's algorithm ----------------
with tab_bank:
    st.subheader("Banker's algorithm (resources A, B, C)")

    def fmt(row):
        return " ".join(str(x) for x in row)

    need = compute_need(BANKER_MAX, BANKER_ALLOC)
    st.dataframe([{"Process": f"P{i}",
                   "Allocation": fmt(BANKER_ALLOC[i]),
                   "Max": fmt(BANKER_MAX[i]),
                   "Need": fmt(need[i])} for i in range(len(BANKER_MAX))])
    st.write("Available (A B C):", fmt(BANKER_AVAILABLE))

    safety = is_safe(BANKER_AVAILABLE, BANKER_MAX, BANKER_ALLOC)
    st.info("Current state is " + ("SAFE. Safe sequence: " + " → ".join(f"P{i}" for i in safety.sequence)
                                   if safety.safe else "UNSAFE"))

    b1, b2 = st.columns(2)
    pid = b1.selectbox("Process making a request", range(len(BANKER_MAX)),
                       format_func=lambda i: f"P{i}", index=1)
    request_text = b2.text_input("Request (A B C)", "1 0 2")
    try:
        request = parse_numbers(request_text, 0, "Request")
        if len(request) != 3:
            raise ValueError("Request: please enter exactly 3 numbers")
        outcome = request_resources(pid, request, BANKER_AVAILABLE, BANKER_MAX, BANKER_ALLOC)
    except ValueError as error:
        st.error(str(error))
    else:
        if outcome.granted:
            st.success(outcome.reason + ". Safe sequence: "
                       + " → ".join(f"P{i}" for i in outcome.sequence))
        elif outcome.reason.startswith("must wait"):
            st.warning(outcome.reason)
        else:
            st.error(outcome.reason)


# ---------------- Concurrency ----------------
with tab_conc:
    st.subheader("Concurrency demos")
    left, right = st.columns(2)
    with left:
        st.markdown("**Race condition** (4 threads, 200 increments each)")
        if st.button("Run race condition demo"):
            with st.spinner("Running threads..."):
                without = count_with_threads(use_lock=False, thread_count=4, increments=200)
                with_lock = count_with_threads(use_lock=True, thread_count=4, increments=200)
            st.metric("Expected", 800)
            st.metric("Without lock", without)
            st.metric("With lock", with_lock)
    with right:
        st.markdown("**Deadlock** (two threads, two locks)")
        if st.button("Run deadlock demo"):
            st.write("Opposite lock order, stuck threads:", demo_deadlock(ordered=False))
            st.write("Same lock order, stuck threads:", demo_deadlock(ordered=True))