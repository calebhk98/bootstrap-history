"""The lowest rate a lender takes: the best return among what else its money earns, plus the loss it expects.

What else the money earns: the lender's own time preference on top of the inflation it expects, the yield of a title to land
(rent over the price titles change hands at) and the yield of the state's bonds where the society has a bond market. The
expected loss is the lender's remembered yearly loss rate on what it has put out (loss_memory), read from its own record.
Nothing here is typed per civilisation: every input is a lender's own state or a market figure.
"""
import dataclasses
import math
from typing import Optional


def loss_rate(remembered_rate: float) -> float:
    """The loss the lender expects per year of exposure: its remembered rate (loss_memory), which ages."""
    return min(1.0, max(0.0, remembered_rate))


def land_yield(rent_per_hectare: float, price_per_hectare: Optional[float]) -> Optional[float]:
    """What a title earns its holder a year: the rent over the price a hectare changed hands at; None where none did.
    The rent is never read over a price built from the rate (that is the rate itself, a circle)."""
    if price_per_hectare is None or price_per_hectare <= 0.0:
        return None
    return max(0.0, rent_per_hectare) / price_per_hectare


def reachable_public_premium(state_premium: Optional[float], bond_market_held: bool) -> Optional[float]:
    """The premium a household can earn on the state's bonds over the going rate: the state's, where the society holds a bond
    market; None otherwise (a state with no bonds on offer has none either)."""
    return state_premium if bond_market_held else None


def lowest_ask(time_preference: float, expected_inflation: float, expected_loss_rate: float = 0.0,
               land_yield: Optional[float] = None, public_premium: Optional[float] = None) -> float:
    """The nominal return the lender's best alternative earns, plus its expected loss rate. The alternatives are its time
    preference plus expected inflation, with the state's bond premium on top where bonds are in reach, and the land yield.
    The premium is what the state pays over the going rate, never the bond's whole yield, which tracks the cleared rate."""
    own = time_preference + expected_inflation
    alternatives = [own + max(0.0, public_premium) if public_premium is not None else own]
    if land_yield is not None:
        alternatives.append(land_yield)
    return max(0.0, *alternatives) + max(0.0, expected_loss_rate)


ASK_RESOLUTION = 1e-9      # a numerical bound: lenders' asks closer than this (in the rate's own unit) are one ask


def asks_as_made(offers):
    """The search rule set's offers ask what they were made with."""
    return offers


def asks_a_hair_apart_made_level(offers):
    """The offers with each ask set on a grid `ASK_RESOLUTION` wide. The credit market lends cheapest ask first and
    shares pro rata only among asks that are equal, so lenders whose asks were worked out alike and differ in the last
    digit would lend, and bear a default, by that digit; on the grid they are one group."""
    return [dataclasses.replace(offer, minimum_rate=round(offer.minimum_rate / ASK_RESOLUTION) * ASK_RESOLUTION)
            if math.isfinite(offer.minimum_rate) else offer for offer in offers]
