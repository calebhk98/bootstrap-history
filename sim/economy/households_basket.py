"""What households need, as data: the needs, their floors and weights, and the goods that serve them.

The pure part lives in sim/world/need_basket.py (import its names from there); this
module adds pricing a basket at a tile from the economy's market view. Build one priced list per tile
and share it across the classes of one basket.
"""
from typing import List

from sim.world.need_basket import Basket

from . import need_mix_prices
from .priced_need_list import PricedNeeds
from .priced_need_prime import TILE_BASKET_KEY
from .priced_needs import priced_needs_at
from .priced_reads import kept_need_prices, kept_need_prices_many, offered_prices_for
from .protocols import MarketView
from .types import TileId



def need_prices(basket: Basket, view: MarketView, tile: TileId) -> PricedNeeds:
    """Each need that has a priced good on this tile (the kernel's `need_basket.need_prices` at the
    tile's market prices, the mix chosen on the prices the view's rule set names: need_mix_prices.py).
    A pass that prices many cohorts shares the result by basket (`BidMemory.priced`)."""
    goods = sorted({good for spec in basket.needs for good, _effect in spec.goods})
    prices = offered_prices_for(view, tile, goods)
    return priced_needs_at(basket, prices, mix_prices=need_mix_prices.prices_for(view, tile, goods))


def tile_need_prices(setup, view: MarketView, tile: TileId) -> PricedNeeds:
    """`need_prices` of the tile's own basket, kept with the view's reads until the memory is next written to
    (the list is shared, never changed)."""
    return kept_need_prices(view, lambda: setup.basket_for(tile), tile, TILE_BASKET_KEY)


def cohort_need_prices(basket: Basket, view: MarketView, tile: TileId, signature) -> PricedNeeds:
    """`need_prices` of a cohort's basket (`household_work_year.cohort_basket`), kept by the basket's `basket_signature`: the
    cohorts that bid and the cohorts that count what they ate share one pricing wherever they share a basket
    (the list is shared, never changed)."""
    return kept_need_prices(view, lambda: basket, tile, ("cohort_basket", signature))


def tiles_need_prices(setup, view, tiles) -> List[PricedNeeds]:
    """`tile_need_prices` for each of `tiles` (a list in their order), the ones not yet kept priced together in one kernel call."""
    return kept_need_prices_many(view, [(tile, TILE_BASKET_KEY, lambda tile=tile: setup.basket_for(tile)) for tile in tiles])
