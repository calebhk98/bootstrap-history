"""Whether a yearly series is still changing less each year: pure arithmetic over lists of yearly values.

A rule that moves part of the way to its target every year makes a series whose yearly change shrinks from one stretch
of years to the next. A change that stops shrinking (a plateau) is made by a rule that jumps or answers last year's
value in full; whether the moves reverse every year (a flip between two states) or keep their sign (a drift) says which
kind to look for."""
from .spin_up_gap import change_gap


def yearly_changes(series, floor=0.0):
    """Each year's change against the year before (`spin_up_gap.change_gap`): one fewer than the years."""
    return [change_gap(later, earlier, floor) for earlier, later in zip(series, series[1:])]


def changes_against(values, wholes):
    """Each year's move of `values` as a share of the whole it belongs to the year before (`wholes`, a year each); no
    change where that whole is nothing."""
    return [abs(later - earlier) / whole if whole > 0.0 else 0.0
            for earlier, later, whole in zip(values, values[1:], wholes)]


def largest_by_stretch(changes, stretch_years):
    """The largest yearly change in each successive stretch of `stretch_years` changes, the last stretch ending with the
    last change; the changes left over at the start make a shorter first stretch."""
    first = len(changes) % stretch_years
    stretches = ([changes[:first]] if first else []) + [changes[start:start + stretch_years]
                                                        for start in range(first, len(changes), stretch_years)]
    return [max(stretch) for stretch in stretches]


def shrink_ratios(largest):
    """Each stretch's largest change over that of the stretch before (under one: shrinking); None after a stretch with
    no change."""
    return [later / earlier if earlier > 0.0 else None for earlier, later in zip(largest, largest[1:])]


def reversal_share(series, last_years=None):
    """The share of yearly moves that reverse the move before, over the last `last_years` years (all of them when not
    given): one for a series flipping between two states every year, nothing for a steady drift. None with fewer than
    three years or where no two moves in a row are both real."""
    values = list(series if last_years is None else series[-last_years:])
    moves = [later - earlier for earlier, later in zip(values, values[1:])]
    pairs = [(earlier, later) for earlier, later in zip(moves, moves[1:]) if earlier != 0.0 and later != 0.0]
    if not pairs:
        return None
    return sum(1 for earlier, later in pairs if earlier * later < 0.0) / len(pairs)


def decay_of_changes(changes, stretch_years):
    """{"largest": the largest change of each stretch, "ratios": each stretch over the one before, "plateau": the last
    stretch's largest change, "shrinking": whether the last stretch's is under that of the stretch before (or there is no
    change left)} for a series of yearly changes."""
    largest = largest_by_stretch(changes, stretch_years)
    ratios = shrink_ratios(largest)
    plateau = largest[-1] if largest else 0.0
    last_ratio = ratios[-1] if ratios else None
    return {"largest": largest, "ratios": ratios, "plateau": plateau,
            "shrinking": plateau == 0.0 or (last_ratio is not None and last_ratio < 1.0)}
