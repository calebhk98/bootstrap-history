"""credit_claims.remembered_with_none_due: what past defaults are remembered as after a year in which no loan fell due."""

QUICK_TOPIC = True

import unittest

from sim.economy import credit_claims, rule_sets

REMEMBERED = {"producer:mill": 100.0, "producer:forge": 40.0}


class RememberedWithNoneDue(unittest.TestCase):
    def test_where_they_fade_only_with_a_loan_due_they_stay_as_they_were(self):
        self.assertEqual(credit_claims.remembered_with_none_due(REMEMBERED, False), REMEMBERED)

    def test_where_they_fade_every_year_they_fade_as_in_a_year_with_a_loan_due_and_no_default(self):
        faded = credit_claims.remembered_with_none_due(REMEMBERED, True)
        self.assertEqual(faded, credit_claims.remember_defaults(REMEMBERED, ()))
        self.assertLess(faded["producer:mill"], 100.0)

    def test_the_search_set_keeps_the_old_rule_and_the_clearing_set_fades_every_year(self):
        self.assertFalse(rule_sets.RULE_SETS[rule_sets.SEARCH].default_memory_fades_with_none_due())
        self.assertTrue(rule_sets.RULE_SETS[rule_sets.CLEARING].default_memory_fades_with_none_due())


if __name__ == "__main__":
    unittest.main()
