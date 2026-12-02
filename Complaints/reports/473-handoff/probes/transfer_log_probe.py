"""every posted money transfer above a size to or from one agent in one year. usage: <tree> <civ> <rules> <year> <agent id> <least amount>  (MEMBER env for a twin)"""
import os, random, sys
tree, civ, rules_name, year_asked, shown, least = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5], float(sys.argv[6])
sys.path.insert(0, tree)
from sim.economy import api as economy_api
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
economy = economy_api.blank_economy(setup)
economy_api.begin_spin_up(economy)
if os.environ.get("MEMBER"):
    from sim.markets.spin_up_ensemble import perturb_household_cash, cash_factor
    perturb_household_cash(economy, cash_factor(int(os.environ["MEMBER"])))
book = economy.record.book
state = {"year": -1}
cls = type(book)
real = cls.apply_postings
def logged(self, transfers, moves, batch_count, *rest, **more):
    if state["year"] == year_asked:
        rows = int(transfers.row_count[0])
        if rows:
            number = self._agent_numbers([shown])[0]
            for row in range(rows):
                if (transfers.payer[row] == number or transfers.payee[row] == number) and transfers.amount[row] >= least:
                    payer, payee = int(transfers.payer[row]), int(transfers.payee[row])
                    def name(n):
                        return self.agent_ids.name_list[n]
                    print("   %s -> %s %.6f %s" % (name(payer), name(payee), transfers.amount[row],
                                                   self.purposes.decode(int(transfers.purpose_code[row]), int(transfers.purpose_reference[row]))), flush=True)
    return real(self, transfers, moves, batch_count, *rest, **more)
cls.apply_postings = logged
real_transfer_many = cls.transfer_many
def logged_many(self, transfers):
    transfers = list(transfers)
    if state["year"] == year_asked:
        for t in transfers:
            if shown in (t.payer, t.payee) and t.amount >= least:
                print("   many:", t, flush=True)
    return real_transfer_many(self, transfers)
cls.transfer_many = logged_many
for year in range(year_asked + 1):
    state["year"] = year
    economy.step(stages.year_inputs(economy))
print("done")
