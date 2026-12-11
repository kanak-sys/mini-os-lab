from paging import fifo, lru, optimal


def show(name, result):
    print(f"\n=== {name} ===")
    print(f"{'Page':<6}{'Frames':<14}{'Result'}")
    for s in result.steps:
        frames = " ".join(str(f) for f in s.frames)
        print(f"{s.page:<6}{frames:<14}{'FAULT' if s.fault else 'hit'}")

    total = len(result.steps)
    print(f"Page faults: {result.faults}")
    print(f"Page hits:   {result.hits}")
    print(f"Hit ratio:   {result.hits / total:.2f}")


def main():
    pages = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2]
    frame_count = 3

    print("Reference string:", pages)
    print("Frames:", frame_count)

    show("FIFO", fifo(pages, frame_count))
    show("LRU", lru(pages, frame_count))
    show("Optimal", optimal(pages, frame_count))


if __name__ == "__main__":
    main()
    