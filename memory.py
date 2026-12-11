from dataclasses import dataclass
from typing import Optional


@dataclass
class Allocation:
    number: int                   # process number: 1, 2, 3...
    size: int                     # memory the process needs
    block_index: Optional[int]    # which block it got (None = not allocated)
    block_size: Optional[int]     # size of that block
    wasted: int                   # unused space inside the block


def _allocate(blocks, sizes, choose):
    """Shared logic: for each process, find blocks that fit, then let `choose` pick one."""
    used = [False] * len(blocks)      # has this block been taken?
    results = []

    for number, size in enumerate(sizes, start=1):
        # candidates = blocks that are free AND big enough
        candidates = [i for i in range(len(blocks))
                      if not used[i] and blocks[i] >= size]

        if not candidates:            # nothing fits
            results.append(Allocation(number, size, None, None, 0))
            continue

        index = choose(candidates, blocks)
        used[index] = True
        results.append(Allocation(number, size, index,
                                  blocks[index], blocks[index] - size))
    return results


def first_fit(blocks, sizes):
    """Pick the first block that fits."""
    return _allocate(blocks, sizes, lambda candidates, blocks: candidates[0])


def best_fit(blocks, sizes):
    """Pick the smallest block that fits (least wasted space)."""
    return _allocate(blocks, sizes,
                     lambda candidates, blocks: min(candidates, key=lambda i: blocks[i]))


def worst_fit(blocks, sizes):
    """Pick the largest block."""
    return _allocate(blocks, sizes,
                     lambda candidates, blocks: max(candidates, key=lambda i: blocks[i]))