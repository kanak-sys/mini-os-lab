from memory import first_fit, best_fit, worst_fit

BLOCKS = [100, 500, 200, 300, 600]
SIZES = [212, 417, 112, 426]


def chosen_blocks(allocations):
    return [a.block_index for a in allocations]


def total_wasted(allocations):
    return sum(a.wasted for a in allocations)


def test_first_fit():
    assert chosen_blocks(first_fit(BLOCKS, SIZES)) == [1, 4, 2, None]


def test_best_fit():
    assert chosen_blocks(best_fit(BLOCKS, SIZES)) == [3, 1, 2, 4]


def test_worst_fit():
    assert chosen_blocks(worst_fit(BLOCKS, SIZES)) == [4, 1, 3, None]


def test_best_fit_wastes_less_than_first_fit():
    assert total_wasted(best_fit(BLOCKS, SIZES)) < total_wasted(first_fit(BLOCKS, SIZES))


def test_process_too_big_is_not_allocated():
    result = first_fit([10], [50])
    assert result[0].block_index is None