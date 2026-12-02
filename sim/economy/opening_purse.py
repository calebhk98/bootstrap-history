"""What a household's opening purse holds for the floors its own plot grows (the spending beyond income the opening's
orders were made with, by cohort)."""
from typing import Dict, Mapping


def held_for_grown_floors(extra_spending: Mapping[str, float]) -> Mapping[str, float]:
    """The purse is larger by what makes the spending rule's budget cover the floors the plot grows."""
    return extra_spending


def none_for_grown_floors(_extra_spending: Mapping[str, float]) -> Dict[str, float]:
    """The year's orders do not charge a grown floor to the spending (`households_orders.goods_orders`), so a
    household holding its income spends it on the market: the purse holds nothing more for those floors."""
    return {}
