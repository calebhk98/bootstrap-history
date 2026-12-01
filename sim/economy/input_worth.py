"""The most a producer bids for one input of a run, as a rule set's choice (the plan kernel's `plan_bids.place_bids`).

`room` is what a run brings in over its rent and its inputs at the prices seen now, the wages already committed counted in
(`producers.input_ceiling`). Rising with the others, every input may rise by the same share of its own price and together
they take the room, so an input priced at next to nothing has next to no room. Alone, each input has the whole room over
the units of it a run uses: what the run would pay for that one input with the others at their prices, whatever it cost
last year."""
from sim.jit import njit

from .year_arrays_costs import KERNEL


@njit(**KERNEL)
def rising_with_the_others(price, room, input_cost, _units_per_run):
    """The input's price raised by the share the room is of the run's input cost; the price where the inputs cost nothing."""
    return price * (1.0 + max(0.0, room) / input_cost) if input_cost > 0.0 else price


@njit(**KERNEL)
def alone(price, room, input_cost, units_per_run):
    """The input's price and the whole room over the units of it a run uses; as `rising_with_the_others` for a good the
    run lists no units of (a tool drawn only when another is short)."""
    if not units_per_run > 0.0:
        return rising_with_the_others(price, room, input_cost, units_per_run)
    return price + max(0.0, room) / units_per_run


def reckoned_with_the_others() -> bool:
    """The search rule set: an input's ceiling rises with the others' (`rising_with_the_others`)."""
    return False


def reckoned_alone() -> bool:
    """The clearing rule set: an input's ceiling is what the run would pay for it alone (`alone`)."""
    return True
