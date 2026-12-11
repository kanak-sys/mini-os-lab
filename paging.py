from dataclasses import dataclass


@dataclass
class Step:
    page: int       # page requested at this step
    frames: list    # what is in memory after this step
    fault: bool     # True = page fault, False = hit


@dataclass
class PagingResult:
    steps: list
    faults: int
    hits: int


def _check(frame_count):
    if frame_count < 1:
        raise ValueError("frame_count must be at least 1")


def _summarize(steps):
    faults = sum(1 for s in steps if s.fault)
    return PagingResult(steps, faults, len(steps) - faults)


def fifo(pages, frame_count):
    """Replace the page that has been in memory the longest."""
    _check(frame_count)
    frames = []                      # oldest page is at the front
    steps = []
    for page in pages:
        fault = page not in frames
        if fault:
            if len(frames) == frame_count:
                frames.pop(0)        # remove the oldest
            frames.append(page)
        steps.append(Step(page, list(frames), fault))
    return _summarize(steps)


def lru(pages, frame_count):
    """Replace the page that was used least recently."""
    _check(frame_count)
    frames = []                      # least recently used is at the front
    steps = []
    for page in pages:
        fault = page not in frames
        if fault:
            if len(frames) == frame_count:
                frames.pop(0)        # remove the least recently used
            frames.append(page)
        else:
            frames.remove(page)      # a hit makes it "most recent"
            frames.append(page)
        steps.append(Step(page, list(frames), fault))
    return _summarize(steps)


def optimal(pages, frame_count):
    """Replace the page whose next use is farthest away (needs to see the future)."""
    _check(frame_count)
    frames = []
    steps = []
    for i, page in enumerate(pages):
        fault = page not in frames
        if fault:
            if len(frames) < frame_count:
                frames.append(page)
            else:
                future = pages[i + 1:]

                def next_use(p):
                    # position of next use; pages never used again count as "very far"
                    return future.index(p) if p in future else len(future) + 1

                victim = max(frames, key=next_use)
                frames[frames.index(victim)] = page
        steps.append(Step(page, list(frames), fault))
    return _summarize(steps)