"""The convergence tables of `spin-up-trace --convergence` as text: whether each settle quantity's yearly change
shrinks from one stretch of years to the next, the series that are still moving, and how far a twin replay stands."""

FLIPS_FROM = 0.75        # a share of reversals at or above this reads as a flip between two states
DRIFTS_UNDER = 0.35      # one at or under this reads as a drift


def _name(name):
    """A series' name as words: ("bought", good, kind) -> "bought <good> by <kind>"."""
    if len(name) == 3:
        return "%s %s by %s" % name
    return "%s %s" % name


def _motion(reversals):
    if reversals is None:
        return "-"
    return "flips" if reversals >= FLIPS_FROM else "drifts" if reversals <= DRIFTS_UNDER else "mixed"


def _ratio(decay):
    last = decay["ratios"][-1] if decay["ratios"] else None
    return "     -" if last is None else "%6.2f" % last


def format_settle(convergence, stretch_years):
    """The settle quantities: the largest yearly change in each stretch, the last stretch over the one before, and how
    the quantity moves in its last two stretches."""
    lines = ["the largest yearly change of each settle quantity in each stretch of %d years (the last column of figures is what is "
             "left; a ratio under one is still shrinking):" % stretch_years]
    for name, decay in convergence["settle"].items():
        lines.append("  %-16s %s   last over the one before %s   %s" % (
            name, " ".join("%7.4f" % value for value in decay["largest"]), _ratio(decay), _motion(convergence["flips"].get(name))))
    return "\n".join(lines)


def format_series(convergence, stretch_years):
    """The series still moving, most left first: what is left in the last stretch, the stretch before, their ratio, the
    share of reversals and what kind of motion that is."""
    lines = ["the series still moving, by the largest yearly move left in the last %d years (a move is a share of the whole the "
             "series belongs to: all goods traded, all hours hired, all output, the money stock):" % stretch_years,
             "  %-52s %9s %9s %7s %7s  %s" % ("series", "left", "before", "ratio", "reverses", "motion")]
    for name, decay, reversals in convergence["series"]:
        before = decay["largest"][-2] if len(decay["largest"]) > 1 else 0.0
        lines.append("  %-52s %9.5f %9.5f %7s %7s  %s" % (_name(name)[:52], decay["plateau"], before, _ratio(decay).strip(),
                                                         "-" if reversals is None else "%.2f" % reversals, _motion(reversals)))
    return "\n".join(lines)


def format_twin(label, twin, stretch_years):
    """One twin replay: each quantity's largest relative difference from the first replay in each stretch."""
    lines = ["a twin whose households open with %s: each quantity's largest difference from the first replay in each stretch of %d years "
             "(two replays that rest in the same place close on each other):" % (label, stretch_years)]
    for name, decay in twin.items():
        lines.append("  %-16s %s" % (name, " ".join("%8.1e" % value for value in decay["largest"])))
    return "\n".join(lines)
