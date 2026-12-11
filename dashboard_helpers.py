import matplotlib

matplotlib.use("Agg")                      # draw to memory, no pop-up window
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator


def parse_numbers(text, minimum=0, label="Values"):
    """Turn '5 3, 1' into [5, 3, 1]. Raises ValueError with a friendly message."""
    parts = text.replace(",", " ").split()
    if not parts:
        raise ValueError(f"{label}: please enter at least one number")
    try:
        values = [int(p) for p in parts]
    except ValueError:
        raise ValueError(f"{label}: use whole numbers separated by spaces") from None
    if any(v < minimum for v in values):
        raise ValueError(f"{label}: every number must be at least {minimum}")
    return values


def results_to_rows(results):
    """Scheduling results -> table rows for the browser."""
    return [
        {
            "Process": r.pid,
            "Arrival": r.arrival,
            "Burst": r.burst,
            "Completion": r.completion,
            "Turnaround": r.turnaround,
            "Waiting": r.waiting,
            "Response": r.response,
        }
        for r in results
    ]


def gantt_figure(timeline):
    """Draw one horizontal bar per time slice, one row per process."""
    pids = []
    for s in timeline:
        if s.pid not in pids:
            pids.append(s.pid)

    fig, ax = plt.subplots(figsize=(8, 1.2 + 0.6 * len(pids)))
    for s in timeline:
        ax.barh(pids.index(s.pid), s.end - s.start, left=s.start, edgecolor="black")

    if timeline:
        ax.set_xlim(0, max(s.end for s in timeline))
    ax.set_yticks(range(len(pids)))
    ax.set_yticklabels(pids)
    ax.invert_yaxis()                      # first process at the top
    ax.set_xlabel("Time")
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    return fig


def memory_rows(allocations):
    """Memory allocations -> table rows. Text only, so the table renders cleanly."""
    rows = []
    for a in allocations:
        if a.block_index is None:
            rows.append({"Process": f"P{a.number}", "Size": a.size,
                         "Block": "-", "Block size": "-", "Wasted": "not allocated"})
        else:
            rows.append({"Process": f"P{a.number}", "Size": a.size,
                         "Block": f"B{a.block_index + 1}",
                         "Block size": str(a.block_size),
                         "Wasted": str(a.wasted)})
    return rows


def paging_rows(result):
    """Page replacement steps -> table rows."""
    return [
        {"Page": s.page,
         "Frames": " ".join(str(f) for f in s.frames),
         "Result": "FAULT" if s.fault else "hit"}
        for s in result.steps
    ]


def cumulative_faults(result):
    """Running total of page faults after each request."""
    total = 0
    totals = []
    for s in result.steps:
        if s.fault:
            total += 1
        totals.append(total)
    return totals