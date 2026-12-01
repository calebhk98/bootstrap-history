"""Whether the hours of a household's own-plot plan are kept back from hired work whatever the wage, as a rule set's choice.

The plan is the need units a household means to grow (`households_own.next_own_plan`), and `labour_supply.hours_kept_at_home`
keeps the greater of the plan's hours and the hours the wage leaves the plot (`households_hours_offered.plot_hours_kept`).
Kept whatever the wage, a plot that has lost its team or tools asks several times the hours for the same crop and takes
them all from the hours on offer, however high the wage: the labour market of its tile empties, its employers stop, and
the households lose the income that would have bought the means back. Left to the wage, only the schedule keeps hours:
a household digs while the next hour's crop is worth the wage and hires out the rest, and a food it cannot buy keeps
hours home through its price."""


def kept_whatever_the_wage(plan_hours: float) -> float:
    """The search rule set: the plan's hours are a floor under the hours kept for the plot."""
    return plan_hours


def left_to_the_wage(_plan_hours: float) -> float:
    """The clearing rule set: the plan keeps no hours of its own."""
    return 0.0
