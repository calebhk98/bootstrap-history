"""year_flows: the year's goods bought and sold and hours hired, summed by kind of agent. Written-out ledger figures. No game."""

QUICK_TOPIC = True

import unittest

from sim.economy.year_flows import by_kind, kind_of_agent


class KindOfAgent(unittest.TestCase):
    def test_the_text_before_the_colon_and_an_edge_account_whole(self):
        self.assertEqual(kind_of_agent("producer:steel@north"), "producer")
        self.assertEqual(kind_of_agent("household:north:smith:3"), "household")
        self.assertEqual(kind_of_agent("merchant:0"), "merchant")
        self.assertEqual(kind_of_agent("edge:mint"), "edge:mint")

    def test_an_agent_with_no_kind_named_is_other(self):
        self.assertEqual(kind_of_agent("founder"), "other")


class ByKind(unittest.TestCase):
    SOLD = [(("producer:steel@north", "steel"), 40.0), (("producer:steel@south", "steel"), 10.0), (("merchant:0", "steel"), 5.0),
            (("producer:grain@north", "grain"), 300.0), (("producer:idle@north", "grain"), 0.0)]
    RECEIVED = {"household:north:1": {"steel": 30.0, "grain": 200.0}, "household:south:2": {"steel": 15.0, "grain": 100.0},
                "merchant:0": {"steel": 10.0}, "state:realm": {"steel": 0.0}}
    HIRED = [(("producer:steel@north", "smith", "north"), (900.0, 450.0)), (("producer:steel@south", "smith", "south"), (100.0, 60.0)),
             (("merchant:0", "carter", "north"), (50.0, 20.0)), (("producer:grain@north", "labourer", "north"), (0.0, 0.0))]

    def setUp(self):
        self.flows = by_kind(self.SOLD, self.RECEIVED, self.HIRED)

    def test_units_sold_by_good_and_kind_of_seller(self):
        self.assertEqual(self.flows["sold"], {"grain": {"producer": 300.0}, "steel": {"merchant": 5.0, "producer": 50.0}})

    def test_units_bought_by_good_and_kind_of_buyer(self):
        self.assertEqual(self.flows["bought"], {"grain": {"household": 300.0}, "steel": {"household": 45.0, "merchant": 10.0}})

    def test_hours_hired_by_trade_and_kind_of_employer(self):
        self.assertEqual(self.flows["hired"], {"carter": {"merchant": 50.0}, "smith": {"producer": 1000.0}})

    def test_nothing_traded_gives_empty_tables(self):
        self.assertEqual(by_kind([], {}, []), {"sold": {}, "bought": {}, "hired": {}})


if __name__ == "__main__":
    unittest.main()
