from models import Process
from scheduling import build_results, fcfs, sjf, priority, round_robin

def show(name, processes, timeline):
    print(f"\n=== {name} ===")
    print("Gantt:", " | ".join(f"{s.pid}({s.start}-{s.end})" for s in timeline))

    results = build_results(processes, timeline)
    print(f"{'PID':<6}{'Arrive':<8}{'Burst':<7}{'Done':<6}{'TAT':<6}{'Wait':<6}{'Resp':<6}")
    for r in results:
        print(f"{r.pid:<6}{r.arrival:<8}{r.burst:<7}{r.completion:<6}"
              f"{r.turnaround:<6}{r.waiting:<6}{r.response:<6}")

    avg_wait = sum(r.waiting for r in results) / len(results)
    print(f"Average waiting time: {avg_wait:.2f}")


def main():
    processes = [
        Process("P1", arrival=0, burst=5, priority=2),
        Process("P2", arrival=1, burst=3, priority=1),
        Process("P3", arrival=2, burst=1, priority=3),
    ]

    show("FCFS", processes, fcfs(processes))
    show("SJF", processes, sjf(processes))
    show("Priority", processes, priority(processes))
    show("Round Robin (quantum=2)", processes, round_robin(processes, 2))
    
if __name__ == "__main__":
    main()