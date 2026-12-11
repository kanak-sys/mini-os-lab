from dataclasses import dataclass


@dataclass
class Process:
    pid: str          # name, like "P1"
    arrival: int      # time when it arrives
    burst: int        # CPU time it needs
    priority: int = 0 # lower number = higher priority


@dataclass
class Slice:
    pid: str    # which process ran
    start: int  # when it started
    end: int    # when it stopped


@dataclass
class Result:
    pid: str
    arrival: int
    burst: int
    completion: int
    turnaround: int
    waiting: int
    response: int