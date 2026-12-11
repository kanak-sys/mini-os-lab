from monitor import get_snapshot, list_processes

GB = 1024 ** 3


def show_snapshot(s):
    print(f"CPU:    {s.cpu_percent:5.1f}%")
    print(f"Memory: {s.memory_used / GB:5.1f} GB / {s.memory_total / GB:.1f} GB  ({s.memory_percent}%)")
    print(f"Disk:   {s.disk_used / GB:5.1f} GB / {s.disk_total / GB:.1f} GB  ({s.disk_percent}%)")


def show_processes(procs):
    print(f"\n{'PID':<8}{'Name':<30}{'Status':<12}{'Memory (MB)'}")
    for p in procs:
        print(f"{p.pid:<8}{p.name[:28]:<30}{p.status:<12}{p.memory_mb:.1f}")


def main():
    print("Live monitor: 5 updates. Press Ctrl + C to stop early.")
    try:
        for i in range(1, 6):
            print(f"\n===== Update {i} of 5 =====")
            show_snapshot(get_snapshot(interval=1))
            show_processes(list_processes(limit=5))
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()