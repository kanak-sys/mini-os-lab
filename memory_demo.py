from memory import first_fit, best_fit, worst_fit


def show(name, allocations):
    print(f"\n=== {name} ===")
    print(f"{'Process':<9}{'Size':<7}{'Block':<8}{'Block size':<12}{'Wasted'}")

    total_wasted = 0
    not_allocated = 0
    for a in allocations:
        if a.block_index is None:
            print(f"P{a.number:<8}{a.size:<7}{'-':<8}{'-':<12}NOT ALLOCATED")
            not_allocated += 1
        else:
            label = "B" + str(a.block_index + 1)
            print(f"P{a.number:<8}{a.size:<7}{label:<8}{a.block_size:<12}{a.wasted}")
            total_wasted += a.wasted

    print(f"Total wasted (internal fragmentation): {total_wasted}")
    print(f"Processes not allocated: {not_allocated}")


def main():
    blocks = [100, 500, 200, 300, 600]
    sizes = [212, 417, 112, 426]

    print("Blocks:   ", blocks)
    print("Processes:", sizes)

    show("First Fit", first_fit(blocks, sizes))
    show("Best Fit", best_fit(blocks, sizes))
    show("Worst Fit", worst_fit(blocks, sizes))


if __name__ == "__main__":
    main()