"""An owner puts cash back into a producer only when a run pays after the plant's wear, the test a newcomer and an expansion
face (`unit_cost.return_after_recovery`), not on the gross return that ignores the wear. `restake_owners` is called on a
record written out here."""
QUICK_TOPIC = True

import types
import unittest

from sim.economy.entry_year import restake_owners
from sim.tests.test_economy_producers import View, farmer
from sim.tests.test_economy_unit_cost import PRICES, SMELT, WAGES


class Book:
    def __init__(self, balances):
        self.balances, self.transfers = balances, []

    def balance(self, agent, currency):
        return self.balances.get(agent, 0.0)

    def transfer(self, transfer):
        self.transfers.append(transfer)


def restaked(metal_price, gated=True):
    """The transfers the owner makes to a smelter short of 100 in cash when a rate of five in a hundred is asked."""
    producer = farmer(recipe_id="smelt", owner="lord", cash_target=100.0)
    record = types.SimpleNamespace(producers={"f1": producer}, book=Book({"lord": 1000.0}))
    setup = types.SimpleNamespace(currency_id="coin", recipes={"smelt": SMELT})
    view = View({**PRICES, "metal": metal_price}, WAGES, rate=0.05)
    restake_owners(setup, record, view, gated=gated)
    return record.book.transfers


class RestakeOwners(unittest.TestCase):
    def test_a_run_that_pays_after_the_plants_wear_is_restaked(self):
        self.assertEqual([each.payee for each in restaked(8.0)], ["f1"])

    def test_a_run_that_pays_only_before_the_plants_wear_is_not(self):
        self.assertEqual(restaked(5.0), [])      # return on capital 0.054 beats 0.05, after recovery 0.028 does not

    def test_by_share_a_run_far_above_its_full_cost_is_restaked_nearly_whole_and_one_far_under_it_hardly_at_all(self):
        from sim.economy import entry
        well_paid = restaked(80.0, gated=entry.RESTAKE_BY_SHARE)[0].amount
        self.assertGreater(well_paid, 99.0)
        poorly = restaked(1.0, gated=entry.RESTAKE_BY_SHARE)
        self.assertLess(sum(each.amount for each in poorly), 1.0)

    def test_by_share_the_stake_moves_a_little_when_the_price_moves_a_little(self):
        from sim.economy import entry
        below = sum(each.amount for each in restaked(6.0, gated=entry.RESTAKE_BY_SHARE))
        above = sum(each.amount for each in restaked(6.0 * (1.0 + 1e-9), gated=entry.RESTAKE_BY_SHARE))
        self.assertAlmostEqual(below, above, places=4)
        self.assertGreater(below, 0.0)
        self.assertLess(below, 100.0)

    def test_without_the_gate_the_working_coin_short_is_restaked_whatever_the_plant_earns(self):
        self.assertEqual([(each.payee, each.amount) for each in restaked(5.0, gated=False)], [("f1", 100.0)])


class TheGateByRuleSet(unittest.TestCase):
    def test_the_search_set_stakes_whole_or_not_and_the_clearing_set_by_share(self):
        from sim.economy import entry, rule_sets
        self.assertEqual(rule_sets.RULE_SETS[rule_sets.SEARCH].owners_restake_gated(), entry.RESTAKE_WHOLE_OR_NOT)
        self.assertEqual(rule_sets.RULE_SETS[rule_sets.CLEARING].owners_restake_gated(), entry.RESTAKE_BY_SHARE)
        self.assertEqual(entry.restake_the_working_coin_short(), entry.RESTAKE_UNTESTED)


if __name__ == "__main__":
    unittest.main()
