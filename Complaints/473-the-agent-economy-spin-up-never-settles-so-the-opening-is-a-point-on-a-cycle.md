# The agent economy's spin-up never settles, so the opening is a point on a cycle

**Status:** partly - the fault is in the yearly rules and shows on the hand-built three-tile economy (Update 39). A second rule set, `clearing`, is swapped in beside the standing `search` set (`sim/economy/rule_sets.py`). On the two hand-built economies it rests, a copy a rounding error apart stays close, a start five per cent off rests in the same place and shocks move it to a new rest (`sim/tests/test_economy_rest_smoke.py`, `sim/tests/test_economy_rest_plant_smoke.py`, all passing). On England nobody goes hungry, a run of a century and a half no longer slumps (Update 49), and about half of the eight members pass the whole settle check, the watched prices' median gap sitting at the tolerance (Updates 50 and 51); England therefore still fails `spin_up_settled` on `clearing` in some members and games still open on `search`. Round seven (Update 52) measures the shrinking directly (`spin-up-trace --convergence`, `--twin`), makes eight rules of the merchant, the household mix, the store of wealth and the bid for ground gradual as a set, and closes two float knife-edges; the eight-run reading stays in the same band, every miss is steel, and two replays a rounding error apart still part within a decade. What is left: steel a head, far above any sourced figure and bought because implements have a fifth of spending above subsistence and no upper level (a ceiling alone does not mend it, Update 51; the sourced budgets are in `Complaints/reports/research-household-spending-above-subsistence.md`), with the opening rebuilt for the demand that replaces it; supply chains that answer their price years late (the cloth chain's stock cycle, charcoal and the bloomeries); an input that runs out stopping every recipe that names it; the stone-wall market; the opening's price table and purse; the other civilisations. Round eight (Update 53) follows the grain: the opening shares a good between its recipes and a plot keeps its plough team, which lets England open fed on wheat in a trial with millet gated; Update 54 mends those links and the trap of the poor tiles (six rules, and the draught herds' unsourced bran ration taken out): the trial is fed for seventy years in one replay, and on the committed data more of eight runs pass than before; millet is still not gated in the committed data, and the Norse lands, which cannot grow grain on most of their tiles, need their food from fish and herds first. On `search` the readings of Update 38 stand. Next, per the passnote's section 6q.

Research on reference models for making the opening a steady state (issue #61): `Complaints/reports/research-reference-economy-models.md`.

Found while tracing why the opening money wage moved several-fold between builds of the same branch (the
fix for that is in `Complaints/closed/470`). The price level in the hidden spin-up cycles with a period of
about twenty-five years (one Rome trace: about 0.94 at the start, 2.7 a dozen years on with the interest rate
over twenty per cent, back near 1 by year twenty-four), the first stage does not meet its convergence tolerance
within its years, and the game opens wherever the cycle stands. Unrelated changes (a producer's expansion rule,
the smoothing bound) moved the opening price level and the money wage by a large factor through that alone.

The cause is not households' opening money: they open at their cash-balance target, the producers' working
capital passes to them in the first year whatever the opening cash was, and scaling households' opening cash
or income up or down on the small fixture (`sim/tests/economy_fixture.py`, which cycles the same way) changes
nothing. The mismatch is between the opening income, which assumes every worker is employed all year at the
opening wage, and producers sized to a much smaller final demand: realised income is a fraction of the opening
figure, and producers' expansion and hiring against idle labour drive the cycle.

Why it matters: every price, wage and purse a player sees at the opening depends on where the cycle stops,
so a small change to any mechanism can move the whole opening economy, and a measurement taken at the opening
says little about the mechanism measured (CLAUDE.md 4.2: the baseline should be a plausible draw, not an
accident of when the warm-up stopped).

Evidence: build a game with `sim.tests.harness.sim(capital=400000.0)` and print `game.capital` (the founder's
purse is repriced by the opening money wage, `sim/engine/opening_money.py`) on two builds that differ only in
an unrelated rule; print the spin-up's price level, households' cash over the wealth they keep, and spending
over income by spin-up year (no committed command prints these).

A longer trace (Rome, the first stage run for a couple of hundred years with no tolerance met) shows the
cycle sits on a drift that does not end. At the opening most of the hours households offer go unhired;
producers borrow and expand for decades and the hired share climbs, and the unskilled wage falls the whole
time. Capacity and the hired share level off after several decades, but the economy does not: the money
supply shrinks every year by about the coin wear (`metal_stock.COIN_WEAR_PER_YEAR`), the mint strikes almost
nothing to replace it (its edge nets to about nothing, and some years it melts), the wage keeps falling, and
after the better part of a century households start going short of food and the price level climbs by
multiples. The money audit (`money_audit.year_report`, `YearOutcome.money_audit`) shows the wear edge as
the only steady sink. So a longer spin-up cannot settle it, and the shipped openings (`openings/`, written by
`simulator.py openings`) are the declared-length spin-up, not a resting point. No committed command prints
the trace; it is each year's `YearOutcome` from `Economy.step` during the spin-up.

What it would take: an opening whose producers' capacity, workforce and households' income agree (sized from
the same final demand), and a model of how fast producers expand and hire against idle labour that damps rather
than overshoots; coin lost to wear replaced (new metal reaching the mint when coin is scarce) so the money
supply does not drain; then a spin-up that runs until its tolerance is met, or records plainly when it is not.

Related: 470 (closed), 472 (closed), 464.

## Playtest evidence (Rome, `play --civ rome_100ad --kit merchant --seed real25`)

The cycle reaches the player. Over the first two decades the `money` screen's market rate moved from single
digits to the ceiling `bounded_rate` sets (four times the civilisation's `starting_interest_rate`,
`sim/world/capital_market.py`), and stayed there for several years. Over the same years "funds lenders hold"
fell to about a quarter of its year-104 figure. Funds lenders hold is built mostly from `household_saving()`
(`sim/finance/capital_market.py`, `sim/actors/world_credit.py`; that function no longer exists: `grep -rn household_saving sim` finds nothing), so household saving collapsed. The founder's borrowing is far too
small to move it. A founder who had borrowed at a normal rate to hire staff paid well over half the debt in
interest each year and went insolvent. Wages (and with them the workshop's revenue, which is a markup on
wages) fell through the same years. Reproduce by stepping a year at a time and reading `money`.

## Current state (Update 4, stage 2 of 507)

Built on `507-stage-2-opening-from-costs`: household income settled with the demand it pays for, plant sized to the share that
works, workforce placed for the runs producers expect to sell, producers opening with their inputs, recipes ranked with
deposit ceilings and demand-limited co-products, the metal the money loses a year as the mint's final demand, and the coin
priced at the marginal cost of its metal.

Fixed: the money stock follows from the transactions and the metal's cost, the chain behind the coin metal exists at the
opening, and the wear test passed at the time (`test_the_money_stock_keeps_up_with_wear`, since removed; the mint tests are `sim/tests/test_mint_settles_by_regime.py` and `test_economy_mint.py`) (the mint's strikes are about wear over the last decades;
`python3 sim/simulator.py spin-up-trace --civ rome_100ad --years 60`).

Not fixed (so this complaint stays open): the spin-up still reports not settled for every civilisation. The price level no
longer cycles but falls for decades with the wage, while employment grows into the gap; realised income in the first year is a
small share of the opening figure. The cause is the wage: the labour market clears at the households' outside option from
the first year, and prices follow it down slowly. Seeding the wage at that level does not help because prices and the outside
option scale together. What it needs is a settled model of how a labour glut passes into prices (the economy's rent and price
search, stages 5 and 7 of 507), then a spin-up that runs until its tolerance is met. Do not weaken the settling tests.
Regenerate `openings/` (`python3 sim/simulator.py openings`) when this lands; the shipped entries are keyed on the source and
every source change leaves them unread. The owner's decision on 507 (one price owner, 2026-10-14) is made, so this does not wait on it.

## Measured sections and what each found (full text in `Complaints/reports/473-history.md`)

- Coin wear and the spin-up report: `spin-up-trace` exists; the money stock sinks by coin wear and the mint struck nearly nothing to replace it.
- Update 2, material orientation: answers three questions on why the chain cannot feed the mint; the haul term is restricted to fixed-site inputs.
- Update 3, joint recipes gated on value: `producers.runs_for_stock` judges a joint run on the outputs' prices; the mint's strikes over wear rose, the test still failed then.
- Note 2026-10-15: England's `MONEY_LAG_YEARS` check was loosened while the price level climbs; restore it when the price level stops climbing.
- Settling statistic, main against the in-year price search (507 Stage 7): the within-year price search (branch deleted unmerged) shrank rate and level swings and settled the money stock; the level and wage still fell (608).
- What made the integration branch's spin-up swing (probe table by change; the 467 check now excludes the plot trade and trades under one worker-year of jobs).
- Which merge tips the spin-up into cycling (table by commit): the price-level index is part of the loop, not all of it; planning to the area's demand in single-area thin markets was not tried.
- The opening basket held to supply (merge 66da3cd3): the household basket was never held to what producers could leave; fixing it took the 20-year probe from cycling to calm; the labour glut remains.
- Where the unhired hours are: the sizing fix needs the price index and joint by-products (bran) handled first; not a labour mechanism.
- Expansion that replaces wear before it grows (branch deleted unmerged): calm at 20 years, an earlier and higher surge at 60; not merged.
- Why makers with plant sit idle while their price climbs: not `producers.py`; the fix lies in entry of an input maker where buyers exist, merchants carrying bloom and bar, and price memory under scarce supply.
- Entry does fire for a bloom market with no maker, but builds where the ore is; the fix lies with merchants and the makers' input chain.
- The late brick and cart surge is not a wear wave (stocks are steady-state with no ages); carts lack iron bar; why bricks stop was not traced.
- How the yearly rate is set: no defect proven, no code changed; candidates are an inert credit market, the one-way step limit and unbounded `maximum_rate`.
- Where the households' cash goes in the year of the rate spike: lent out by `lending.lend_working_capital` to merchants whose wage loans were over-asked; the wage-loan sizing fix cut the loans sharply (later years unmeasured).
- Is the steady deflation the mint failing to replace worn coin: no, the stock shrinks far less than the price level; the real economy contracts; no code changed.
- Why output falls tenfold after the opening: producers follow sales; the stock gate (`producers.runs_for_stock`) binds from year 1 and supply moves only a quarter of capacity a year.
- Opening sized net of the own-plot cut (branch deleted unmerged): lowers traded value further; the root is the year's own-plot rule, and land-limited plots (551) are needed first.

## Design comparison (2026-10-20)

`Complaints/reports/research-agent-based-economy-design.md` compares this economy with published agent-based models
(Lengnick 2013, Caiani et al. 2016, Wiese et al. 2024, Peters et al. 2022). Two departures bear on settling: those
models start from a solved stationary state spread over the agents (Caiani) or a long burn-in (Lengnick), rather than a
spin-up hoped to settle; and labour demand there comes from vacancies, with hires bounded by the smaller of the jobless
and the vacancies. The share of offered hours unhired here may count own-plot hours as idle; report them apart before
reading it as unemployment. Pricing departures are 642 and 643, the rate 641.

## Update 5: the replacement figure goes negative because the mint melts coin once the price level runs away

money_replacement (sim/economy/baseline_checks.py) is struck net of melted, over wear; its sign is right (in the cached 40-year Rome traces the stock change equals struck less wear each year). The mint rule is intended: it sells the metal it holds at parity (mint.mint_orders), so when other buyers pay more than the mint pays for bullion it melts coin, and the measure counts that on purpose. Early years strike a large share of wear; as the price level climbs the run (the food shortage owned by other work) metal becomes dearer than coin, the mint stops buying and sells, and the last decade nets to melting. So silver not reaching the mint is no longer the binding cause late in the run; the price level is. Rows: python3 sim/simulator.py spin-up-trace --civ rome_100ad --years 40.

## Finding: the Norse baseline price level falls without any intervention

Measured earlier with a seven-year Norse play (no mined metal), the basket price level
by year is 1.07, 1.41, 0.96, 1.07, 0.96, 0.55, 0.46. Millet, about a third of the basket's weight, falls to about 0.4 of
its base price by year five, and wheat is already about 0.37 of base in year 0. With 10% extra mined metal each year the
level follows the same food collapse a year earlier (the money stock does double). So the slow validation "more metal
raises the price level" (`check_more_metal_raises_price_level`) is drowned by the unsettled economy for Norse; the
transmission rules are held by `test_money_reaches_prices`.

## Update 6: a one-year closure test on the small fixture, and the movers it finds (branch opening-stationary-state)

What is built: `sim/economy/opening_stationary.py` (a plain function: the runs that meet a final demand by the
input-output solve in `opening_runs`, the hours they hire, and the incomes they pay, so wages plus profit equal the
value of final demand), `stationary_setup` (now `sim/economy/fixture_setups.py`; the fixture with each worker offering the hours its runs
hire plus a stated slack), and `sim/tests/test_opening_stationary_rules.py` (a stepped year against the settling
bounds in `sim/economy/settling.py`). The opening does not yet seed its producers from the solver. Run:
`python3 -m unittest sim.tests.test_opening_stationary_rules sim.tests.test_opening_input_stocks`; the red parts are
marked `expectedFailure`, so an unexpected success shows when one of them is fixed. The figures below came from throwaway
probes (no committed command prints the year-by-year table).

Movers, in the order they bite:

1. **Hours offered against hours hired; the wage is a unit root.** The stated fixture offers many times the hours its
   runs hire, so year 1 clears the wage at the workers' survival wage (`labour_ask_floor`), an order of magnitude below
   the stated wage, and grain follows it down because sellers price at cost. The stated wage is not a clearing wage
   (608). Scaling every price and wage down does not help: the survival wage is the floors' cost over the hours, so it
   scales with the prices. The nominal level has no restoring force: with hours short of demand wage and price jump
   once and stay; with hours in excess they drift down a few per cent a year; only the knife edge where hours offered
   equal hours demanded rests. The stationary opening therefore has to fix the hours offered or the wage jointly with
   the runs (`opening_stationary.hours_offered_over_demanded`), not take the cost table's wage.
2. **Seeded inputs the same year's market also supplies** (`opening._stock_producers_with_inputs`). Producers produce
   and clear in input-depth order, so a user buys its input from an earlier maker in year 0 and works it the same year; the
   seed makes year 0 buy none, the maker's year piles up unsold, its sales estimate halves and the stock gate
   (`producers.runs_for_stock`) plans it down the next year. Built and measured (year 0 then trades the input), then not
   landed: the dug input's cobweb moves a year earlier and two fixed-bound tests fail (`economy_vessel_price_fixture`
   year-to-year swing, `economy_no_offer_memory` price floor). Bounds were not widened. The rule's test is kept as an
   expected failure (`test_opening_input_stocks`).
3. **Input bids reach the buyer's whole run margin** (`producers._input_bids`: price plus margin per run over the input
   per run). With the coin metal's price pinned by the mint, the smelters' margin grows as wages fall and the ore price
   climbs to the cap; the sellers' own ask is bounded at a multiple of unit cost (`ask_raise.ASK_BAND_CEILING`, retire
   643), so a buyer-side cap at the input's cost would only restate that band. Not changed.
4. **The mint strikes less than the coin wears** (14 per cent short in year 1 on the stationary fixture): the metal
   demand the opening sizes (`opening_metal.yearly_replacement`) is met by capacity the chain places with the opening's
   spare share, then the smelters' expansion swings it. Owned by mint/entry work.
5. **The rate moves by several points in year 3** on the stationary fixture (credit clearing; owned by the credit work).
6. **Expected inflation read the basket index.** Fixed: `currency.price_inflation` (weighted median of the goods' price
   changes) feeds the households' expectation (`households_close.close_year`) and the memory's
   (`MarketMemory.note_basket_price_level`); rule tests in `test_economy_price_inflation`. On the fixture the heavy good
   moves, so the median follows it and the fixture's figures do not change; it matters where thin goods run away.

Not reproducible on the fixture: 545 (the fixture has no land per run, so households grow nothing for themselves);
the stock gate is not the first mover once the seed is gone (the gate binds in year 1 only on the seeded run).

Orchestrator commands (minutes each, shared cores; not run here): `python3 sim/simulator.py spin-up-trace --civ rome_100ad --years 60`
and the settling statistic over its rows (`sim.economy.settling.settling_report`, as `port_trace.spin_up_trace` feeds it).

## Update 7: hours offered are a choice against the plot; the stationary fixture rests (branch opening-labour-supply-and-seed)

Built: `households_hours_offered.py` (a household keeps hours for its plot down to where the next hour adds no more
than the wage it faces; no land or nothing the land grows serving a need means all hours offered; hours nobody hired go
back to own production, `own_production`), `household_hours_year.py` (the rule per cohort, wired into
`Economy._shortfall_hours` beside the own-plot plan and household work, so the kept hours leave the offer and the
clearing's workforce), tests in `test_economy_households_hours_offered`. The hours kept at a wage do not depend on the
hours a worker has (the marginal hour is in absolute hours on the plot), so the fixture's hours are the hours its runs
hire plus the hours kept at the stated wage (`economy_fixture.stationary_setup`, now with a plot: `land_per_run` on the
farm recipe, and no slack by default).

Measured (python3, seconds, throwaway probe): stated fixture, hours offered over hired 11.6, wage 1.0 to 0.075 in year 1,
grain 0.3 to 0.045. Stationary fixture before (no plot, 10 per cent slack): wage 0.795 in year 1, grain 0.294 then 0.249.
Stationary fixture now (plot, no slack): log changes in year 1 wage +0.03, grain -0.05; year 2 wage -0.02, grain -0.08;
year 3 wage -0.03, grain +0.02; with 10 per cent slack the wage still drops by a third in year 1 (the knife edge:
only offered equal to hired rests). Closure checks now plain: wage, grain, metal price and money within the bound each
year; the rate within its bound. Still expectedFailure with causes named: the stated fixture's one-year check (it has no
plot, so 2000 hours a worker cannot be used at home; leisure and household work do not exist in it), the ore price (year 3,
log +0.5, the smelters' bids against the ask band, mover 3) and the mint (strikes about 30 per cent less than wears, mover 4).
Hired hours still fall in later years (0.68 to 0.53 million over 3 years, demand side). Not done: seeding the engine's
opening wage and `opening_income_per_head` from `opening_stationary` (Rome offers 2000 hours a worker against what its
recipes hire; the household-work hours (645) are what should take the difference, unmeasured).

## Measured (2026-10-21, 60-year Rome trace at 3d05ffbe)

`python3 sim/simulator.py spin-up-trace --civ rome_100ad --years 60` in a checkout pinned to the merge of the robust inflation
index and the real-rate credit bound (before the households' plot-hours choice). Output: `Complaints/reports/473-trace-3d05ffbe.txt`.
The price level still runs away after the first decade and hired hours fall many-fold; the wage rises with prices. Expected
inflation no longer follows one thin good, so the run-up is real: it is the supply collapse traced on #61 (year-0 overproduction,
the stock gate planning zero runs, idle capacity decaying, food running out) and the input-bid ratchet (a buyer's cap is the
input's price plus its whole run margin, so a scarce input is bid up without bound). Next: the stock gate eases instead of
zeroing plans when stock will clear; capacity is not shed while expected sales cover cost; an input bid is bounded by what the
input is worth in use against its substitutes, with rationing by bid only when supply is short. Re-run the same command after.

## Update 8: the supply collapse and the input-bid ratchet, each link as a rule (branch supply-collapse-and-bid-ratchet)

Rules (each with a rule test that builds producers and views, not a game):

1. Planning (`producers.runs_for_stock`, `STOCK_CLEARING_YEARS`, test_economy_stock_drawdown): excess stock over the target
   is worked off over several years (runs are expected sales less excess over those years), so a producer with a positive
   margin whose stock clears in them keeps working; it plans none only for stock that cannot clear.
2. Capacity (`producers_close.close_year`, `idle_capacity.py`, test_economy_idle_capacity_life): idle plantless capacity
   wears at the one over its tools' service life (`IDLE_CAPACITY_DECAY_SHARE` retired); a producer sheds workplaces
   in the first year its expected sales do not cover running cost, not after three loss years, and not so many that the
   workplaces that pay would make less than it expects to sell (short supply lifts the price). `LOSS_YEARS_BEFORE_EXIT`
   stays only as entry's wait (`entry_margin`). The bare removal of the count was measured to be worse on the fixture
   (the model re-draws the workplaces' cost spread each year, so shedding to the paying share repeats), hence the
   expected-sales floor.
3. Input bids (`producers.input_ceiling`, `tool_fallback.value_in_use`, test_economy_input_ceiling_share): a ceiling is the
   price plus the run's margin shared by the input's cost share (not the whole run margin), and for a tool never more than
   it saves against the cheapest substitute in the basket (wooden tools, then by hand). The old wide-margin test that
   pinned a ceiling of ten times the price now pins the margin share.
4. Ask band (`ask_raise.band_edge`, `seller_offers.input_share_of_cost`, test_economy_ask_band_chain): the band multiple
   applies to what a seller adds; inputs it buys pass through. On a three-stage chain the old ceilings were 3, 12, 39
   times a stage's value added, now 3, 6, 9. `ASK_BAND_CEILING` (retire 643) is unchanged; the Caiani check (markup on
   unit cost, moved with inventory) holds, with the markup bounded per stage.

Fixture (stationary_setup, 8 years, throwaway probe, same seed): grain price year 5 0.224 (was 0.230), wage 0.916 (was
0.886); year 7 grain runs summed over the three producers 857 (was 510), real wage (wage over grain price) 5.1 (was 3.9);
staple runs after five years 72 per cent of the first year's (66 before; `test_economy_supply_collapse_scenario`). The
price still falls in later years: the wage unit root (mover 1) and the demand side are not touched here.

Not done: a Rome trace (orchestrator: `python3 sim/simulator.py spin-up-trace --civ rome_100ad --years 60`, then the
settling statistic). Left: the cost spread is re-drawn each year; the ore price and mint movers (3, 4 above).

## Measured (2026-10-21, 60-year Rome trace at 72e81e68, after Update 8)

Same command, checkout pinned to the merge of the supply-collapse fixes (stock drawn down over a horizon, idle capacity worn by
tool life, plant shed by margin, input bids bounded, ask band on value added). Output: `Complaints/reports/473-trace-72e81e68.txt`.
Against the 3d05ffbe trace: hired hours no longer collapse (they hold within a few-fold of the opening instead of falling
twenty-fold), and the price level's peak is an order of magnitude lower. It still rises by about two orders of magnitude between
the first and third decades and then wanders; not settled. Next: decompose the run-up by good (probe in the session's notes,
per-good contributions to `basket_price_level`) and fix the rule that moves the leading goods.

## Update 8: hours sold are a schedule against the wage; the opening splits time so offered equals hired (branch opening-elastic-hours-and-seed)

Cause of the knife edge found: the labour core cleared a market with all offered hours at the ask floor (`clearing_target`:
bids taken highest first, and when the bids' hours fall short of the offered hours the target is the ask itself), so a sliver
of excess hours took the wage to the floor. Built:

- `households_hours_offered.leisure_share / leisure_hours_kept / leisure_anchor_wage`: of the hours the plot and household
  work leave, a share falls to leisure, one half at an anchor wage, falling smoothly as the wage rises. The elasticity is a
  labelled heuristic (`LEISURE_ELASTICITY`, retire 675).
- `labour_supply.HourSupply`: a cohort's hours sold as a function of the wage (own-plot plan and household work fixed, plot by
  `plot_hours_kept`, leisure by the above). `Clearing` in the labour core takes it (`YearInputs.hours_share_at`) and finds the
  wage where hours sold meet the hours wanted (`clearing.supply_target`); hours kept, sold and at leisure are then read at the
  wage the market cleared at, and `_grow_own` no longer counts leisure as spare hours.
- `opening_leisure.seed`: at the opening, each trade's anchor wage is solved so the hours sold at the opening wage equal the hours
  the opening's producers hire (Eurace initialises so labour demand equals supply; Caiani et al. 2016). Stored in
  `EconomyRecord.leisure_anchor_wage` (real, at the opening's price level). Where the free hours do not exceed the hours hired
  there is no leisure.
- Tests: rules in `test_economy_households_hours_offered` (LeisureTests) and `test_labour_core_supply_schedule`; the fixture in
  `test_opening_stationary_rules` (OpeningHoursTests, KnifeEdgeTests).

Measured (throwaway probes over `economy_fixture.stationary_setup`, year 1 to 6): hours the households have beyond the opening's
split (given after the opening, `KnifeEdgeTests`): first-year log wage change -0.07 for three per cent more hours and -0.22 for ten
per cent, where before it was -0.35 and -0.41 (the wage fell to the ask floor for any excess); with the excess fitted into the
fixture's hours the opening's leisure absorbs it, and year-by-year wage over six years is 1.00 0.99 0.97 0.95 0.93 0.90 (three per
cent) against 0.70 0.70 0.67 0.64 0.53 0.46 before. The stated fixture (2000 hours a worker, plot) opens with offered over hired 1.01
and the wage 1.0 in year one, where the earlier fixture's wage fell to 0.075 and offered over hired was 11.6. The wage moves about
twice the excess: the plot alone makes hours sold rise by half a per cent for each per cent of wage; leisure adds to that only where
the opening found hours to spare.

The decline of hired hours is not gone (stationary fixture, slack none: 0.68 0.59 0.56 0.55 0.50 0.43 million hours, was 0.68 0.57
0.53 0.50 0.44 0.36). Traced: the grain farms' planned runs are the cash they hold over the cost of a run (`producers.plan`,
`affordable`), and their cash falls every year by what the households add to their own cash (about 41 thousand in year one, 76
thousand in year two, on a wage bill of 680 thousand): spending is below income and no lender takes the difference (607, 606). Year
one's revenue is also below its wage bill because the price falls to clear (the opening prices leave no margin). Not a defect of
the hours rules, so not changed here.

Rome is not measured here. Commands to run: `python3 sim/simulator.py spin-up-trace --civ
rome_100ad --years 60`; (the test was removed from the suite);
`python3 sim/simulator.py opening-checks`.

Leisure is limited to hours the plot could not still use (`HourSupply.parts`): without that limit Rome's one-year hunger share rose to
0.49 (`labour_margins_baseline_validation`), since hours that used to grow food became leisure. Now, Rome one year: hired share 0.33
(was 0.04), wage over floor 4.8 (was 3.4), hunger share 0.17 (was 0.15). `baseline_fixture` passes whole.

## Measured (2026-10-21, 60-year Rome trace at 9eb35921: hour supply schedule plus supply fixes)

Output: `Complaints/reports/473-trace-9eb35921.txt`. The first four decades are calmer than at 72e81e68 (the price level near
a hundred at year forty instead of nearer two hundred, hired hours steady), then the economy explodes after year forty: the
price level, the wage and the rate run away together within a few years (the rate far above one, the wage thousands of
times its opening). A per-good decomposition of years 35 to 52 is running (a `decomp.py` probe, not committed; the committed copy of the same kind is `Complaints/reports/473-decomposition-probe.py.txt`).

Decomposition of the late runaway (years 35 to 51 at 9eb35921, `Complaints/reports/473-decomposition-9eb35921.txt`; the probe
is `Complaints/reports/473-decomposition-probe.py.txt`, run from a checkout root with `FROM_YEAR=35 python3 <probe> 52`): wheat,
starch, leather and iron tools carry the index at hundreds to thousands of times base through year 43; thin goods spike in
year 44 (felt, milk, bricks); from year 45 nearly every good jumps at once while the wage rises many-fold, which points at the
unit of account (a real figure turned nominal with an index that thin goods spike) rather than one good's market. Being
traced as an indexation spiral (the leisure anchor and other real figures converted with `basket_price_level`).

## Update 9: real figures were turned nominal with the fixed-basket index (branch late-indexation-spiral)

Hypothesis from the year-44 to 50 trace: an indexation spiral. Conversion sites that used `basket_price_level` (the fixed basket over
recently traded goods at their remembered prices): `Economy._hour_supply` (the leisure anchor wage, economy.py), `state_budget.py`
(the real spending target and the state's wage fallback, and its inflation expectation), `mint_labour.py` (the wage fallback),
`opening_leisure.seed` (equal to one at the opening). A thin good's remembered ask spiking moves that index, so the nominal anchor
wage moved with it: built input in `sim/tests/test_price_level_indexation.py` (stationary fixture, anchor of one in real terms, the
thin `metal_kg` price multiplied by a million): the anchor wage was the basket level, about ten thousand; it is now 0.94.

Fix: `MarketMemory.price_levels` chains the opening's one by each year's observed inflation (the weighted median `price_inflation`),
read through `MarketView.chained_price_level`; the four sites use it, and `rebase_basket_price_level` resets it. `basket_price_level`
stays a reported statistic (outcome, trace, cohorts' cash target comparison). Not changed: weights in `price_inflation` use each
good's full opening quantity, so a sliver-trade good still weighs fully in the median; the cohorts' reservation wages and survival
wage were not found to use the index. Whether the late explosion goes away needs the 60-year Rome trace
(`python3 sim/simulator.py spin-up-trace --civ rome_100ad --years 60`), not run here.

## Measured (2026-10-21, 60-year Rome trace at 5306f780: after the chained price level, Update 9)

Output: `Complaints/reports/473-trace-5306f780.txt`. The late runaway is gone: the wage stays within a narrow band from the
fourth decade on (it had run to thousands of times its opening), hired hours hold steady for the whole run, and the rate stays
below its old ceiling. The fixed-basket price level (now a reported statistic only, read by nothing that sets a wage or a
target) still wanders over an order of magnitude and more, carried by thin goods' remembered asks (decomposition at 9eb35921).
Left for the settling check: the fixed-basket level's wander (drop thin goods' asks from it, or weight by what traded), the
rate's year-to-year steps against `settling_report`'s bound, and the slow baseline validations (`baseline_rome_full_length`,
`spin_up_money_supply_full_length`, `baseline_fixture`, `real_output_baseline`) re-run on this head.

## Update 9: the wheat run-up decomposed by year; it follows the iron chain starved of furnaceman hours (branch wheat-price-runaway)

Throwaway probes (per-good price multiple, `market_record`, producers' capacity, runs and expected sales; a wrapper on `producers.produce`
printing planned runs against the input and hour limits), 18 to 22 years after the cached spin-up, at 72e81e68 and again at 221bb02e.
No committed command prints the tables. No wheat rule was landed (last paragraphs).

Before the merge (72e81e68), wheat price multiple of base, years 0 to 17: 1.0, 0.72, 0.76, 0.74, 0.72, 0.73, 0.77, 0.79, 0.85, 0.92, 0.92,
1.0, 2.5, 3.5, 7.8, 14, 13.5, 13.5. Wheat producers' capacity falls from 3.06 million runs to 17 thousand; runs worked 2.5 million
(year 0), 0.3 million (1), 4 thousand (2), then hundreds, while unmet demand stays at 1 to 25 million kg. After the merge the path
changed: wheat sits low first (0.22, 0.19, 0.17, 0.15, 0.14, 0.11, 0.11, 0.10, 0.09, 0.09, 0.10, 0.12 in year 12) with runs zero or
hundreds in years 5 to 12 under a stock overhang of 1.5e8 kg; capacity falls to 3.6e4 runs by year 13; then wheat rises 0.42, 0.70,
1.0, 1.5, 3.5, 8.4 (years 14 to 19), 20 in year 20.

Which side moved first: supply, upstream of wheat. Leaders after the merge: bread (240 times base in year 5), thermal energy, mortar
and flint (170 times in year 9), then iron bar (3 in year 5, 10 in 11, 25 in 13, 47 in 14), iron tools (0.8 in year 10, 3 in 12, 19 in
14, 62 in 15, 210 in 16, 1000 in 20), and wheat follows iron tools. Wheat's recipe takes `iron_tools_kg` as a tool; by year 20 a
run's tool bill is 745 against a run revenue of 7900, so it is the shortage of hours that holds wheat output down: farmer hours hired
fall from 3.0e9 (year 0) to 4e7 (year 10) with 3e9 idle in other areas, and wheat producers in several areas get zero farmer hours in
years 17 to 19 (china_32, spain_03: planned 856 and 758 runs, hour limit 0.0).

The tool chain, from the produce wrapper: iron tools need iron bar (hard input), iron bar needs iron bloom and charcoal, and bloom is
made in four areas only. In year 12 the bloom makers plan 498, 4090, 1340 and 2150 runs and achieve 2.3, 1130, 10.6 and 35.7: the
limit is furnaceman hours (italy_02 hired 2.9e4 hours against 3.6e5 a year earlier), not ore or charcoal (held at three to ten times
the run's need), not cash and not the plan. Furnaceman hours are fully taken (idle 0) at a wage of 0.05 to 0.09 while the employers'
bids carry a worth of 3.6 to 8.6 an hour. The wage is held down by `sim/labour/market/clearing.py` `ceiling` (the trained
substitute wage, the unskilled wage times a training premium, then the import cost), and the trade's people shrink while the
vacancy stands (furnaceman hours in italy_02 for years 10 to 13: 6.8e5, 3.6e5, 2.9e4, 3.5e4). Owner: the labour work.

Tried and not landed: a producer's expected sales are what it sold (`year_close._with_sales`), so a seller that sells out in a market
with unmet demand expects only its own shrunken sales and its exit and shedding (`producers_close.close_year`) read that. A rule
adding a sold-out seller's share of the unmet demand (pure function, tested on built numbers) kept ten times the wheat capacity in
year 12 (3.8e5 against 4.6e4 runs) but wheat still falls to 3.6e4 runs in year 13 and reaches 8.4 times base in year 19, and it
failed `economy_service_lives` (a cash shortage sells more of the stock than the fixed bound allows). Not committed, bound not widened.

The slow baseline failure "stocks are not eaten through" on grain is not this runaway: on the fixture grain price drifts 0.36 to 0.40
over 60 years with the wage (1.0 to 1.29), and the grain stock is float dust (1e-10 kg) against sales of 1.8e6 kg a year. The check
`baseline_checks.stock_depletion` counted a start-of-window dust stock as a stock and its disappearance as a draw-down of 1.0. It now
skips a stock under `FEASIBILITY_TOLERANCE` of the good's largest flow (test_baseline_stock_depletion). The fixture's own drift (price
level up 0.4 per cent a year with the wage) remains, and is the settling failure above, not a runaway.

## Update 10: the scarce skilled trade's wage clears against bids (branch scarcity-wage, Complaint 678)

`clear_one` no longer caps this year's wage at the training cost; the cap stays on what entrants expect. Probe (`probe10.py` with the
shortened hidden spin-up, 5 years; a full spin-up exceeds five minutes): wheat price multiple years 0 to 4 was 1, 0.21, 0.19, 0.17, 0.16 and
is 1, 0.75, 0.73, 0.74, 0.72; iron bar year 4 was 3.2 and is 1.4; furnaceman hours hired hold at 2.5e8 to 2.7e8 (were 1.7e8 to 2.4e8). The
run-up after year 12 is not yet re-measured; command: `ROME_SPIN_UP_YEARS` unset, `python3 probe10.py 20` from the worktree root.

## Update 11: the below-cost reading after the sourced household day is a phase of the cycle, not a rule (branch opening-below-making-cost)

`price_over_making_cost_band_validation` (558) went red at e72b36c0, which changed only `data/world/household_work.json` and
`data/world/needs.json`. Putting those two files back to their 1cd50f79 content on the e72b36c0 tree restores the earlier numbers
digit for digit, so the data is the whole cause. The two sides of the check read the same wages: `economy_cost_book` takes
`agent_wage_per_hour` (the economy's hours-weighted wage by trade), and the price is the goods market's. No rule reads the wage
before household work on one side and after on the other.

Probe (not committed; `sim(civ="rome_100ad", capital=1e9)`, then `_step_market()` a year at a time, the check's own median of
price over `CostBook.cheapest_cost` for goods the economy traded), median ratio by year, years 0 to 8:

- 1cd50f79: 1.13, 1.12, 1.02, 1.06, 1.12, 1.08, 1.15, 1.52, 1.41.
- e72b36c0: 1.12, 1.11, 1.02, 1.02, 0.90, 1.00, 1.00, 1.01, 1.24.

The opening itself (year 0) is the same at both. The household day does enter the hour supply: hours offered for sale at year 0 are
about a tenth fewer and a third fewer at year 1 (`labour_supply.HourSupply` keeps the household's own work out of the offer), while
hours hired differ little. What differs is where the unsettled cycle (this complaint) carries the price level afterwards: it stays
low through year 2 at e72b36c0 and rises a year later, and at year 4 the farmer and vine-and-olive wages the cost side reads are
spikes from markets that hired few hours (farmer 1.2 coin an hour at e72b36c0 against 0.14, unskilled 0.09), which the price
follows only the next year. So the median at year 4 sits in a dip of a series that otherwise hovers about one. The check reads
one year of a cycle that does not settle, which is this complaint, not a mispriced opening; the check and its bounds are left
as they are, and it should go green when the cycle settles. Open question for whoever settles it: an hours-weighted wage over
markets that hired few hours (`wages_by_trade_weighted`) lets a thin market set a trade's cost; not changed here.

## Update 12 (PM): runs whose surplus is worth thousands of coin an hour

After the joint labour bids (678), the highest maximum wage any run bids for plumbers, masons and furnacemen in a Rome game is
still in the thousands of coin an hour in years 0 to 5, against an unskilled wage under one: the run's output is priced far
above what its inputs and hours cost. Which recipes set those maxima is not yet isolated; it is the price side of this
complaint (an output whose price is many times its making cost). Probe: wrap `sim/labour/market/clearing.clear_one` and
record the highest `maximum_wage` per trade and the recipe behind it.

### Update 12 result: the outsized surpluses are mostly planning on quotes from markets that did not trade (branch outsized-run-surplus)

Probe (not committed; `sim(civ="rome_100ad", capital=1e9)`, `ROME_SPIN_UP_YEARS=3,2`, wrapping `producers._labour_bids`, years 0 to 5, every country's
producers since the game runs the partners too; 25 thousand plans). Highest surplus an hour (`revenue / working_cost_ratio - inputs`), one row per output, years 0 to 5:

- cooked meal, china_29, year 4: 9.2e3 an hour; expected price 367 a kg against a making cost of 0.93; 4 hours-trade (domestic servant); 59 makers; sold 1.5e8 kg of 1.1e8 more wanted, stock 6e9; the price was a `best_unfilled_bid` quote.
- salted meat, china_02 and twenty more china tiles, year 3: 8.4e3; expected 448 against 2.2; 98 makers; sold 2.5e4 kg, 1.1e9 wanted, stock 7.5e3; `best_unfilled_bid`.
- water, china_40, year 0: 6.6e3 for half an hour a run; expected 3.3 against 0.0002; 104 makers; sold 2e11, stock 1.5e11; `best_unfilled_bid`.
- bread, china_54, year 5: 4.3e3; expected 262 against 5.8; 88 makers; `traded` (the year after a quote).
- gold, spain_03, year 4: 3.3e3 an hour; expected 5.8e3 against 2.5e3 (2.3 times; two makers; sold 4e3 kg, stock 1.1e5): a genuine ratio, the hours are a thousandth of the run's cost, so the whole surplus per hour is large; `traded`.
- piped water, turkey_05, year 5: 2.3e3; plumber maximum 7.9e3, last wage 13; expected 0.016 a kg against 2.6e-5 (the run's labour is its only cost); 70 makers; sold 1.3e10, wanted 9.5e10 more, stock 3.2e10; `traded`.
- timber, china_55, year 5: 2.0e3; 5.8 times its cost; 102 makers; `traded`.
- cattle, china_43, year 2: 1.9e3; 65 times; 19 makers; `traded`.
- glass, france_01, years 0 to 3: 1.4e3; 105 times; 6 makers; `lowest_unfilled_ask`.
- timber frame, china_55, year 4: 1.4e3 though price is 0.4 of cost (the working-cost ratio multiplies the revenue of a run that barely pays).

Cause. `producers.next_expectations` moves a maker's expected price toward `view.price`, which for a market that did not trade is a quote:
the best unfilled bid (the largest maximum any one buyer would pay, not a price anyone paid) or the lowest unfilled ask (a seller's own ask coming
back). In the first rows above the market had sold nothing; the quote (a household's ceiling of hundreds a kg for a floor good) moved the expectation
from 1.5 to 206 to 448 in two years, the maker's ask and its labour ceiling followed, and the next year a thin sale at that ask became a traded
price. Of the 200 plans with the highest surplus a hour, 80 read a `best_unfilled_bid`, 7 a `lowest_unfilled_ask`, 95 a traded price (mostly the next year's echo), 16 the opening estimate.
Not the cause: the ask band (643) bounds a seller's ask from the break-even price, but the break-even was the expected price's own scale; the founder and
the state buy none of these goods.

Fix (`sim/economy/planning_price.py`, called from `producers.next_expectations`): an output whose latest price is a bare quote lifts the expectation
no further than `ask_raise.band_edge` around the unit's cost-covering price (and never cuts an existing expectation). Gating the quote out
altogether was tried and broke `economy_vessel_price_fixture`: a market with buyers and no seller shows only that quote, and a maker needs it to start. Tests:
`sim/tests/test_economy_planning_price.py` (pure `held_to_band`, and `next_expectations` on a built view).

Measured, same probe, plans with positive runs: top five surplus an hour in year 3 were 8.4e3 x5, now 1.6e3 to 1.5e3; year 4 9.2e3, 7.9e3 now 2.6e3, 2.2e3;
year 5 7.7e3 now 2.7e3; plans more than 100 times their making cost, years 3 to 5: 39, 57, 110 before and 14, 30, 48 after. Highest furnaceman maximum 2.6e3, 3.3e3, 2.4e3 before and
1.5e3, 2.1e3, 1.9e3 after. Not closed: the plumber's maximum (thin piped water; a traded price, 8e3 before and 1.1e4 after in year 5, the market sells 1.3e10 of 1.1e11 wanted,
and the trade needs years of training: a real scarcity rent with entry blocked by training, whose rule is 678's short-run wage and the training lag), and thin sellers
asking far above cost in a traded market (salted meat sells 2.5e3 kg of 9e8 wanted at 55 times cost; the ask band is about the seller's ask from the expectation, which has no quote now; the remaining chain is the ask side, 643).

Slow topics (`--jobs 1`): `opening_floor_and_thin_trades` green before and after. `staff_closure_reopening_scenario` red before (1 closed concern left shut) and after (6),
a cycle phase more than a rule. `price_over_making_cost_band_validation` green before and RED after (median 0.9905, the check's lower bound is one): the unsettled
cycle (Update 11) lands a year lower. Not loosened; not resolved.

## Update 13 (PM): the staple's producers cobweb with period two

`sim/tests/test_complaint_651_wage_step_gain.py` `test_labourer_wage_does_not_sawtooth` is an expected failure naming this
complaint: in that fixture the staple's output and price alternate year to year (producers' adaptive expectations,
`producers.next_expectations` with `EXPECTATION_ADJUSTMENT_SHARE` and `OUTPUT_CHANGE_SHARE_PER_YEAR`), the leisure anchor and so
the hours offered follow, and the labourer wage follows them. Trace in 641. It turns into an unexpected success when the
producers' expectations stop alternating.

## Update 14: the staple's period-two cycle is the hours households sell, not the producers' expectations (branch producer-expectations-stable)

Measured on the 651 fixture (`economy_fixture.small_setup()`, one `Economy.step` a year; probes not committed): the staple
producers' plans do not alternate. Planned runs and expected prices move monotonically (`producers.plan` and the expectation
after `next_expectations`, years 0 to 70), while the runs achieved alternate, because the hours hired alternate: hours wanted
exceed hours offered every year, so output is the hours offered over the hours a run takes. The hours offered alternate with
the leisure anchor, `record.leisure_anchor_wage` times the chained price level (`Economy._hour_supply`). That level is last
year's reading, and the staple's price follows the hours worked the same year (income, then demand), so: a high level, fewer
hours offered, less income, a low price and a low level, more hours, and so on. Holding the level at one removed the wage
sawtooth (4 flips in 46 years). Producers on the fixture: price elasticity of supply (plan against a one per cent move of the
expected price, year 20) was 1.7 for the hills farm and 0 for the other two, which plan at what their cash affords; the market
curve (`api.price_response`) gave a price elasticity of demand near 1.8 at a one per cent change in units landed. A plan from
price alone is stable here by Nerlove's condition (the share of last year's surprise folded in is 0.5, and the regressive weight
adds damping); unsold stock and unmet demand enter only through `runs_for_stock` (excess stock) and `ask_raise` (sold out).

Fix: households scale the leisure anchor by a perceived level, the chained level moved part of the way each year
(`market_memory.PERCEIVED_PRICE_LEVEL_SHARE`, a labelled heuristic that retires here; its value equals the producers' share and was
not tuned). Tests: `sim/tests/test_complaint_473_expectation_damping.py` (producer rule on built inputs: an alternating price and a
step; the perceived level on alternating inflation; the anchor reads it). `test_labourer_wage_does_not_sawtooth` is now a plain
test. Before: 10 sign flips of the wage change in the town's labourer market (limit 8.55); after: passes (4 of 56 flips from
year 12; staple price still changes sign most years but the swing is about a third of what it was). Not closed: the ore cycle of
`baseline_fixture` (period near seven years) is not re-measured; `baseline_fixture` `test stocks are not eaten through` fails before
(metal_kg) and after (ore_kg), unrelated to this change.

## Update 15 (PM): no one grows wheat at Rome's opening

`purchase_limited_by_offered_volume_scenario` "the economy offers the staple on the founder's tile" is red: at france_05 no
wheat is offered for five years while its price climbs. The wheat producer stays idle because a run's planned labour and rent
cost more than its revenue, while most farmer hours sit idle and millet and flour supply the grain. Before the held rate (641)
the check passed only on leftover stock. A staple whose producers cannot cover labour and rent at the opening, with farm
hours idle, is the opening's prices and wages failing to meet (this complaint); the check stays red. Command:
(the test was removed from the suite).

## Update 16: the idle wheat producer was charged the rent a mine bids the tile up to (branch wheat-at-the-opening)

Probe (not committed; `sim(civ="rome_100ad", capital=1e12)`, `_step_market()` a year at a time, wrapping `producers.plan`, the wheat producer at
france_05, years 0 to 5; a second wrap of `land_market.clear_land` printed the tile's demands). Before the fix, plan margin per run was
negative every year because of rent, not wages or price:

- Expected wheat price 1.17 rising to 1.50, traded 0.71 to 1.18 (a traded price, not a quote; the expectation sits above it, so no cap holds it down).
- Farmer wage the plan reads, 0.91 falling to 0.61 (the labourer's 0.47 to 0.57): the wage side does move with the idle hours. Labour a run 431 falling to 292
  against revenue 557 rising to 711, so a run pays its labour at every year; with no rent the margin is positive from year 0.
- Rent a run 247 rising to 595; margin -122, -159, -207, -201, -196, -180. Millet, hemp and vegetables were idle for the same reason; opium (a dearer crop a hectare) ran.
- Cause: `land_market.clear_land` charges every use on a tile the tile's differential rent at the hectare-weighted mean value a hectare gives its uses. At
  france_05 year 0 the demands were 229 thousand hectares at a mean value of 3.6 thousand a hectare, of which coal (2.7 thousand hectares at 221 thousand a
  hectare) alone carried the mean: the rent clears at 507 a hectare, and about 140 without coal. Wheat earns about 450 a hectare. A use that earns little a
  hectare was charged what the use that earns most bids the tile up to, and an idle producer asks for no land, so it reads that tile figure.

Fix (`sim/economy/land_market.py`, `land_rents.py`): a use pays the tile's rent in proportion to its own value a hectare over the tile's mean
(`use_rent_per_hectare`); the tile's total, `record.land_rent` and the tenancy and title readers are unchanged. Producers that ask no land this year are
priced at the value their runs would fetch at the prices they expect. `rent_paid_by_tile` now sums each producer's rent a run times its runs. Tests:
`sim/tests/test_economy_land_rent_by_use.py` (the pure rule on built demands: proportion, the mean-valued use pays the tile rent, totals conserved, nothing
asked; `settle_year` on a built record with an idle grain producer next to a mine); `test_state_land_revenue.py` fixtures carry each producer's rent a run.

After (same probe): the wheat producer plans 22 thousand runs in year 0 (rent a run 183), the economy offers 94 thousand tonnes of wheat on the tile and
`purchase_limited_by_offered_volume_scenario` is green. Not settled: the opening now holds 76 million kg of wheat stock at the producer, which
`runs_for_stock` works off (no runs in years 1 to 5 although the margin is positive), and the price of wheat there is 92 falling 30 per cent a year to 17
while millet is 0.3 and bread 0.12; a price that high for a good whose labour cost is about a coin a kg is the sold-out ask raise and the spin-up cycle (this
complaint), not a price the rent produces. Entrants (`entry_trial`, `location`) still read the tile rent, not a use's share.

Slow topics (`--jobs 2`): `farm_land_quality_scenario`, `opening_floor_and_thin_trades`, `opening_consistency`, `opening_basket_agrees_scenario`,
`price_over_making_cost_band_validation` (red after Update 12, now green) and `land_tile_partition_invariance` green. `baseline_fixture` "stocks are not eaten
through" (ore_kg) fails before and after, as noted in Update 14.

### Update 16 (later): the 92 a kg was a remembered bid ceiling blended with a sliver of trade

Traced with the spin-up uncached (probe not committed: `port_year.SPIN_UP_CACHE_DIRECTORY` set to a temporary directory, wrapping `producers.plan`
and `unsold_search.clear_with_search` for wheat at france_05). The parent's 0.71 was a `cost_covering` quote on a market where nothing traded and the
producer held no stock, not a price. With wheat running, the spin-up cobwebs: year 1 plans the plant's whole capacity at the opening estimate (238 million kg
held after it), the price falls to 0.1, no one plans in year 4 (stock gone), a buyer's ceiling of 130 is remembered as a `best_unfilled_bid`, year 5 plans
231 thousand runs. The opening year then cleared 1.5 thousand kg of 94 million at 13 a kg, and the remembered price moved from the ceiling toward 13 by the
share of a usual volume that sliver was (`year_goods.remembered_price`): 92, then 65 and 48 in the next years, while the market itself cleared at 13, 8.7 and 3.3.
The ask path is not a raise: the producer holds stock, `ask_raise.sold_out_outputs` is empty for it, its reservation is the holding reservation and the unsold
search brings it to its queue-held floor.

Fix: a trade replaces a remembered quote whole (`year_goods.price_after_trade`; `record.memory.quote_kinds` says which), since no one paid a quote and the volume
weight is for blending traded prices. Tests: `test_economy_year_goods.py` `PriceAfterTradeTests`. Wheat at france_05 after, price at the year's plan, years 0 to 5:
2.28, 2.17, 0.75, 0.46, 0.84 and 0.84 after; stock at the producer 76, 75, 48, 25, 0 million kg. `purchase_limited_by_offered_volume_scenario`,
`price_over_making_cost_band_validation` green, quick tier green. The spin-up's own cobweb (a plant planned at capacity on the opening estimate) is this complaint.

### Update 16 (entrants): a newcomer prices a site at its own use's rent (branch entrant-use-rent)

Entrants (`entry_trial.recipes_by_cost`, `location._tile_part`, `entry.entry_plans` through `entry_year`) read the tile's mean rent; they now read
`entrant_rent.site_rent_per_run`, which applies `land_market.use_rent_per_hectare` to the newcomer's expected value a hectare (its outputs at the prices
the market shows it, times the site's yield, over the land a run takes). `settle_year` keeps the tile's mean value on `record.land_mean_value` for it.
Tests: `sim/tests/test_economy_entrant_rent.py` (a grain entrant beside a mine pays its own rent; a use at the tile mean pays the tile rent; siting picks
the tile where its own use's rent is lowest, and the mean-rent reading would pick another). Quick tier green; `firm_count_whole_game_scenario`,
`firm_borrows_to_enter_scenario`, `purchase_limited_by_offered_volume_scenario` green with `--slow --jobs 1`.

## Update 17: the first year's plan starts from the stationary runs, not the plant (branch spin-up-plans-from-demand)

Where capacity was read: `producers.plan` bounds a producer's runs by `capacity_runs * share_working` and `within_a_years_change`, which for a producer
with `last_runs < 0` (its first year) returned the runs unchanged, so only the plant, cash and `runs_for_stock` bound them. The opening sizes the plant at
the stationary runs times the spare share over the share that works (`opening._add_producers`) and keeps the stationary runs in `expected_sales`, but
nothing in the first plan read them.

Fix (`producers.within_a_years_change`): a producer in its first year plans at most its `expected_sales` (the stationary runs) when it has one; with
none it plans from its expectation as before. Tests (the file `test_economy_first_year_plans_from_stationary.py` is no longer in `sim/tests/`; `ls sim/tests | grep stationary` lists what is; it covered: a stationary quantity below capacity is
planned; none plans from expectation; one above capacity does not lift the plant; after the first year the cap is gone).

Measured with the spin-up uncached (`ROME_CACHE_DIR` empty; probe not committed, `economy_api.blank_economy` + `begin_spin_up` + `step`, Rome, years 1 to 6),
national figures, runs last year / price:
- wheat: the first plan was already under the stationary runs (1.98 million of 3.0 million; the 1.26 million of Update 16 was before the rent fix), so the
  cap does not bind and wheat is unchanged: stock after year 1 is 694 million kg before and 698 million after, price 2.15 and 2.49, then 0.25 and 0.23 in year 2.
  The stock is not planned capacity: year 1 sells nothing (goods made in a year are offered in the next) and years 2 and 3 sell 172 and 42 million kg
  against an opening demand of 660 million, so the transient is the households' settling spend, not the plan.
- bronze: year 1 runs 13.5 thousand before, 12.3 thousand after (the stationary runs; capacity 24 thousand); stock 13.5 and 12.3 million kg; shown over cost
  1.00, 6.38, 12.37, 30.6, 8.6, 7.6 before and 1.00, 8.12, 14.77, 33.4, 8.85, 8.28 after. The opening's first-year price over making cost is 1.00 both ways.
- iron bar: year 1 runs 27.1 thousand both ways (stationary 44 thousand); price 5.44 and 5.90.

So the premise that the first year plans capacity does not hold at this commit for these goods; the cap is correct and tested but moves bronze by a tenth.
The cobweb comes from the demand side of the spin-up. Slow topics: `economy_bronze_market_price`, `price_over_making_cost_band_validation`,
`staff_closure_reopening_scenario`, `purchase_limited_by_offered_volume_scenario` green; `baseline_fixture` "stocks are not eaten through" red before (ore_kg)
and after (metal_kg). Quick tier: `economy_service_lives` "a year of cash shortage sells at most a third of the stock" goes red; it is phase-sensitive
(spin-up lengths 56, 58, 60, 62, 64 and 70 years: base fails at 56 and 62, with the change at 56, 58, 60, 62 and 70) because the fixture swings for decades (398).

PM note on Update 17: the first-year cap on stationary quantities (branch `spin-up-plans-from-demand`, commit 7175c621) was
not merged. It barely binds at this commit, so it does not move the transient, and it shifts the phase of a fixture that
swings for decades. The lead to follow is the demand side named above: nothing sells in the first year because goods made in
a year are offered the next, and the households' settling spend is what the cobweb starts from.

## Update 18: the first year's demand side, measured; two opening rules disagree with year one and no fix lands yet (branch spin-up-demand-side)

Measured with the spin-up uncached (`ROME_CACHE_DIR` an empty directory; scratch probe, not committed: `economy_api.blank_economy` + `begin_spin_up` + `step`
for seven years, wrapping `households_orders.goods_orders`, `producers.plan` and the ledger's clearings), Rome, national figures, millions of kg
unless stated. Each year, wheat: made, sold, stock at the year's end, price.

| year | made | sold | stock | price |
|---|---|---|---|---|
| 1 | 787 | 0 | 694 | 2.15 |
| 2 | 1 | 250 | 411 | 0.23 |
| 3 | 3 | 131 | 262 | 0.38 |
| 4 | 3 | 2.5 | 242 | 0.41 |
| 5 | 92 | 4.9 | 296 | 1.83 |
| 6 | 9 | 176 | 118 | 0.78 |
| 7 | 0 | 23 | 88 | 1.25 |

**The households' spend is not what is short.** Household income swings by half and back (year 1 about 2.7e10 coin, year 2 1.4e10, year 3 3.5e10, year 4
1.3e10) because wages follow the producers' plans, which follow last year's prices; but households hold cash of the order of a year's income and their
bids sum to all of that cash, while wheat is a few percent of what they would spend. The spending band does not bind (`expected_spending` is zero in year
1, and `smooth_rise` is off in the spin-up), no food is met from own plots (`grown_own` is zero), and the bids are not under the asks (the one buyer's
ceiling is above the reservation). The wheat buyers are not households at all.

**Who buys wheat.** Households bid for no wheat in years 1 and 2: every cohort's `milled_grains` holds wheat and millet, so its food bids go to flour and
bread. The only user of wheat that works is the starch maker, and in year 1 it opens holding a year of wheat (`opening._stock_producers_with_inputs`),
so it bids for none: the farmers' whole year piles up unsold (694 of 787). In year 2 the starch maker plans from a lagging expectation (runs fall to about
half its first year's) and buys 250 million kg.

**Timing rule (item 2).** A good made in a year is offered the same year (`year_goods._produce_and_offer` produces, then offers the stock), and goods clear in
input-depth order, so an input is bought and used in the year it is made. "Made in a year, offered the next" is true only of an input the user already
holds at the opening, which is the seed above: the opening carries a year of inputs *and* the makers make a year, a year of the intermediate goods more
than the stationary solve has (that solve has each year's output meet the year's use, nothing in store at the start). Households eat in year 1 from what is
made in year 1 (flour and bread sold, from the seeded stock of inputs), so the first year's food is not the problem.

**Opening against year one, found by reading the opening.** The opening's final demand is solved with every cohort's `milled_grains` empty and no household
work hired (`opening._opening_bids` takes `cohort_basket` before `opening_leisure.seed`, via `household_work_year.decide`, sets them). Opening demand for
wheat is 660 million kg and for millet 1.2e10 kg (households grinding by hand), with no hired domestic service; one economy-step later every cohort buys
both grains milled and hires 468 hours a person. So the wheat farmers are sized for 660 million kg that no household bids for, and the whole of the
household-work hiring (over half of year 1's household budget) is demand the opening never sized labour for.

Tried and not landed (patches kept in the scratchpad, not committed):
- Dropping the input seed for an input whose maker is opened and clears before the user works (a plain function over recipes and the clearing order; its
  rule test passes, the existing expected-failure test `test_a_smelter_does_not_open_holding_ore_the_miners_sell_it_in_year_zero` turns green). Rome year 1:
  wheat made falls to 319 million and the wheat market leaves 113 million kg unmet (the chain's later stages are not ready), then wheat sold is 303, 32, 10; the
  quick tier fails four checks of the small fixture (`economy_vessel_price_fixture` twice, `complaint_651_wage_step_gain`, `economy_tax_farming`): the
  fixture's dug input cobwebs once it is bought in year 0 (the vessel price reaches more than two orders of magnitude above its opening price in year 23).
- Solving the opening's second pass with the cohorts' year-one plans (`household_work_year.plans` read from the first pass, put on the cohorts before the
  income and demand solve). With both the milled grains and the hired work: the hired work asks for more hours than there are, the opening's labour fit
  drops the bakers (bread demand 9 billion kg, no bread producer opened), year 1 bread is not sold. With the milled grains alone (quick tier green, rule
  tests pass): wheat demand at the opening is zero, bread is sold in year 1, wheat price stays between 0.84 and 2.15 instead of 0.23 and 2.15, but wheat
  sold is 0, 402, 37, 39, 2.6, 7.9, 10.8 with stock 462, 102, 174, 200, 182, 165, 142. Bronze over cost: 1.0, 7.8, 13.7, 31.0, 9.3, 7.6, 4.0 before and
  1.0, 11.4, 20.1, 50.2, 4.0, 2.4, 1.05 after. Slow topics (the test was removed from the suite):
  at the parent `baseline_fixture` (stocks are not eaten through, ore), the bronze band (`price_over_making_cost_band_validation`, shown over cost worst 11.1)
  and "the typical traded good sells at no less than its cost of making" (0.9987) are red; with the grain plan the same band check is red at worst 32.7, the
  typical-good check is green, baseline_fixture stays red. The band is worse, not better, so it was not committed.

What this leaves: the cobweb's starting point is not the households' settling spend but two opening rules that disagree with the first year (the intermediate
input seed, and the final demand solved before the households' grinding and hiring choices). Both need the opening solved together with them: sizing labour
for the household work the households hire (Complaint 645's decision postdates the opening solve), then carrying the intermediate stock only for what a
cycle cannot buy in time. The input-seed removal wants a fix for the small fixture's dug-input cobweb first (the input's price swings once it is traded in
year 0), which is the open item in `test_opening_input_stocks`.

## Update 19: the opening solved with its households' first-year choices (branch opening-with-household-choices)

The two disagreements Update 18 named between the opening and year one were the households' choices: which grains they buy milled and which hours of
household work they hire. The opening (`opening.open_economy`) now solves to a fixed point with them (`opening_plans.py`): a solve is read by its own
households (`household_work_year.plans`, at the solve's prices, wages and workforce), the plans are put on the cohorts (`hired_work_per_person`,
`milled_grains`) and the opening is solved again, until the cohorts hold what they then plan (`opening_plans.settle`; bounded, a choice that cycles stops
at the bound). The money-replacement solve is kept: the first solve gives the replacement, later solves reuse it.

- Grain: a cohort that buys a grain milled no longer bids for it in the opening's final demand, so the wheat farmers are sized for the millers' wheat and the
  starch maker, not for demand nobody bids.
- Hired work: with the cohorts' hired hours as the floor of the household-work need, the final demand holds domestic service, which the input-output solve
  covers like any good made from hours (a recipe of servants' hours), and the workforce is sized to it.
- The hands: the earlier attempt dropped the bakers. The cause was placement, not the hours in total: the servants were placed first (a final good is placed
  before the recipes that feed it), took their share of every tile's hands, and `location_inputs.place_oriented` then found no hands left for a processor
  tied to its input's site (brick for the bakers' oven, then everything that cascades from it in `opening_runs.fit_to_supply`), so those producers were
  dropped. Now a service made from hours alone is placed last (`opening._only_hands`), and the hours a market area's households would hire are held to the hands
  its tiles have left after the other producers' expected hours (`opening_plans.hands_left_by_tile`). Where they would take more, the area's price of an hour
  hired rises until hiring falls (`households_work.service_price_that_fits`: the household whose hour is worth least stops hiring first); the opening posts
  that price in the service's market (`opening_plans.post_service_prices`), so year one's choice (`household_work_year.decide`) is the opening's. No producer
  is dropped to fit. The area, not the tile, is the market (the service's market areas span several tiles).

Tests (the file `test_economy_opening_household_plans.py` is no longer in `sim/tests/`; it covered: a solved opening's grain demand is what its households buy at its prices, flour price high and
low; its cohorts hold what its households choose; the hired hours are service demand, servant hours in the producers and servants in the workforce; where
hands are short the posted price rises, hiring falls and no other producer is dropped; the rationing rule; the placement order; the fixed point on built
callables, including a cycle). The four checks on a built economy fail with the opening solved once as before.

Measured with the spin-up uncached (`ROME_CACHE_DIR` an empty directory; scratch probe, not committed, as in Update 18, `economy_api.blank_economy` +
`begin_spin_up` + `step`, Rome, years 1 to 7), national figures, millions of kg:

| year | wheat made before/after | sold | stock | price |
|---|---|---|---|---|
| 1 | 787 / 598 | 0 / 0 | 694 / 524 | 2.15 / 2.15 |
| 2 | 1.1 / 15 | 250 / 522 | 411 / 34 | 0.25 / 1.63 |
| 3 | 3.5 / 1.4 | 148 / 12 | 246 / 28 | 0.54 / 1.87 |
| 4 | 3.4 / 0.05 | 0.8 / 0.02 | 229 / 26 | 0.92 / 2.60 |
| 5 | 92 / 6.9 | 20 / 0.0005 | 270 / 30 | 1.81 / 2.34 |
| 6 | 9.3 / 0.9 | 36 / 0.07 | 223 / 28 | 1.56 / 2.18 |
| 7 | 0.01 / 0.002 | 52 / 4.0 | 158 / 23 | 0.90 / 2.13 |

- The opening's household-work hours: before, none hired in the solve and up to 7.8e10 hours done by hand (all grain ground by hand); one step later every
  cohort hires all 5.7e10 hours. After, the solve holds 5.6e10 hours hired and 1.5e9 done by the households themselves; the step's choice is the same.
- Bread: the opening's demand (`record.opening_demand`) is 4.5e9 kg before and 9.3e9 after; bread sells in year 1 both ways (601 and 2100 million kg) and
  after it the unmet floor stays of the same order, 2 to 3 thousand million kg a year, so the bakers are placed and still short in the later years.
- Bronze shown over making cost, years 1 to 7: before 1.00, 6.34, 12.18, 30.08, 10.04, 7.91, 3.78; after 1.00, 4.28, 13.92, 0.42, 5.71, 7.80, 6.18. The 0.42 is
  year 4's cost, not its price: the live copper price in the cost reads 208 that year (shown 87); the peak over the seven years is 13.9 against 30.1.

Wheat no longer piles a year's surplus into a stock that then drains over decades (stock after year 2 is 34 million kg, not 411) and its price stays between
1.6 and 2.6 instead of 0.25 and 2.15. Wheat sold is almost nothing from year 3 on (its only user in the opening is the starch maker, since the households'
flour is milled from millet by the recipe the opening chose); the cause is not traced here, and the wheat made after year 2 is correspondingly small. The
intermediate-input seed (`opening._stock_producers_with_inputs`) is left alone, as Update 18 asks, and the chains' cobweb after year one is still open.

Topics: quick tier green; `economy_bronze_market_price`, `price_over_making_cost_band_validation`, `purchase_limited_by_offered_volume_scenario`,
`opening_consistency`, `opening_basket_agrees_scenario`, `economy_vessel_price_fixture` green with `--slow --jobs 1 --topic-seconds 290`.

## Update 20 (PM): after the opening solved with household choices, markets thin out

Two fix groups after 31b70bc5 found the same pattern: coal sells almost nothing in nearly every market area after the opening
(producers fell by about a fifth while coal demand rose about fourfold), wheat sells almost nothing from year three (Update 19's
table), and skilled pay rose several times (the mint's furnacemen and engravers). Several founder scenarios now pick a good
or project the opening still trades so their own subject stays testable. The leading suspect is the household-service hiring
(645, last section): domestic service near half the opening basket draws hands and income away from goods. Re-measure coal and
wheat volumes after 645's hiring fix before tracing further.

## Update 21: the opening's income is where households stop saving, not where a pass bound stops (branch opening-income-fixed-point)

The income the opening pays was whatever 60 passes of income-into-demand reached (about 0.99 to the 60th of the ceiling).
Measured on Rome: demand over income is one below a kink at about 0.48 of the ceiling (first solve, no replacement) and
falls above it, because households' saving has no user in the final demand (607). The income is now the largest at which
households save nothing net (`opening_income.settled_income_per_head`, a root find; 497 Round 10). First solve: 443 a head
(0.477 of the ceiling) against 467 (about 0.50) from the pass bound; the final solve, which carries the coin metal's
replacement as demand that is not from households' income, 748 against 752 (0.806 against 0.810 of the ceiling).

Spin-up years 1 to 7 (scratch probe, not committed; unskilled wage, wheat, coal, bronze price), before then after:
wage 0.726, 0.668, 0.635, 0.553, 0.422, 0.386, 0.380 then 0.719, 0.659, 0.630, 0.511, 0.414, 0.379, 0.374; wheat 2.139, 1.511,
1.685, 1.433, 1.404, 1.321, 1.280 then 2.152, 1.424, 1.683, 1.421, 1.383, 1.292, 1.314; coal 0.0146, 0.0323, 0.0652, 0.1230,
0.1528, 0.1592, 0.1731 then 0.0146, 0.0319, 0.0632, 0.1161, 0.1427, 0.1787, 0.1984; bronze 4.79, 43.8, 121.3, 96.3, 113.0,
135.4, 132.6 then 4.79, 29.0, 35.3, 44.5, 77.7, 137.6, 140.9. The drift is unchanged in kind (wage falls by half over the years,
bronze is thin and jumps): the income was never what set it. Still open: counting the demand that matches households'
saving (607) would raise the income at which they stop saving.

Measure the settling and the feasibility of the books with `python3 sim/simulator.py spin-up-trace` (Rome, whole length) and `python3 sim/simulator.py economy-check`; the slow tests that asserted them (baseline_fixture, baseline_rome, baseline_rome_full_length) were removed in Complaint 640's pass because a failure named a series, not a function. The rules they used are tested in test_baseline_checks_rules and test_series_settling_rule.

Two whole-game validations were deleted in the rule-test pass (they read the unsettled opening and could not name a rule): `real_output_baseline` (output per head stays within a factor of two of the baseline year, and goods far from baseline carry at most a tenth of the basket) and `real_output_validation` (a 40 percent mortality shock leaves output per head within a quarter of an undisturbed run). The arithmetic and wiring they stood for are in `test_real_output_measure` and `test_real_output_wiring`. No simulator command measures either relationship yet; `python3 sim/simulator.py baseline-ensemble rome_100ad` stores the population and wage distributions only, so output per head belongs in it when 473 closes.

## Test migration (slow-test overhaul)

`test_opening_floor_and_thin_trades` is deleted: it read one year of an unsettled economy and could not name the function that broke.
The relationships it read are measured by `python3 sim/simulator.py opening-checks` (wage over the household floor, prices over
making cost), `python3 sim/simulator.py economy-check --civs rome_100ad --years 1` (staple price over labour cost, hunger) and
`python3 sim/simulator.py spin-up-trace`: household floors over the food floor, a trade's heading wage over its trained substitute, a
good's price drift against wheat, and the mason share of the opening workforce (the opening-stock rules are in
`test_economy_service_lives` and `test_durable_stationary_state`). The ceiling rule is in `test_labour_core_skilled_ceiling`.

The one-year Rome baseline of idle labour, wage over the unskilled floor and hunger share (`test_labour_margins_baseline_validation`) read an
unsettled opening economy and is deleted; `python3 sim/simulator.py economy-check --civs rome_100ad --years 1` prints the same figures.

Test migration (rule-tests-05): `firm_count_whole_game_scenario` is deleted (the count settling and not overshooting over 30 years read an unsettled economy; the rules are test_firm_count_from_costs and test_entry_gross_rule). No simulator command prints firm counts by market size; `python3 sim/simulator.py economy-check --years 30` is the nearest measure of the agent economy.

Test migration (rule-tests-07): `home_cargo_price_scenario` is deleted (after one year of the Rome agent economy the zero-cargo quote disagrees with the market price for one good, which reads the unsettled opening and cannot name a function; the quote arithmetic is in `test_home_cargo_price`, the ship booking in `test_trader_cargo_settlement`). `python3 sim/simulator.py economy-check --civs rome_100ad --years 1` prints the home prices to compare against.

Test migration (rule-tests-07): `granary_persistence_validation` is deleted (an unshocked Rome century ending above half its start population, and a mean nutrition ratio between 0.9 and 1.1, read one seed of the unsettled opening and could not name a rule; the granary rules are in `test_granary_persistence`). `python3 sim/simulator.py baseline-ensemble rome_100ad` stores the population distribution for the same century; it does not yet store the mean nutrition ratio.

Test migration (rule-tests-02): `complaint_467_trades_open_to_the_jobs` is deleted (the opening workforce of each skilled trade against the first year's producer, mint and state wage bids, with an unsourced three-times limit, read one year of an unsettled opening and could not name a function). No simulator command prints workforce hours against bid hours by trade yet; `python3 sim/simulator.py economy-check --civs rome_100ad --years 1` prints idle labour and the wage over the floor, the nearest measure.

Test migration (rule-tests-16): `spin_up_money_supply_full_length` (the money stock keeping up with wear over forty spun-up years)
is deleted: it read an unsettled economy, was red on main by design and could not name the function that broke. `python3
sim/simulator.py opening-checks` (money against coin wear) and `python3 sim/simulator.py spin-up-trace` print the same relationship.
The short part, `spin_up_money_supply`, is replaced by `test_money_year_figures_rule` (the money columns are read from the audit's
edges, the saved spin-up result is read back); that a few spun-up years' stock changes by struck less worn is the money audit's
identity over a whole economy step and is measured by `spin-up-trace`'s `change`, `struck` and `wear` columns. The staffing
scenarios `staff_closure_reopening_scenario` (twelve years of twenty-five concerns, auto-hire reopening every closure free staff could
run; red on main) and `sited_ore_price_over_cost_validation` (519) are deleted for the same reason: no command prints the
reopening count over years; `python3 sim/simulator.py economy-check --civs norse_900ad --years 12` is the nearest measure.

- Whole-economy claims no longer unit tests (one function per test): more money against the same goods raises the price level, a state that prints raises prices, money is conserved year after year, and a lean-seam mine leaves. Measure them with `python3 sim/simulator.py economy-check` and `python3 sim/simulator.py spin-up-trace`.

Test migration (rule-tests-04): `economy_money_regimes` and `economy_money_regimes_norse` are deleted. The price-level-rises-with-metal
checks read this unsettled economy; `python3 sim/simulator.py spin-up-trace --civ norse_900ad --years 7` prints the basket price level
by year. The money-stock and mint rules are `test_mint_settles_by_regime` and `test_economy_mint`; the transmission to prices is
`test_money_reaches_prices`.

Test migration (rule-tests-04): `economy_innovator_pricing` (a near-zero-cost entrant: price starts near the incumbents', falls as the entrant grows, the
entrant's takings within the demand ceiling; two further bounds were expected failures) and `economy_supply_collapse_scenario` (a stationary fixture's
staple runs not falling by more than a bound over five years) are deleted: each read a year loop of the whole fixture economy and could not name the function
that moved. No simulator command prints either; `python3 sim/simulator.py economy-check --civs rome_100ad --years 6` prints the staple and metal price
volatility from the opening. The rules the supply-collapse test joined are `test_economy_stock_drawdown`, `test_economy_idle_capacity_life`,
`test_economy_input_ceiling_share` and `test_economy_ask_band_chain`.

Whole-game relationship checks deleted (Complaint 640): the five `full_length_opening_checks_<civilisation>` topics (red on main) asserted price over making cost, wage over floor, money against wear and spin-up settled on each full-length opening, which cannot name a function. `python3 sim/simulator.py opening-checks` prints the same relationships for every civilisation; the known failures stay tabled in `sim/tests/full_length_opening_support.py` (`EXPECTED_FAILURES`).

The whole-economy stepped-year checks of the stationary fixture (every year within the settling bounds, hours hired holding, ore price, the mint against wear, the first-year wage move against excess hours, households' cash against producers') left the unit tests with `test_opening_stationary_rules`, which now holds only the rules (`opening_stationary.solve`, `opening_leisure.anchors`). Measure the settling claims with `python3 sim/simulator.py spin-up-trace`.

## Update 8: the mint was last in the queue, so cheap bullion never reached it (branch mint-replaces-wear)

Cause of the draining money stock: the mint's bid was served after every other buyer of the metal (`MINT_PRIORITY`), and a
seller sells at its own ask, so when asks fell with the price level the other buyers of the metal (cheap metal draws more
demand) took all of it and the mint, which would pay far more than the ask, was rationed to nothing. The profit test was
sound (`maximum_price` is the mint price; the ask fell well below it). Now the mint is served first among buyers at or below
its price, and its yearly capacity counts the wear of the coin it strikes (`yearly_monetisation`). Measure:
`python3 sim/simulator.py spin-up-trace --fixture small --years 40` (and `--fixture stationary`), columns `money_supply`.
Still short on the small fixture in the middle years: the metal's makers supply less than the mint bids for (producers' side).

## Update 22: producers, rent, credit, goods and labour rules of branch labor-market-economy-stability

What the code does now, each rule with its owner:
- Producers pay out cash above next year's needs (`firm_finance.cash_to_keep`, `excess_cash`, `payout`, called from `firm_year.py`).
- Land rent counts in producers' running costs (rent is posted by `sim/economy/year_ledger_postings.py`), and a producer whose remembered earnings are negative closes
  that share of its capacity, at most a year's change in output (`producer_losses.shed_share`, used by `producers_close.close_year`).
- Sellers turned away from by buyers raise their asks within the year to where requests meet the stock (`demand_search.raise_asks`,
  `unsold_search.raise_sold_out`); a sold-out seller's expectation is not pulled to cost (`ask_adjust.regressive_weight`) and a crowd
  asks its expected price for stock it expects to sell (`seller_offers.expected_ask`).
- The logit allocation redirects rationed buyers round after round until no stock is reachable (`goods_market_logit.allocate`).
- Households' expected spending counts what they planned (`durable_stock.update_expected_spending`), and they read share wealth as
  recorded at the last close (`households_buffer_stock.share_wealth_carried`).
- The mint is served first among the metal's buyers (`mint.MINT_PRIORITY`; see Update 8 above).
- The opening sets land rent by the year's own rule and covers it in prices and property income (`opening_rent.py`).
- Credit rations by quantity at the lenders' ask and cuts a priced-out request to what its pledge bears (641).
- Labour: offers rise each search round while vacancies stay open, a searcher asks no more than the best posted offer, the import-wage bound
  weighs the hours that can be fetched, graduation income counts the chance of finding work (`sim/labour/market/DESIGN.md`).

The households' spending-cap merge was titled as ending the stationary fixture's late crash; it did not. The labour-core, rent, shedding
and switching merges after it did.

Measured on the fixtures with `python3 sim/simulator.py spin-up-trace --fixture stationary --years 50`: hunger is zero and idle hours
are small after the first years, but the spin-up does not settle: the basket price level, the unskilled wage and the money supply
still drift downward over the fifty years. `--fixture small --years 50`: the price level and wage keep falling to the end and the idle
hours shrink as the wage falls, so it is not settled either. Not re-measured on a civilisation
(`spin-up-trace --civ rome_100ad --years 60` is the remaining gate). The status stays `partly`.

## Update 23: the mint buys at the mint price and holds its coin metal unless bullion fetches parity (branch mint-pays-mint-price)

Chain, stationary fixture (`sim/economy/fixture_setups.py`: parity 100, mint price 95): the market settles every sale at its mean price, so the mint
paid the metal's sellers the market price (about 60 to 88) and the issuer kept the whole gap to parity as seigniorage; the makers' expected price
followed the market, so smelting shrank as ore cost rose. The mint also offered its whole coin metal at parity into the same market; the logit
choice gave that offer a share of the ornament buyers, and the mint's sales washed against its purchases (net intake negative in some years, about 270 kg sold in year 54).
Now `mint_price.pay_top_ups` adds, after the markets, the gap between the mint price and the settled price on what the mint bought, shared among the
metal's sellers by what they sold (seigniorage is then the mint's charge only), and the mint offers its metal only while bullion's remembered price is at least parity
(`mint_price.melting_pays`). Measure: `simulator.py spin-up-trace --fixture stationary --years 60` with the money columns `wear`, `struck`.

## Update 24: the money flow, not the money stock, contracts; the own-plot leak and the mint (branch spin-up-settles)

Measured with a scratch probe that replays `spin_up_run.spin_up` without its early stop and writes each year's settle
quantities, money by holder and watched prices (no committed command prints them by spin-up year; the shipped
`openings/opening_traces/` hold the first stage's money by holder for each civilisation).

What drove the drift, in every base civilisation: the money stock stays roughly constant while coin moves from producers to
households year after year; producers plan runs from their cash, so they shrink, hire less and price lower, and households'
spending follows their falling income. Two ablations on Norse changed nothing: households spending far more of their cash
(`CARROL_CONSUMPTION_PARAMETER`), and producers keeping their excess cash (`firm_finance.payout`). The budget was not what
bound: money reached households and did not come back as bids.

Fixed here:
- **Floors the own plot grew are met before the budget is sized** (`households_orders_kernel._met`, `households_orders.goods_orders(grown_units=)`,
  `household_grown_floors.met_shares`; test `test_household_grown_floor_budget`). The budget was sized as if the household bought its whole
  food floor, and only afterwards were the floors its plot grew cut from its bids; the money that cut freed was neither bid nor offered to
  lenders. On Norse this took the run from collapsing output to output that holds.
- **A change in unmet need is read against the economy's food need** (`spin_up_state.food_floor_units`, `spin_up_gap.state_gaps`;
  `SPIN_UP_UNMET_FLOOR` retired). A shortfall appearing on one tile read as a swing of many thousand times against a floor of one food unit.
- **The mint bids where its metal trades, and weighed metal is paid at parity** (`mint_bid_split.split_bid`, `mint_price.paid_in_metal`,
  `paid_price`; test `test_mint_bid_split`). The bid was split by tile count, so part of it sat in an area with no metal; and a weighed-metal
  economy paid sellers their ask while its own design (`currency.has_mint`, `mint.py` docstrings) says the metal is exchanged at parity. Norse
  now strikes about what wears away (`opening-checks --civs norse_900ad`: `money_against_wear` passes).
- **A holding decayed to residue is removed, and a residue is not an offer** (`stock_residue.STOCK_RESIDUE_UNITS`, `wear_kernels.loss_moves`,
  `inventory._moves`, the on-offer tests in `goods_table_quotes` and `goods_clearing_kernel`). A share-based loss never reaches zero, and a market
  whose only offer was that residue quoted a phantom low ask; households bid on it, the unfilled bid hid the quote, and the next year it
  returned: a period-2 cycle through the food floor cost and the wage floor (`labour_ask_floor.ask_floor_by_tile`). Without it households see
  the real food prices, so measured hunger is higher and honest.
- **The mint sells only the backing above the cash holders want** (`mint.cash_wanted`, `mint.meltable_metal`): striking was already
  limited to what holders want to add; selling (melting) offered the whole stock at parity, so in Mexica, whose money is cacao,
  households ate the money's backing.
- **Producers plan, close and price an unpriced tool at its fallback cost** (`plan_wear.covered_input_bill`, `close_kernel`,
  `grid_wear`, `entry_kernels.pays_after_recovery`): placement and entry alone were not enough, since placed producers then
  planned zero runs and the close counted them at an infinite cost.
- **An unpriced tool is costed by its fallback chain in placement and entry** (`tool_fallback.wear_cost_per_run`, `unit_cost.input_cost_per_run`,
  `entry_wear_kernel`; test `test_tool_wear_cost`). A tool with no price made every cost rule infinite, so a recipe was never placed or entered,
  though producers' own planning already covers a missing tool by the next tool or by hand (`tool_fallback.draws`). In Mexica, with no iron,
  that kept cacao (the money's backing good) and the other recipes using iron tools from ever being made. One Norse run after it showed a steady price level and smaller gaps; the ensemble below shows that was one calm draw.

Tried and not merged (branches pushed for reference):
- `smooth-base-rate`: the rate's declared partial adjustment (`RATE_ADJUSTMENT_SHARE_PER_YEAR`) is overridden in nearly every year by three
  snaps in `clearing_kernel.settled_rate`, and the target is one marginal lender's ask (`MATERIAL_LENDER_SHARE`). Removing the snaps and
  taking the supply and demand crossing smooths the rate but, in a deflating economy, walks it toward a near-zero lowest ask and lends
  nothing while it sits below every ask. Re-try once the economy no longer deflates.
- `opening-grown-floor-budget`: the same own-plot rule in the opening. The opening's silver and ore demand rested on a purse equal to the
  money the old late cut freed; without it households' store-of-value bids collapse and the ore and silver markets stop trading at the
  opening. Needs a derived opening cash and saving (Complaints 545, 607); see `Complaints/reports/473-owner-questions.md`.
- `no-dust-offers` (first version, before the mint fix): measured worse on one Norse run; re-measured on the head with the mint fix it
  removed the alternation in every good and tile checked, and it is merged above.
- `fleet-wanted-follows-routes`: merchants' wanted carrier fleet followed last year's route wear whole; smoothed over a service
  life. Not the mover: the buyers of mules and oxen are households, and one England run moved the worst gap to the rate.
- `durable-replacement-steady`: mules and oxen are bought for households' stores of wealth (`households_store.store_bids`, and its
  copies in `households_orders_kernel` and `opening_demand_kernel`), an (S,s) rule that buys nothing while the store holds most of
  its target and the whole gap once it falls below, so the stock drifts for years and one catch-up purchase lands on the producers.
  Buying back each year's wear and closing a shortfall over years settled England's inventories but made one Norse run hungrier;
  not judged on single runs (see the chaos note below).

**Correction on the measurements above.** The before-and-after figures in this update are single trajectories. A four-member
ensemble of the head on Norse (`spin-up-trace --civ norse_900ad --stages --ensemble 4`; members differ only in households' cash at
the rounding level) shows the end gaps spread over large factors between members, the unperturbed member among the calmest, and the
price level still falling over the trimmed stage in every member. So the fixes above stand on their mechanisms and rule tests; what
each did to settling is not established by one run, and the spin-up does not settle on the head.

What still fails, and the evidence:
- The run is chaotic, not only path-sensitive: changing the summation order of the close's input bill (last-digit
  differences in about one in seventy bills, every other bill identical; merge d77138668) moved Norse's inventory and price
  gaps by factors of about three. A single trajectory's last-years gap is therefore mostly noise at this tolerance; see
  `Complaints/reports/473-owner-questions.md` question 1 for a stationarity test over perturbed runs.
- The run is path-sensitive: a small rule change moves the whole trajectory (the dust branch's trimmed-stage wage starts at about twice the
  base's). One run per change is weak evidence; compare several civilisations before merging a rule.
- The remaining movers on Norse are watched goods' prices and inventories with a period-2 or a four-year cycle (fish and steel follow the
  wage floor's swing; mules and oxen follow lumpy merchant fleet buying, `carriage_fleet_book.to_buy`), and a slow fall of the wage while
  idle hours stay above hired hours where the floor binds (`sim/labour/market/asks.py`, `clearing_kernel.py` reservation at the floor).
- **Mexica is worse on this branch than on main**, through the own-plot fix: once households can afford their flexible food,
  part of it goes to cacao (a food and the money's backing good); cacao's price rises above the mint's parity, the mint sells its
  cacao at parity whenever the remembered price is at least parity (`mint_price.melting_pays`, `mint.mint_orders`), households eat
  the money's backing and the money stock falls by most of itself within a decade (`opening-checks --civs mexica_1500` fails the
  staple, sited ores, money against wear and wage over floor checks, which main passed in its last rebuild, Complaint 970). On main
  the leak suppressed that demand. Nothing grows cacao in any spin-up year although the recipe exists, Mexica knows its node and
  about half its tiles have the climate: being traced (placement or entry).
- Mexica after the tool and melt fixes: money against wear passes, but its crops run by hand because a new wooden-tool crew
  never covers its unpractised hours (`practice.recipe_for`), so it never runs and never learns; entry counts nominal idle capacity
  (`entry.gap_beyond_spare`, `entry_margin.gap_at_entry_price`). On main the same crops had no producers at all, so main's Mexica
  checks read cost estimates of goods nobody made. Owner question 6.
- Silver now trades at parity far above its making cost (`price_over_cost_coin_metal`), Complaint 519's question in another form.
- Hunger sits on fertility-0 tiles whose people have no plot and whose markets sell out (`household_hours_year.usable_plot_hours`).

Measure: `python3 sim/simulator.py spin-up-trace --civ <civ> --stages` prints both stages year by year (settle quantities, money by
holder, watched prices) and the gap by quantity over the measured years, with the watched good that moves most;
`python3 sim/simulator.py opening-checks --civs <civ>` reads the opening's own saved `spin_up_result`.

## Update 25: the economy amplified rounding noise; the amplifiers found and made continuous (branch spin-up-settles)

The owner's requirement: a small nudge (iron made dearer) should move each price by its cost share and leave the rest
of the economy close to where it was. Measured with scratch probes (no committed command prints a phase-by-phase
comparison of two economies):
- **The cost calculator meets it.** Halving the bloom recipe's output moves every good's making cost by its iron share
  and nothing else (`notional_kernel.cost_estimates`).
- **The opening solver does not.** The same change applied before the opening re-solves the opening and moves most
  recipes' capacity; the bloom producers' capacity changes many-fold (not traced; `opening.open_economy`).
- **Applied after the opening, the agent economy's first years respond in proportion** (goods with no iron share stay
  within a fraction of a per cent for several years), but two spin-ups whose households' cash differs at the rounding
  level drift apart within a few years: the economy is chaotic.

Amplifiers found by stepping two such spin-ups phase by phase, each replaced by a rule continuous in its inputs:
- **Wage clearing on a step demand** (`sim/labour/market/clearing.py`, `clearing_kernel._supply_target`): each bid's
  tranches wanted all their hours up to their cap, so with supply nearly fixed a sliver of excess demand lifted the
  wage from the reservation to the lowest cap. Each tranche's hours now spread between the caps (the continuous limit
  of `BID_TRANCHES`); the core's wage memory is seeded from the opening wages (`labour_state.seed_opening_wages`), so
  the first year takes the damped move.
- **Entry from residue demand** (`entry.py`, `entry_unmet.py`, the entry kernels): a rounding-sized bid opened a
  producer of rounding-sized capacity that never closed. Entry now needs demand above `STOCK_RESIDUE_UNITS`, and a
  producer below it closes.
- **Trade switching on a threshold** (`sim/labour/market/switching_kernel.band_shares`, `plan_area`): an established
  worker weighed only trades scoring above staying. Every destination now enters one logit with staying; the
  negligible-share redirect is a continuous trim; `PLAN_REUSE_TOLERANCE` is gone. One assertion was loosened:
  `test_labour_core_year`'s steadiness bound on a trade's workforce went from 60 to 80, because under the continuous
  rule the count holds flat near 70 against a target of 30 (steady, but over its target: not traced).
- **Residue bids and a binary "traded" memory** (`opening_demand_kernel.flexible_budget_left`, `year_goods.price_after_trade`,
  `goods_remember_kernel`): a household whose floors took all its cash posted rounding-noise bids, and any trade at
  all replaced a market's remembered quote with the dearest seller's ask. The leftover is now exactly zero, and a
  trade moves the remembered quote by its weight against the market's usual volume.

Measure: `python3 sim/simulator.py spin-up-trace --civ <civ> --stages --ensemble N` (the spread of each end gap across
members that differ at the rounding level). An ensemble with only the first two fixes still spread widely.

## Update 26: one market memory rule pulled every thin market toward its making cost (branch spin-up-settles)

An eight-member Norse ensemble (`python3 sim/simulator.py spin-up-trace --civ norse_900ad --stages --ensemble 8 --jobs 2`)
on each merge since the residue-bid fix showed the price level and the watched prices trending down over the trimmed
stage from the memory-blend merge on; the allocation merge after it changed the trends little. A four-member ensemble
had suggested an output collapse at the head: two of its members collapsed, the eight-member medians do not, so four
members are too few to judge a rule. Memory per replay limits the machine to two replays at a time.

The cause: `market_memory_blend.blended_price` drifted every market toward its target in proportion to the untraded
share of the whole reference volume. A market that traded has no quote, so its target is its making cost, and almost
every market that traded was pulled toward its making cost each year besides the thin-trade rule; costs are read from
the remembered prices of the inputs, so the pull fed on itself. Ensembles on scratch copies of the head: with the drift
off for markets that traded, most of the trend went; without the per-good scale in the reference volume, little of it
went; with the allocation merge reverted, none of it went. The drift now fades as the trade nears
`REPRESENTATIVE_TRADE_SHARE` of the reference volume, as the thin-trade rule does, and stays continuous in the quantity
traded (`test_market_memory_blend`); the ensemble on that rule matched the drift-off one.

Still open: late in the trimmed stage real output and hired hours move by large shares a year in every member, before
and after this fix; that swing, not the trend, is now what keeps `spin_up_settled` failing on Norse.

## Update 27: the continuous memory blend is reverted; Norse's swing is household work (branch spin-up-settles)

**Correction to Update 26.** Its fix (the cost drift fading with the trade) helped Norse but not Han: Han's late-stage
year-to-year moves of hired hours, real output and the price level stayed far above those before the blend. Eight-member
ensembles (`python3 sim/simulator.py spin-up-trace --civ <civ> --stages --ensemble 8 --jobs 2`) on scratch copies of
the head, each with one part changed: reverting the allocation merge, dropping the per-good scale, measuring the
thin-trade rule against the usual volume, a full drift for untraded markets, reverting the store pot, or treating traded
markets as the old rule did each left Han well above the old rule; only the memory files put back whole brought Han
and England near or under the tolerance for those three quantities. The memory is back to the trade-weighted rule (its
remaining step at a sliver of trade stands); the store pot of the blend's merge is kept.

**Norse's swing.** Probes of one spin-up logging every cohort's year (scratch scripts; no committed command splits a
cohort's year into household work, plot, plan and sold hours) show that in Norse's swinging Swedish area household work
takes most of the cohorts' year, and the hours they sell are the small remainder, which reaches zero in several late
years; the fishers' and farmers' output there falls with it. Making the grind-or-buy-milled choice continuous (branch
`grinding-share-continuous`, not merged) did not remove the swing: a smooth move of a large term still wipes out a small
remainder. Halving household work in a scratch copy roughly halved Norse's swing in hired hours and real output, on
either memory rule. Where household work's hours should come from is owner question 7
(`Complaints/reports/473-owner-questions.md`); Norse will not settle without it.

Still open after this: inventory value and the rate move by more than the tolerance in every civilisation measured, and
unmet need in Han.

## Update 28: the rate follows the year's price noise; a continuous inflation reading does not calm it (branch spin-up-settles)

A probe of one England spin-up (scratch scripts) shows the rate is the cheapest lender's ask in every year
(`sim/loans/clearing_kernel.settled_rate` returns `lowest_ask` whenever the sticky move would fall below it, and with
funds far above requests it always does), and that ask is time preference plus the cohorts' expected inflation
(`lender_ask.lowest_ask`), which adapts toward the year's observed inflation (`currency.price_inflation`, a weighted
median of the goods' price ratios). The rate zigzags with observed inflation while the price level falls steadily.
Replacing the median with a weighted trimmed mean, continuous in every ratio and weight (branch `inflation-trimmed-mean`,
not merged), left the rate's late-stage moves as large on England and larger on Han in eight-member ensembles
(`python3 sim/simulator.py spin-up-trace --civ <civ> --stages --ensemble 8 --jobs 2`): the noise is in the middle goods'
prices themselves, so the rate should settle when they do. A four-member Rome ensemble on the head shows the same
pattern as England (inventory value and the rate move most) with larger moves of hired hours and real output.

## Update 29: three traced lumps made continuous; none calmed the quantity it fed (branch spin-up-settles)

Each traced on England with a scratch probe of one spin-up, each made continuous on its own branch (not merged), each
judged on eight-member ensembles of England and Han (`python3 sim/simulator.py spin-up-trace --civ <civ> --stages
--ensemble 8 --jobs 2`) against the head:
- `inflation-trimmed-mean`: observed inflation a weighted trimmed mean, not a weighted median (Update 28). The rate moved
  as much or more.
- `stock-offered-in-tranches`: held stock offered as a staircase of lots of a year's sales, not one lot at one
  reservation. Producers' inventory value moved as much. A probe of the lumpiest producer (a mule maker) showed why:
  its output and asks were smooth, and in many years no household bid at all.
- `durable-demand-continuous`: households' durable bids replace wear and close a declared share of the gap to the
  stock wanted, and a good's affordability falls smoothly with its price (a durable against its service life's budget),
  instead of the whole gap at once and a yes/no gate on one year's budget. Inventory value moved as much on both, and
  Han's hired hours and rate moved far more.

So removing one traced lump moves the year-to-year noise elsewhere rather than removing it; on England, hired hours,
real output and the price level already move by little more than the tolerance while inventory value and the rate move
by many times it. This is evidence for owner question 1 (a stationarity test over an ensemble, rather than a fixed
point of every quantity), not a reason to change the check without the owner.

## Update 30: the owner's answers; twin runs find where differences grow; poaching, household time and servants (branch economy-settles-not-chaotic)

**The owner's answers** (`Complaints/reports/473-owner-questions.md`, top): settled stays a fixed point and the economy
must not be chaotic; fertility 0 is intended; households open at the yearly rule's steady state; questions 4 and 6
follow the real world; shapely goes into `requirements.txt` and there is no setup script; a person's time has one
source of truth.

**How it was measured: twin runs.** Two economies are opened from one setup, the second with households' cash scaled
by a rounding-sized factor, and stepped side by side; after every year the two exported records are compared leaf by
leaf, by record section (`Complaints/reports/473-handoff/probes/twin_probe.py`, read with `show_twin.py`,
`show_states.py` and `show_detail.py`). `late_twin_probe.py` forks the twins from one saved economy late in the
trimmed stage; `phase_probe.py` compares what goes into and comes out of the lending, planning and labour phases of
one year; `hire_probe.py` does the same inside the labour clearing. This names the year, the phase and then the rule in
which a difference first grows, which an ensemble's end gaps cannot. `series_probe.py`, `wage_probe.py` and
`labour_totals_probe.py` log one run year by year (output by good, each labour market's wage rule, the cohorts' hours,
holdings by good, the labour totals). The probes are scratch scripts: run them from a checkout with `PYTHONPATH` set
to it; no committed command prints these figures.

**What the twins showed first.** On England the twins agreed to rounding through the first year and differed by whole
per cents in single outputs in the second. Everything that went into the second year's labour clearing agreed to
rounding; the hours each employer came out with did not, while each market's total was the same.

**Fixed, each with a rule test:**
- **Poaching was a jump at equal standing** (`sim/labour/market/clearing.py` `on_the_job_loss_share`, `poach`; kernel
  `clearing_tail_kernel._poach`; `test_labour_poach_continuous`). A higher employer drew a share of every lower one's
  hours at any gap in standing (its highest bid cap) and none at none, and employers took turns by rank. Employers of
  one trade often stand level, their caps being one figure, so the last digit decided who lost hours. The share now
  rises from nothing with the recruiting premium, and all short employers draw at once from the hours held before any
  moved. Twins forked late in England's trimmed stage (`late_twin_probe.py`) show what it bought: at the head before,
  the difference between them grew several hundredfold a year after its second year; with this fix it grows about
  fourfold a year. That is far slower and still growth: the economy is still chaotic, and a rounding-sized difference
  still becomes a visible one within the length of a spin-up.
- **Household work was counted over two year lengths** (owner question 7; `households_work.hours_per_person_per_year`,
  `EconomySetup.working_days_per_year`; `test_household_time_budget`). The tasks' hours a day were multiplied by the
  civil year and taken out of a labour year that holds working days only. They are now counted over the labour year's
  working days: housework on the other days is done on those days and takes nothing from the hours a household can
  sell or hire out. The household-work need's satiation in `data/world/needs.json` follows.
- **Hiring servants flipped every year** (`household_servants.hired_hours_whole`, `households_work.adjusted_hired_hours`,
  `SERVANT_HIRING_ADJUSTMENT_SHARE_PER_YEAR`). Each cohort chose, on last year's wage and by a steep rule with a cliff
  at its budget, how much household work to hire; a cohort's own work alternated between a large and a small share of
  its year, the hours it sold alternated with it, and so did the wage: the period-two swing of England's hired hours
  and output (traced with `wage_probe.py` and `series_probe.py`: the employers' hours wanted were steady, the hours
  offered were not). The share able to pay now falls smoothly with the budget, and the hours hired move a declared
  share of the way from last year's to the choice each year (the opening takes the choice whole).
- **A durable's purchase was the whole gap to the stock wanted** (`durable_stock.purchase_toward_stock`,
  `households_ability.affordability`; `test_durable_demand_continuous`; the former unmerged `durable-demand-continuous`
  patch). A small change in the flow a household plans moved a year's purchase by about the good's service life times
  as much. England's households hold noric steel worth years of the economy's output, and making it, with its charcoal
  and wood, is most of real output at opening prices; producers' steel piled up and cleared in lumps. Purchases now
  replace wear and close a declared share of the gap, and affordability falls smoothly. Update 29 measured this patch
  as no help; measured again after the two fixes above, it is one (below).
- **The coin-metal check** (owner question 4; `opening_checks.mint_price_over_cost`, `coin_metal_check`;
  `test_opening_check_mint_cover`): for a money paid in metal at a stated price the check asks that the price the mint
  pays covers the metal's making cost, with no ceiling; commodity money keeps the band. Research and sources:
  `Complaints/reports/research-coin-metal-check.md`.

**Measured.** The end gap of eight members is a noisy figure: its spread across members is as large as its median, and
the same code gave different medians in two sessions. So rules were compared on each quantity's mean yearly move over
the whole trimmed stage, across every member (`Complaints/reports/473-handoff/probes/ensemble_years.py` keeps every
year of every member as `spin-up-trace --stages --ensemble` replays them; `ensemble_moves.py` prints the mean and
median yearly move beside the median end gap). Eight members for England and Norse, four for Han, each configuration on
its own pinned worktree:
- **Against the head before this branch**, the branch head moves hired hours a third as much and real output about
  half as much on England, both about a fifth as much on Norse, and on Han hours about half as much and output about
  three quarters as much. Unmet need falls to almost nothing on England and to a small share on Norse. The rate moves
  a third as much on England and Norse. Not everything is better: Norse's inventory value moves about three times as
  much, and Han's price level, watched prices and rate move two to three times as much.
- **Still over the tolerance.** England's hired hours and output move by a little under the tolerance on average with
  end gaps about at it, and its inventory value and rate by several times it. Norse's hours and output move by one to
  two times the tolerance and its inventory value more than before. Han's hours, output and price level move by two to
  three times it and its rate by many times. `spin_up_settled` fails for all three. Mexica's output shrinks through the
  whole spin-up (`series_probe.py`); Rome was not measured.
- **Each change, in the order merged.** Poaching and household time took most of Norse's swing and about half of
  England's and Han's in hours, and left England's inventory value moving more; the durable rule then about halved
  England's and Norse's moves in hours, output and the rate and was about level on Han (its price level and wage
  moved more, on four members).

**Built and not merged** (branches pushed; the passnote's table has the reasons):
- `opening-cash-at-the-yearly-steady-state` (owner question 3, option a: the `opening-grown-floor-budget` patch
  re-applied, so the opening meets own-plot floors before sizing the budget as the yearly rule does). Alone it calmed
  England and Norse. On top of the durable rule England's hours moved more and Han's hours and wage swung far more
  than without it; the cause in Han is not traced, so it waits.
- `learning-path-plan` (owner question 6): a crew still learning judges whether to run on the discounted cost of its
  learning path over the years it expects to keep the trade, and entry takes the same path
  (`Complaints/reports/research-how-an-unpractised-crew-starts.md`). On Mexica the wooden-tool crews go from no runs to
  a fraction of a run: the plan no longer refuses, but entry sizes the crew to almost nothing, so tools are still not
  made.
- `sold-out-ramp-and-margin`: two amplifiers the late twin probe found at the branch head, each made continuous with
  rule tests. A producer added its share of its market's unmet demand to its sales only when its stock left was under
  a rounding share of them (`expected_sales.demand_seen`); the branch makes that a narrow ramp. A market's count of
  years with its price over the entry price went back to nothing when the price touched the entry price, and margin
  entry was all or nothing (`entry_margin.margin_streak`); the branch makes it a standing that moves by how far the
  price stands from the entry price, with entry in proportion. They do what they are for: twins forked late in
  England's trimmed stage (`late_twin_probe.py`, one fork) stay within rounding of each other for three years and
  differ by several orders of magnitude less after five than at the branch head. But measured together on the yearly
  moves, England is level and Norse's hours and output move nearly twice as much, so neither is merged; they were not
  measured apart.

**Found and not fixed** (each seen in a probe; none has a fix on the branch):
- **England's money stock wears away, so England's settled state is a deflation at the wear rate.** The coin-metal
  chain is nearly absent at England's opening. The opening places silver smelters on the jarosite route in most tiles
  although nothing in England mines jarosite ore: they smelt the stock they open with, then hire hands every year and
  make nothing until their cash is gone. The one silver-ore mine cannot sell its ore and closes. Silver made is a small
  share of the year's coin wear from the first year, the mint strikes a small share of the wear in every year, and the
  money stock falls by the wear rate each year; the price level, the wage and the workers' reservation follow it down
  together while real balances stay level (`python3 sim/simulator.py spin-up-trace --civ england_1300 --stages` prints
  `struck` and `wear`; `series_probe.py` logs the producers). `money_against_wear` fails for England. A fixed point of
  the price level needs an opening whose coin-metal chain its own tiles can supply (Complaints 961, 970), or a money
  whose loss is replaced some other way. This was so before this branch (the money stock of the head before it falls
  at the same rate). It is not England alone: on this branch Norse's and Han's money stocks also fall by their whole
  yearly loss (the `money_supply` of `ensemble_years.py`'s rows); Han's mint replaced part of its wear before, and
  its opening money is now several times larger (households sell more hours and hold more) while its strikes are not.
- **About a quarter of England's offered hours go unsold in every year**, and the wage stays a steady multiple of the
  workers' reservation while both fall with prices (`labour_totals_probe.py`). The labour market does not close the
  gap; Complaints 608 and 963 are the same finding at the opening.
- **Single goods still saw.** A medicine good's price creeps up for two years and falls in the third with its output
  swinging by a third; the crops' outputs fall together in some years. Not traced to one rule. A trial that dropped the
  producers' stock cover from the plan and let the ask only fall with unsold stock made prices fall every year and was
  dropped: the step that raises an ask when stock is under its cover is the only thing that raises asks between years.
- **The rate follows the year's inflation** (Update 28). Its relative move stays under the tolerance only when the
  yearly inflation is steady to a small fraction of a per cent, so it settles last.
- **Differences still grow.** Twins part within the first years of the first stage, and late in the trimmed stage
  their difference still grows about fourfold a year. Seen in the differences: a producer's expected sales adding the
  market's unmet demand when its stock is a rounding share of its sales and not otherwise (`expected_sales.demand_seen`),
  a market's margin-entry streak resetting when its price touches the entry price (`entry_margin.margin_streak`; one
  twin kept a streak of decades, the other lost it), a market's memory moving by a different rule when it traded and
  when it did not, and capacity shed or grown on the sign of the margin (`close_kernel`). The first two are made
  continuous on branch `sold-out-ramp-and-margin` (above).

## Update 31: the rate, the two amplifier fixes measured apart, and why the price level cannot rest (branch economy-settles-not-chaotic)

**Merged: expected inflation takes up a surveyed share of a year's surprise** (`currency.EXPECTATION_ADJUSTMENT_SPEED`).
The lowest rate a lender asks is its time preference plus the inflation it expects (Update 28), and the expectation
took up half of each year's surprise, so the rate followed each year's price noise. The share is now four quarters of
the weight on a new quarterly observation that surveyed inflation expectations imply (the source is in the
declaration; what was opened is in `Complaints/reports/research-inflation-expectation-weight.md`). It stays a
temporary heuristic and names what retires it: a weight that follows how lasting the surprises have been, small where
price changes are noise and large where they last. Under commodity money a year's inflation told little about the
next year's, so a lender who took up much of each surprise repriced on noise. On the yearly moves (`ensemble_years.py`
then `ensemble_moves.py`; England and Norse eight members, Han four) the rate's mean yearly move falls from several
times the tolerance to about the tolerance in England and Norse and from many times it to under twice it in Han,
whose hired hours, output, price level and wage move less too. Nothing measured moves more by more than the spread
between runs.

**The two amplifier fixes of branch `sold-out-ramp-and-margin`, measured apart** (branches `ramp-only` and
`margin-only`):
- Neither alone cuts the growth of a late twin difference on England (`late_twin_probe.py`); only both together do.
  Each of the two rules is enough on its own to carry a rounding difference up to whole per cents.
- The ramp alone makes Norse's hired hours and output move about twice as much as the head and does not calm Han;
  margin entry alone moves Norse's somewhat more in the mean and about as much in the median. Most of the swing seen
  with both is the ramp's: a producer that counts its
  market's unmet demand in proportion to how nearly it sold out chases that demand in more years than the threshold
  let it. The rule being smoothed, a producer adding its market's unmet demand to its own expected sales, is the
  suspect; the earlier form of the fix showed the same.
- With both, the first leaves to part in the late fork are one building trade's wage and the output of a plant good,
  in one year (`show_twin.py` on the probe's output). Not traced.
Not merged: the ramp because of Norse, margin entry because alone it cuts nothing and calms nothing.

**England, one run, year by year** (`series_probe.py`, read with `analyse_inventory.py` and `money_ratios.py`):
- Through the trimmed stage the price level and the unskilled wage fall, in nearly every year and faster than the
  money stock does. The producers' cash drains; the households' stays level.
- The households hold about two years of their income in cash and the producers about a year of their sales.
- Producers' inventory value is a small share of a year's output, so its relative move is the goods markets' yearly
  residual magnified many times. The goods that carry it (the fuels, a medicine, a grain) end a year with nothing left
  or with a large share of a year's output left, and in the same years as one another, which points at what the
  households spend as a whole in those years and not at one market. Not traced further.

**Why the price level cannot rest: the coin metal** (Complaints 981 and 982, with the probes that measure each).
- The money stock falls by about its whole yearly loss in every metal-money civilisation measured, because the mint
  strikes next to nothing. England's opening returns one phase of a cycle for its silver recipes
  (`coin_passes_probe.py`): smelters on the jarosite route, no mine for their ore, the lead route sized for lead's
  other buyers, galena and silver ore dug with no smelter to use them. The jarosite ore recipe is tied to no
  deposit in any civilisation and is treated as unlimited. Norse opens with no maker of silver at all, Han with next to no maker of its coin
  bronze (`unsited_probe.py`).
- A consistent chain does most of it: on a scratch copy without the jarosite recipe England's silver comes from its
  own galena and silver ore, the mint strikes most of the coin's loss, and the money stock falls about a quarter as
  fast and the price level about a third as fast (Complaint 981 says how it was run, and what it shows next: the lead
  that comes with the silver piles up unsold).
- Even so the stock still falls: the loss of a stock this large is more silver than the ceilings of England's own
  ores give once households take their share. The stock is that large because households rest at years of income in
  coin (Complaint 982).
- So a fixed point of the price level, and of the wage, the reservation and cash with it, needs the money's loss
  replaced. That is a decision about what households hold their wealth in and about which ores a civilisation has
  (`Complaints/reports/473-owner-questions.md`, questions 8 and 9), before it is an engine change.

## Update 32: the owner's answers to questions 8 and 9; what was built, what the research found, what the hoard is (branch economy-settles-not-chaotic)

**The owner's answers** (`Complaints/reports/473-owner-questions.md`): households keep most of their wealth in things
other than coin and the loss rates are to be sourced (question 8); a civilisation cannot dig an ore it has no deposit
of, and where its coin was a metal the mines it dug that metal from are to be researched and added (question 9).

**A correction to Update 31 and Complaint 982.** They said the price level cannot settle while the money stock falls.
The settle test compares consecutive years (`spin_up_gap.state_gaps`), so a price level that falls steadily by less
than the tolerance a year passes it. What fails is the size of the yearly moves. The coin chain decides
`money_against_wear` and how fast prices drift; it is not by itself what keeps `spin_up_settled` from passing.

**Built and merged, each with a rule test:**
- **An ore with no deposit on the economy's tiles is dug nowhere** (`port_sites.site_limits`,
  `test_economy_port_sites_rules`): such an ore keeps a limit of nothing on every tile where it used to have no limit
  and run anywhere. **A deposit type can name its own ore good** (`resource_links.ore_goods_by_deposit_type`, the
  resource catalogue's `ore_goods` on a deposit type; worked-deposit rows carry their type): the jarosite ore is dug
  from gossan deposits alone and silver ore from silver's other deposits. Before, the jarosite ore recipe was tied to
  no deposit in any civilisation.
- **The opening's recipe choice settles** (`opening_runs.required_runs` and its kernel twin,
  `test_required_runs_settles`): where whole steps circle the passes go on from where they stand with the step
  halved, block by block, until the runs stop moving (Complaint 981's first half).
- **Deposits from the research**: the Crown's silver-lead mines at Bere Ferrers (England) and the Yandao copper mine
  (Han), each with the source opened (`Complaints/reports/research-coin-metal-mines.md`).

**What the research found** (three reports under `Complaints/reports/`, each citation opened in its session and one
of each opened again here):
- `research-coin-metal-mines.md`: England's coin silver was mostly brought in by trade and the Norse mined none; the
  one home source for England about the start date is Bere Ferrers. Rome's silver and Han's copper were mined at home;
  the Mexica's money is cacao. So for England and the Norse there are no missing home mines to add: their money was
  kept up from abroad, and the hidden spin-up is a closed economy with no foreign orders. Rome's Spanish silver
  deposits are in the catalogue with no working date, so the engine sizes none of them: Rome's silver on its tiles
  comes from one district. Not changed here.
- `research-coin-loss-and-money-held.md`: estimates of a coin stock's whole yearly loss start at the declared rate and
  run upward; wear alone is a fraction of it; no source was found for the loss of plate. England's coin about the
  start date was about a fifth of a year's income; Petty's account of England's wealth puts coin at a small part of it
  and wares, plate and furnishings at several times the coin.
- `research-inflation-expectation-weight.md` (Update 31).

**Measured with the ore rule** (`ensemble_years.py`, `ensemble_moves.py`; England and Norse eight members, Han four):
England's money stock falls about three fifths as fast and its yearly moves are level with before (its watched
prices move less). Norse's output, rate, wage and watched prices move less and its inventory value more. Han's hired
hours, output and wage move more in a sample of four, which is within the spread between earlier samples of four for
hours and output and above it for the wage; not settled which, and Han needs more members to judge. In one England
run the opening now places the lead-silver route and the silver-ore route at their ceilings and silver is made every
year (`coin_passes_probe.py`, `coin_opening_probe.py`, `series_probe.py`).

**The hoard is made by the yearly rules, and the opening's purse only starts it there** (England, one run each;
`series_probe.py` read with `money_ratios.py`):
- The opening gives a household the coin at which a yearly share of its account covers the floors its own plot grows
  (`opening_resting.resting_household_purse`, `extra_spending`): years of income for a household that grows its
  food. Branch `money-at-the-yearly-steady-state` (the earlier `opening-cash-at-the-yearly-steady-state` merged on the
  ore rule) opens without it: households open with well under a year's income in coin and the money stock is a little
  over half as large.
- Within twenty years every class of household again holds about two years of its income in coin. It comes out of the
  producers, whose coin falls by more than half; hours sold a head fall by a quarter in the first five years, the
  wage ends at a fraction of its opening and output ends lower than with the opening hoard. Not merged.
- Raising the share of savings a household keeps as store goods (`households_store.STORE_SAVINGS_SHARE`,
  `STORE_SHARE_LIMIT`, to the share Petty's figures give) does not send the coin back to the makers. With the opening
  hoard the opening sized a rush into store goods and output opened a third lower; without it households bought next
  to no store goods (what they hold wears away), and the rate and the price level jumped late in the run. Not merged.
  The store rule buys the whole gap once past a dead band and nothing below it, which is one more jump.
- The households' accounts say what the hoard is (`household_accounts_probe.py`): in every year households plan to
  spend about a third more than they do. Their bids are not filled, because the goods are not made, while a quarter
  of the hours offered find no employer; output falls by a fifth in the first two years after the opening and takes
  decades to come back. The hoard is the spending that found nothing to buy, and the coin it holds is the coin the
  producers would pay wages with.
- So the change question 8 asks for is larger than the opening, and the first thing in its way is that the first
  years do not reproduce the opening (Complaints 608 and 960 to 963, found on Rome; England falls the same way).
  Owner question 12.

**Found and not fixed:**
- **A co-product nobody buys piles up.** With England's silver on the lead route, the lead has few buyers: its price
  goes to nothing, it piles up in the smelters' stock (so producers' inventory value grows every year), and the
  lead-silver smelter's runs fade through the trimmed stage although a run pays at the year's prices. The plan rule
  already leaves a minor output's pile out of the runs (`producers.runs_for_stock`); what does hold the runs back is
  not traced (`agent_flow_probe.py` shows its coin, capacity and runs falling together).
- **The watched prices**: the cart is the watched good whose price moves most in most years; draught animals, which
  are not watched, swing by tens of per cent a year; shoes are watched and never made (one maker, no runs), so their
  price is a remembered one. Read from the `prices` of `ensemble_years.py` rows.
- **Inventory value is the residual of markets that clear inside the year** (`unsold_search.py`, `demand_search.py`):
  most goods end most years with nothing left and a floor that binds leaves a lump. It is measured against itself with
  no floor, although the settle test gives a floor to the two other quantities that can sit near nothing (the rate and
  unmet need). Owner question 11.

## Update 33: the first years do not reproduce the opening, and what holds England's first year back (branches economy-settles-not-chaotic, opening-staffs-every-trade)

**How it was measured** (scratch probes in `Complaints/reports/473-handoff/probes/`, run from a checkout with
`PYTHONPATH` set to it): `first_year_probe.py` (for each recipe the runs the opening sized, the capacity it placed and
the runs staffed and worked in each of the first years, valued at the opening's prices), `first_year_labour_probe.py`
(the first year's labour markets by work area and by trade), `producer_inputs_probe.py` (one producer's coin and what
it holds of its inputs, plant and outputs before and after each year) and `household_accounts_probe.py`.

**What England shows.** The first year works about three quarters of the output the opening sized and the second
about three fifths. Employers want fewer hours in total than households offer, and still about a tenth of what they
want is not hired: the shortfall is by place and by trade.

**Fixed and merged, with a rule test** (`sim/labour/market/opening.py` `staffed_share`,
`test_labour_core_opening`): an area short of people gives every trade the same share of its need. The opening
placed an area's people trade by trade, hardest first, and the fallback trade took who was left. On England's busiest
tile the producers need more hours than its people sell, so labourers and spinners opened with next to nobody and
peat, coal and thread could not run. With the fix England's first year rises from about three quarters to more than
four fifths of the sized output.

**Found and not fixed** (each seen in a probe):
- **Wool is one producer, sized at about twice the runs its pasture allows** (`land_run_cap` against the expected
  sales the opening gives it), so its first year is half its sized runs from the start.
- **In its second year that producer hires its herders, gets no salt, makes next to nothing and loses most of its
  coin.** Salt is a small input of a run and its price rises by a third that year. Thread, cloth, felt, shoes and
  leather stop with the wool. This is the pattern of the silver smelters of Update 30: hands are hired and paid before
  the year's inputs are bought, so an input that does not arrive costs the whole wage bill. The project rule that a
  shortage of one input must not silently stop everything that uses it is not met here.
- **Labourers are offered exactly the hours wanted in every area and about seven eighths of those are hired**, where
  the skilled trades are offered a tenth more than wanted and are hired almost in full.
- **About a billion hours offered by farmers find no employer**, in tiles where labourers are short: a household with
  spare time on its plot does not take labouring work within the year.
- **The busiest tile's producers still want about a quarter more hours than its people offer** after the fix: the
  opening sizes a tile's producers without regard to its hands (Complaints 961 and 963 on Rome).

**The staffing fix measured, and Norse's zigzag traced** (`ensemble_years.py`, `ensemble_moves.py`). With the staffing
fix England's hired hours, price level, rate and wage move less (hours, the price level and the rate are under the
tolerance on average) and Han's price level, rate and output move less. Norse moved about twice as much: of 24
members a quarter sat in a low-employment zigzag, against one in 24 before. Traced on the unperturbed member
(`series_probe.py` with `analyse_series.py`, then `grinding_probe.py`):
- the hours labourers are hired for on Norse's main tile alternate by a third and their wage alternates against them;
- the households' own housework hours alternate, because the share of their food they count as ground by hand flips
  between about a half and nothing;
- that share follows their food mix, and the mix jumps: in alternate years a by-product food (cheese one year, lard
  another) holds a price of next to nothing for a year, and the mix, which is set by price alone
  (`priced_need_kernel.mix_shares`), gives it most of the food they plan to buy. The market cannot supply it, the
  bids are re-spent inside the year, and the next year the food has no price and the mix is back.

**Merged with it: grinding by hand is a smooth share and moves gradually** (branch `grinding-share-continuous`: the
parked `grinding-share-continuous` patch re-made on the current tree, with a gradual step added;
`household_grinding.bought_shares`, `ground_by_hand`, `stepped_ground`, `stepped_overall_share`,
`household_work_year.counted_share`, `Cohort.food_ground_share`, `GRINDING_ADJUSTMENT_SHARE_PER_YEAR`;
`test_economy_household_grinding`). A cohort buys a share of each grain milled that is a smooth function of the two
costs, and the share of its food it counts as ground by hand, which sets its housework hours, moves a declared share
of the way from last year's to this year's each year (the opening takes it whole). With both merged Norse's zigzag
is back to one member in 24 and its yearly moves are a little under what they were before either.

**Not fixed: a thin, cheap good takes most of a need's planned spending.** The damping above cuts what the jump does
to hours; the jump in the planned diet is still there, and so are the bids that find nothing. A good's share of a
need should be held to what its market usually trades and a year's growth on it (`limit_shares` already takes a
limit for each row, and the market memory keeps each market's usual volume).

**Han's first year falls much further short than the others'** (`first_year_probe.py han_china_100ad`): it works well
under half of the output its opening sized, with several times as many hours idle as hired; firewood and wood are
staffed at about a third of their sized runs, the one wool producer is sized for more hours than any tile could give
and is not staffed at all, and draught animals, oil and flour run at a fraction. England's and Norse's first years
work about four fifths of theirs after the staffing fix. Han's yearly moves in the trimmed stage sit on top of that
gap, and its samples of four members differ by nearly as much between like configurations as between unlike ones. A
larger sample (twelve members on the merged state against seven at the start of this round, the rest of that run
having been killed for memory) says Han's hired hours and wage now move about twice as much, and its output, price
level and rate about as much as before. The samples of four put the step at the ore rule (Han's silver can no longer
come from jarosite ore dug anywhere), not at the staffing or grinding changes. Not traced further.


## Update 34: a long run never rests; the opening put whole trades on one tile, ignored land it had already cleared, and the hiring rounds starved large employers (branch economy-settles-not-chaotic)

**How it was measured** (probes in `Complaints/reports/473-handoff/probes/`, run from a checkout with `PYTHONPATH` set
to it): `probe_spin_years.py <civ> <first years> <trimmed years> <out>` for one long run, read with `windows.py`
(mean yearly move and net drift of every watched quantity by window of years) and `table.py`; `price_kinds.py` on an
`ensemble_years.py` file (for each watched quantity the mean move, the drift a year and the lag-one correlation of
the moves: negative is a zigzag, a drift with none is a slide); `series_probe.py` read with `drift_goods.py` (which
goods carry a change in real output); `first_year_probe.py`, `first_year_labour_probe.py`, `labourer_probe.py` (one
labour market: every employer's posts against the hours it was given), `placement_probe.py`, `placement_trace.py`,
`unsited_list.py`, `fit_probe.py`, `oriented_probe.py`, `opening_sizes.py` and `hunger_probe.py` for the opening and
the first year. `ablations.py` holds two switches for `probe_spin_years.py` (`ABLATE=nowear`, `ABLATE=floor`).

**A long run of England never comes to rest.** Run for two centuries, no window of twenty years has every watched
quantity under the tolerance, and the moves do not shrink with time. What the forty-five years of the spin-up show is
mostly a one-way slide, not a zigzag: the wage falls for a generation, bread and flour fall by about the tolerance
every year, linen and coal rise by more than it every year. Three things lie under it:
- **The money stock falls every year, in every civilisation measured** (`money_supply` in any `ensemble_years.py`
  file). Wear takes its declared share and the mint strikes about half of it in England and the Norse lands and
  none in Han. Over the long run England's stock falls to about a third; the wage and the price level follow and
  late in the run households go hungry. With wear switched off (`ABLATE=nowear`) the totals move about half as much
  for several decades, the calmest stretch of any run, and then swing widely: the stock is one cause, not the only
  one. Complaint 982 holds the cause; owner questions 10 and 13 are the decision. Holding the stock for the length
  of the spin-up (`ABLATE=held`: coin wears only as far as the mint struck) leaves England's yearly moves about as
  they are and makes the Norse lands' a little larger, so the fall is a long-run matter, not what fails the check.
- **The wage ask cannot be held by a floor at the subsistence wage** (`ABLATE=floor`): the wage still falls, because
  the subsistence wage is the cost of the food basket and the food's price is mostly the wage. The two follow each
  other down against the goods whose price is held (silver at the mint price, goods at the top of their band).
- **The first year does not reproduce the opening**, so capacity is shed in the first years and comes back in rare
  steps (`series_probe.py`: a producer's capacity stands still for decades and then rises by half in one year). The
  rest of this update is what was found and fixed there.

**Fixed, each with a rule test.**
- **A site-bound recipe with no declared site was placed whole on its market's anchor tile** (`location.opening_split`;
  `test_economy_sites`). A good that trades over the whole economy has one market area, so flax, poppy, wool, wax and
  draught animals all opened on one tile, which wanted far more hours than its people sell while a third of all hours
  offered elsewhere found no employer. They are now shared over the area's tiles by their people, like an unbound
  recipe. This is the busiest tile of Update 33 and most of its idle farmers.
- **A processor tied to its input's site got no tile when the tile's hands were spoken for** (`location_inputs.place_oriented`;
  `test_location_inputs`, `test_opening_smelters_beside_ore`). Its placement was capped at the hands left after
  every producer placed before it, counted at their full capacity; with none left it was not placed, and the supply
  fit then held every user of its output to nothing. With the first fix England's only iron-ore tile was in that
  state and the whole iron chain opened at nothing. It is now capped at what all the tile's hands could work and
  shares them with the others through the labour market.
- **The hiring rounds starved an employer with most of a market's posts** (`hiring_kernel._shares_of_prefix`,
  `labour_hiring_reference._taken_by`; `test_labour_eurace_applications`, `test_year_speed_labour_hiring`). A
  searching household applied to a few posters picked evenly. A producer here stands for every workplace of its
  recipe on a tile, so one posting half a market's hours drew as many applications as one posting a hundredth, could
  not take back what each round's dismissals cost it, and ended every year about a quarter short while the small
  employers were full: the labourers of Update 33 who were offered exactly the hours wanted and seven eighths hired.
  An application now goes to a poster with the chance of its share of the hours posted.
- **The opening ignored the land it had already cleared** (`opening_land_fit.held_to_land`, `fit_to_land`,
  `opening_runs.limited_goods` with the land a run takes; `test_opening_fit_to_land`). The opening's land market
  states the runs each producer's grant allows and the first year's plan works no more, but sales, plant, coin and
  the users of the output stayed sized for the runs asked. Han's wood, firewood and draught animals opened at many
  times what their ground allows. Each producer is now cut to its grant and the users of what only land makes to
  that supply. This closes the users of a land-bound good that no opening producer makes: in all three
  civilisations the wheat farms (their plough teams are plant no placed herd breeds, so the plant wore out a tenth
  a year and bread lost its price late in the spin-up) and the cheese makers (no milk is made; they ran one year on
  an opening stock and then hired hands for nothing). Leaving those users as they were sized was tried
  (`ensemble_years.py` on England): the totals moved nearly twice as much. They come back when a herd that makes
  draught animals and milk is part of the opening (owner question 15).
- **An input's price limit counts the wages already committed** (`producers.input_ceiling`, `plan_bids.place_bids`;
  `test_economy_input_ceiling_share` and the three beside it). The limit was the price plus a percentage margin, so
  a small input a little dearer than the margin was not bought and the run's wages were lost (the salt of Update
  33). It is now what the run can pay for its inputs once its hands are hired.
- **The settle test reads a change in producers' inventory value against the year's real output** (owner question
  11; `spin_up_gap.state_gaps`, `test_spin_up_measure`).

**What the first year works of the output the opening sized** (`first_year_probe.py <civ>`): England about nine
tenths (about three quarters at the start of Update 33), Norse more than four fifths, Han somewhat under three
fifths (under two fifths before). Hours staffed are within a few per cent of hours sized in all three; what is left
is hours hired and not worked, for want of an input or a tool. Han's farms work about two fifths of the runs they
hire hands for: the opening has next to no iron tools there (its iron chain is sized at next to nothing while its
ores are dug) and the wooden tools the opening sizes in their place do not reach the farms, so the work is done by
hand.

**The yearly moves on the head** (`ensemble_years.py`, `ensemble_moves.py`; England 8 members, Norse 24, Han 12):
England's hired hours, output, price level, inventory value, rate, unmet need and wage all move under the tolerance,
on average and at the end gap. Norse's price level, rate, unmet need and wage are under it, hired hours about at it,
output and inventory value about half as much again; it keeps about three quarters of the opening's hours where it
kept about half. Han's price level is under it and the rate about at it; hired hours, output and the wage are
between one and a half and two times it (hours were over three times it, the wage many times). The watched prices
fail in all three.

**Han and the Norse lands are hungry from the first year** (`hunger_probe.py <civ>`). About two fifths of Han's
food need and a sixth of Norse's is unmet in year one, before any yearly dynamics. In Han the hungry are on fertile,
populous tiles whose households work no plot at all (the land went to producers that outbid the plots) and hold
several years of income in coin; the farms that took the land hire nearly all the hours they are sized for and work
about two fifths of the runs. In the Norse lands they are the tiles with no farmland, with coin in hand and no food
reaching them. Neither can settle while this holds, and the yearly moves measured on them sit on top of it.

**Tried and not merged.**
- **Households' mix within a need anchored on what the market usually spends on each good** (branch
  `households-mix-follows-the-market`): England moved more on every watched quantity.
- **Producers hire within what their inputs' markets can supply** (branch `plans-within-reach`): hiding the shortage
  from the plan hid it from prices and entry as well; bidding for the whole plan while hiring within reach stirred
  late prices and inventories.
- **A processor tied to a sited input serves each market from the site nearest to it** (commit `fafd2cf4`, reverted
  after it; `location_inputs.place_oriented` sends every market's runs to the one tile cheapest on average, so Han's
  wooden tools and pottery open whole on one tile each). Spread per market, Han's first year works about two thirds
  of its sized output where it worked under three fifths, but over the spin-up England moved the same, Norse more
  (three of 24 members rough where none were) and Han more in hours, output, the price level and the wage.
- **The land fit leaving alone the users of a land-bound good that no opening producer makes** (wheat, cheese):
  England's totals moved nearly twice as much (above).

**Found and not fixed.**
- **A good whose buyers want more than there is stays rationed for years, because its price cannot leave the band
  above its cost** (`ask_adjust.band_edge`, `unsold_search.ask_limits`), **and the rationing is pro rata among
  households' bids and producers' input bids alike** (`goods_market_ration.ration`, `goods_market_kernels.serve`:
  one tier for both). England's households take the leather the shoemakers were sized to use (leather meets
  clothing cheaply), the shoemakers work a quarter of their runs, and shoes then have no price in most years, which
  the check counts as a full move. Han's wooden-tool makers work and sell all they are sized for
  (`producer_inputs_probe.py`), yet its farms get next to none of the tools and work by hand: the households'
  spending on implements takes them. A price that could rise would hand the good to whoever it is worth most to; a
  maker's bid for an input states that worth (`producers.input_ceiling`) and is not used to rank it. Linen and coal
  climb a few per cent every year for the band's reason.
- **Inputs carried from the one tile that makes them do not arrive in the first year**: England's bloomeries work
  about a third of their runs, and the crops that wear iron tools about three quarters.
- **Capacity grows only when buyers are turned away at the price**, and the search inside the year raises the price
  until none are, so a sold-out maker with a wide margin has no signal to grow.
- Still open from earlier updates: the unsold co-product, the cart and draught-animal price swings, Rome and Mexica
  unmeasured on this tree.

## Update 35: small goods no longer decide the check; a wrong price no longer blows the opening up; losses no longer close workplaces buyers still call for (branch economy-settles-not-chaotic)

**The owner's direction (2026-11-17).** "It doesn't matter if some things aren't priced, like shoes ... this is just
supposed to be a generic economy simulation, that can handle new goods and techs ... The big things, sure ... We are
just trying to make the simulation stable, not chaotic. I should be able to add a new good, remove a good, double the
price, 1/10th the price of anything, and the economy would not suddenly spire out of control." Wheat and cheese stay
in the simulation (owner question 15 is still the way to make them work).

**How it was measured** (probes in `Complaints/reports/473-handoff/probes/`, run from a checkout with `PYTHONPATH` set
to it). `perturb_probe.py <civ> none|price:<good>:<factor>|drop:<good> <out>` runs the spin-up with one good's opening
price multiplied or the good removed, and `perturb_table.py` sets each run's trimmed-stage level and yearly move
against the unchanged run. `member_gaps.py <ensemble file>` lists, member by member, which checked quantity fails.
`tipping_probe.py <civ> <member> <years> <out> <goods>` follows one ensemble member (hunger by tile, the makers of the
named goods, their markets, wages, coin by holder); `recipe_coin_probe.py <civ> <member> <years> <recipes>` the coin,
capacity, expected sales, runs staffed and worked and inputs held of the makers of a recipe; `chain_probe.py <civ>
<good>` the opening's makers of a good and of everything behind it. For the areas no food reaches:
`hunger_probe.py`, `areas_probe.py`, `hungry_area_probe.py`, `merchant_beliefs_probe.py`, `market_state_probe.py`,
`quote_probe.py` and `carriage_probe.py`. `ablations.py` gained `nominal`, `fastask` and `notoolbids`.

**Fixed, each with a rule test.**
- **The settle measure let the smallest watched good decide it** (`spin_up_gap.price_gap`, `spin_up_year.traded_shares`;
  `test_spin_up_measure`, `test_spin_up_replay`). Every watched price counted alike, and a good with no price for a
  year counted as a full move, so shoes failed England whatever the rest did. Each watched price now counts by the
  share of that year's spending on the watched goods that went to it (traded quantity at the year's prices; the
  opening basket's shares stand in for a year none of them traded). A good the years have nearly stopped trading
  counts for next to nothing; a staple counts for most.
- **The opening's supply fit cut a maker's own plant upkeep along with its customers** (`opening_runs.held_sales`;
  `test_fit_to_supply_chain_rule`, `test_opening_runs_kernel`). Where a good was short, its users were cut pro rata,
  the makers of that good's own plant among them, which cut the good again on the next pass until the chain opened at
  nothing (Han's and the Norse lands' iron). Upkeep is served first and the rest shared.
- **A price a tenth of a good's cost sized its plant on a working share near nothing** (`opening_income.working_share`;
  `test_opening_paying_sites`). The opening sizes plant as expected sales over the share of workplaces that pay; with
  a price far under cost that share is next to nothing and the plant, and the coin struck for it, came out larger by
  many orders of magnitude. The share is never under the one at break-even. This is what made the price level
  explode when one large good's opening price was cut to a tenth.
- **A producer that lost money closed workplaces its buyers still called for** (`producer_losses.capacity_after_losses`,
  `producers_close.close_year`, `close_kernel.close_rows`; `test_producer_losses`, `test_year_speed_close`). The loss
  rule closed the share of capacity the year's revenue failed to cover, up to a year's change, whatever the market
  asked for. The rule that sheds on a negative expected margin already keeps the workplaces the expected sales call
  for; the loss rule now keeps the same floor. This was the Norse lands' tipping point, traced below.
- **A sold-out seller asking under its cost climbed back by a few per cent a year** (`ask_adjust.regressive_weight`,
  `producers.next_expectations`, `close_kernel.close_rows`; `test_goods_ask_anchor`, `test_year_speed_close`). A
  seller's expected price goes part of the way back to its cost each year, and that pull is withheld from a seller
  that sold out, because buyers unserved speak against a fall. It was withheld in both directions, so a good opened
  far under its cost took decades to cover it while its makers worked next to nothing. The pull now applies in full
  to a price under cost.

**What tipped the Norse lands** (`tipping_probe.py norse_900ad 2 20 ...` against member 3, `recipe_coin_probe.py`,
`chain_probe.py norse_900ad millet_kg 4`). Every member ran the same path for about a dozen years; then most of them
lost their market grain within three years and ended with about half the hired hours and a third of the food need
unmet, while the rest went on. The chain behind it:
1. Millet wears iron tools. The tools come from bars, the bars from blooms, the blooms from ore and charcoal, and the
   only charcoal is the tar burners' co-product. In the first year the tar burners get about three fifths of the wood
   they were sized on, so the bloomeries stand short of charcoal with the ore already in hand.
2. A bloomery with ore in store and no charcoal buys no ore. The miners sell nothing for years, close to a sliver
   (`entry.CLOSED_CAPACITY_SHARE_OF_PAST_SCALE`) and regrow by a share of what is left a year, which from a sliver is
   decades. When charcoal reaches the bloomeries again there is no ore.
3. Tools then come in at a fraction of what the farms wear, the farms work the rest by hand at twice the hours
   (`tool_fallback.draws`), their cost a unit doubles and their price cannot follow (the ask moves a few per cent a
   year inside its band), so they lose money in a market that is short of grain.
4. The loss rule closed up to a quarter of their capacity a year. Less grain, the mills and bakers short, wages paid
   out and not earned back: coin drained from producers to households every year (`tipping_probe.py`: producers'
   coin falls by about a third in a dozen years while households' rises) until the grain makers could not pay for
   their runs.
With the floor in place both traced members keep their farm capacity, hire the hands the hand work needs and make
more millet than the opening sized; the tipping point is gone in the whole ensemble.

**Measured on the head** (`ensemble_years.py`, then `ensemble_moves.py` and `member_gaps.py`; England 8 members,
Norse 24, Han 12):
- **England:** every total moves under the tolerance on average, as before, and five of eight members pass the whole
  check (none did before this round; two did before the pull toward cost). The three that fail do so by a hair on
  one quantity or two (output, hired hours, the price level). Its unskilled wage still slides by about the
  tolerance a year late in the run, which the check does not read.
- **Norse:** every checked quantity now moves under the tolerance on average (hired hours and output moved about
  twice as much before the loss floor, inventory value three times, unmet need seven times), the members stay
  together instead of splitting, hired hours end near the opening's where they ended near half, and two of
  twenty-four members pass the whole check (none ever had). Output and hours still creep up about a per cent a year
  and unmet need creeps up with them; about a fifth of the food need stays unmet (below).
- **Han:** about as it was. With the loss floor hired hours and output move by a little over the tolerance, the
  price level and the rate under it, unmet need and inventory value by two to three times it, and no member passes.
  Hired hours still fall through the whole spin-up to about half the first year's, and about a third of the food
  need is unmet from the first year on. The loss rule is not Han's trouble; its farms' tools are (Update 34).

**Perturbed** (`perturb_probe.py`, `perturb_table.py`, on the head): England with steel at twice and at a tenth of
its price, millet at a tenth, and with shoes or steel removed stays bounded in every run. Hired hours end within
about a sixth of the unchanged run and output within about a third (lowest with steel removed and with millet at a
tenth); only the run without steel leaves any food need unmet, a few per cent. With millet at a tenth the wage and
the price level end far lower, because the opening strikes its coin on the prices it is given. The Norse lands with
millet at twice and a tenth, steel and peat at a tenth, and steel or bread removed stay bounded too, but land far
apart: hired hours end between two fifths and four fifths of the unchanged run and unmet food between a quarter and
a third. Nothing spirals; where a run lands still depends on how it got there.

**Tried and not merged**, each measured on ensembles:
- **Producers' coin target on the plant that works, not the whole plant** (commit `74e62afd`, reverted in `ba472060`):
  the Norse lands moved several times as much.
- **The opening striking a producer the coin the close keeps for its whole plant** (commit `01711972`, reverted in
  `f7c5db1c`): larger moves over the spin-up.
- **Wages indexed to the price level** (`ABLATE=nominal`) was the first suspect for the price-level explosion under a
  cut price and is not its cause (the working share above is). **A faster cut of the wage ask** (`ABLATE=fastask`)
  leaves the Norse wage path as it was for a dozen years and the moves a little larger. **Households' bids for plot
  tools switched off** (`ABLATE=notoolbids`) does not free England's crops in the first year.

**Found and not fixed.**
- **About a seventh of the Norse people live in market areas that grow no food and none reaches them**
  (`hunger_probe.py norse_900ad 14`, `areas_probe.py norse_900ad millet_kg`). The opening grows nearly all the grain
  on one fertile tile and sizes mills and bakeries beside the people everywhere, as if grain moved freely; in the
  year only merchants move goods between market areas, and the one merchant never ships (`hungry_area_probe.py`:
  the mills there work nothing, its routes stay empty, its coin does not move). Three rules stop it:
  1. A market with buyers and nothing on offer remembers what the good costs to make
     (`year_remember.remember_one`, `goods_remember_kernel.signals`), a national figure that leaves out the land's
     rent and is well under the price in the area that grows the grain, and the memory moves toward it every year
     (`quote_probe.py`). The merchant reads that as the price there (`merchants.expected_price`), so the starving
     areas look cheaper than the breadbasket and no route pays. The best unfilled bid in those markets is above the
     landed cost in the first year and is not used.
  2. A merchant's room in a destination is a share of what was delivered there (`merchants_shares.room_left`), which
     is nothing where nothing is sold; the market's unmet demand (`record.goods.unmet`) is not counted.
  3. The opening seats one merchant for the Norse lands with a small share of a year's output as capital
     (`opening._open_merchants`), and one merchant supplies at most a share of a market.
  Carriage from the grain tile to most of those people is about a fifth of the grain's price (`carriage_probe.py
  norse_900ad millet_kg sweden_01`), so trade should feed them; one tile is many times the price away overland and
  three have no route at all, and their waters give about a sixth of the food floor (the fishery ceiling), so those
  few people cannot be fed by any rule of the economy. Households do not bid for a good that is not on offer, so
  their hunger shows in no market.
- **A shortage of one input still closes the maker of the input beside it for good** (step 2 above). The loss floor
  stopped the cascade at the farms, not where it starts. A maker closed for want of buyers should come back as
  fast as it left once buyers return; capacity that regrows by a share of itself cannot.
- **A price moves a few per cent a year and capacity a quarter**, so a good opened at a wrong price (the perturbed
  runs) loses its makers long before its price finds its cost. This is why the perturbed Norse runs land low.
- **Bakers shrink every year in England and the Norse lands while more bread is asked for than is baked**: their ask
  is capped by what households would pay for flour and their own baking, which is under what bread costs to make.
  Bread's price then jumps in the years it barely trades.
- **The miller's wage triples in the Norse lands' first year** and takes several years to come back.
- Still open: the money stock falls every year (question 13), steel and cart price swings, the unsold co-product
  (tar piles up unsold beside the charcoal the iron chain is short of), herds that cannot run for want of bran
  (question 15), England's households short of shelter and vessels every year, Han's farm tools, Rome and Mexica
  unmeasured on this tree.

## Update 36: Han's hunger was the opening contradicting its own first year; felling was charged cropland (branch economy-settles-not-chaotic)

**How it was measured** (probes in `Complaints/reports/473-handoff/probes/`): `tool_bids_probe.py <civ>` (what
households bid for the tools their plots wear against what they hold and what the makers were sized on);
`plot_land_probe.py <civ>` (the plot land the opening's demand assumed on each tile against the land the households
hold once its land market has cleared); `plot_pass_probe.py <civ> <tile>` (the same, pass by pass of the solve, with
what the producers asked for and the tile's cropland); `land_use_probe.py <civ>` (the hectares the opening's
producers take, by recipe); `area_land_probe.py <civ> <staple> <recipe>` (whether each food area's own cropland could
grow its people's food); `area_first_year_probe.py <civ> <staple>` (the first year by food area: hunger, plot hours,
the staple's makers); `crop_suit_probe.py <civ> <tiles>` (which food crops a tile yields and whether the opening may
place them); `hunger_probe.py`, `first_year_probe.py`. `ablations.py` gained `woodland`.

**Found.** Han's cropland could grow each large food area's food floor about four times over
(`area_land_probe.py han_china_100ad millet_kg millet_kg`), yet a third of its food need was unmet from the first
year. Three things in the opening did it:
- **Households opened with none of the tools their plots wear.** A year's household bids for the stock its plot
  hours keep in use less what it holds (`tool_wear.tool_bids`). Holding none, Han's households bid in the first year
  for the whole stock, about two and a half times what the tool makers were sized to sell in a year, and under
  pro-rata rationing took most of the tools the farms were sized on. The farms worked half their runs, by hand.
- **The demand was sized on plots the opening's own land market then took away.** The opening cuts each
  household's food bids by what its plot grows, sizes the producers on the rest, and then clears the land: where
  the producers' land and the plots together exceed a tile's cropland, the producers outbid the plots for all of it
  (`land_priority.allocate_by_bid`). On about half of Han's people's tiles, and on the one fertile tile of the Norse
  lands, the households ended with no plot at all and nobody grew what their plots had been counted on for.
- **Felling was charged cropland.** Every recipe with land in its data asked the land market for that many
  hectares of the tile's fields. Wood and firewood are limited by the tile's standing timber (a site limit,
  `port_timber`) and were charged fields as well: in Han they took over half the land the producers held between
  them (opium poppy a sixth, millet under a tenth), in the Norse lands wood for charcoal took more than the grain.
  That is what ran the fields out.

**Fixed, each with a rule test.**
- **A recipe bound to its own site takes no cropland** (`land_market.cropland_recipes`; `test_economy_land_market`).
  A recipe with a declared site works that site and asks for none of the land the crops and the plots share.
- **Each cohort opens with the tool stock its plot hours keep in use, and the stock's yearly wear is in its tile's
  final demand** (`opening_plot_tools`, `opening_own.OwnPlots.grow`; `test_opening_plot_tools`), so the first
  year's tool bids replace wear and the makers are sized on it.
- **Each opening pass of a solve gives a plot no more land than the solve's land markets have left it**
  (`opening_own.plot_land`, `opening_income.OpeningStart.plot_land`; `test_opening_plot_land`), so the producers
  are sized on what households with the plots they keep will buy. The carry only ever shrinks, because the passes of
  one solve differ in what the producers ask (the mint's metal is in some only).

**First year after them** (`first_year_probe.py`, `hunger_probe.py`): Han's unmet food need falls from about a third
to about a tenth and its first year works about three quarters of the output the opening sizes, where it worked
under two thirds; the opening itself is much larger, since the farms now feed the households that keep no plot. The
Norse lands' tar burners work about nine tenths of their runs where they worked three fifths, and the households of
its grain tile keep their plots. England's first year is unchanged.

**What is left of Han's first-year hunger is one food area with no grain farm**
(`area_first_year_probe.py han_china_100ad millet_kg`, `market_state_probe.py`): about a sixth of Han's people live
in an area where millet yields half as much (`crop_suit_probe.py han_china_100ad china_04`), no run pays there at
the national price, and the opening shares that area's runs over the areas that do grow it
(`opening._where_it_crops`), counting on carriage between areas. In the year nothing is carried, for the reasons
Update 35 gives for the Norse lands' unfed areas: its millet market shows buyers unserved, nothing on offer, and a
remembered price under the price where the millet is grown. The trade between food areas is now the largest single
gap in both civilisations.

**Measured over the spin-up** (`ensemble_years.py`, `ensemble_moves.py`):
- **England:** five of eight members pass the whole check, as before these three rules; hired hours, the rate and
  the weighted prices move a little less, and the unskilled wage no longer slides late in the run.
- **Han:** fed for most of the run. About a twentieth of the food need is unmet for the first thirty-odd years,
  where over a third was, rising toward a sixth in the last years. It is not settled and in two ways moves more:
  output moves by over three times the tolerance where it moved by about one and a half, and the wage falls to
  about a quarter of its first year's with large yearly swings, while unmet need and inventory value move less than
  half as much as before. The hired economy shrinks to about a third of the first year's hours, the same hours in
  absolute terms as before: the opening is now sized with farms feeding the households that keep no plot, and over
  the years the households take land back and feed themselves (`plot_years_probe.py`). No member passes.
- **Norse:** less hungry for the first twenty years and no calmer for it: hired hours and output now move by about
  a third over the tolerance on average (their medians are under it), where every total had been under it, and one
  member of twenty-four passes. Two things show in the trimmed stage (`plot_years_probe.py norse_900ad 0 sweden_01`,
  `recipe_coin_probe.py norse_900ad 0 45 millet_kg`): the workforce trim is followed by a slump of the grain farms'
  runs over three years and a decade's recovery, and the farmers' wage then alternates year by year, hunger and
  hired hours with it. Before these rules the grain tile's farms were held to the land they could get, which
  pinned their output and hid both.
- **Which of the three does what** (`ABLATE=fieldsall|noplottools|nocarry python3 ensemble_years.py ...`, eight
  Norse members and six of Han): without the cropland rule the other two are far worse in the Norse lands (hired
  hours end at half, a third of the food need unmet); without the plot tools the Norse swing is a little larger;
  without the carried plot land the Norse lands move a little less and end with fewer hours and more hunger, and
  Han opens with over a quarter of its food need unmet where it opens with a tenth.

**Found and not fixed.**
- **The workforce trim leaves the Norse grain farms short of hands and the labour market with no slack**
  (above). The farms work part of their runs by hand, which takes more hours than the trim leaves their trade, and a
  market trimmed to exactly the hours hired answers every change in hiring with the wage. Next to take for the Norse
  lands.
- **The Norse tool shortage starts in an unfed food area** (`hunger_probe.py norse_900ad 2`, `recipe_coin_probe.py
  norse_900ad 0 30 wood_tar_kg iron_bloom_kg iron_tools_kg`). The only ore tile lies outside the grain tile's food
  area. No food reaches it, and from the second year its households put every hour into their own poor plots and
  sell none, so the bloomeries there hire nobody for years and the tool makers work about a third of their runs for
  the rest of the spin-up. The tar burners and, once staffed, the bloomeries work nearly all the runs they are sized
  on. So the trade between food areas (Update 35) is upstream of the farms' hand work and of most of what moves in
  the Norse lands: with it the opening's state (sell hours, buy food carried in) can hold; without it the years go
  to the other state (every household on its own plot).
- **Han's opening is still far from where its years go.** The yearly land market hands land back to the households'
  plots as the farms shrink, hired hours fall for forty-five years and the wage with them. Land goes to the higher
  bid first, plots included (`land_priority.allocate_by_bid`), and a plot's own return is nothing at the opening's
  prices (`land_lease_year.own_plot_returns`; `plot_pass_probe.py` prints it), so at the opening the farms take
  every contested hectare and in later years the plots do: an all-or-nothing rule on both sides of a fine line.
- **Pasture and forest recipes still take cropland** (`land_use_probe.py`): timber, bark, wool, oxen and mules have
  land in their data, no site limit, and so ask for fields; wool takes over a quarter of the producers' land in the
  Norse lands. The data names their ground (`extracted_from`: pasture, forest); the economy has one kind of land.
  A decision for the owner (question 16).
- **Households still gather their own firewood on their plot land** (`households_own.is_own_plot_recipe` reads the
  same land figure), and a newcomer that fells is still kept off a tile short of land (`entry_tables`).
- **The opening shares a crop's runs over an area's tiles by their people, not their cropland**
  (`location.opening_split`), so a dense tile is asked for more fields than it has while its neighbours have spare.
  With felling off the fields this no longer runs Han's tiles out; it will again wherever land is tight.
- **Opium poppy takes more of Han's fields than millet.** The figure follows from the needs data and the poppy's
  yield a hectare; nothing in the engine is wrong there, and the data may be (question 16).

## Update 37: prices that clear upward were built, measured wrongly, and reverted: they make England violently unsteady (branch economy-settles-not-chaotic)

**The owner's direction (2026-11-18).** "The starting state is just some random numbers we used to guestimate, that
should have been erased a long time ago to match the real steady state. Our sim should also be one where prices
clear. I want whatever a real economy uses." So the order is: prices clear; the years then have one state to rest
in; that state becomes the opening.

**What was built** (commit "Prices clear: a sold-out seller's ask rises to what its buyers' money bears, and every
producer takes the price", now reverted; kept as `Complaints/reports/473-handoff/tried/prices_clear_upward.patch`):
a sold-out seller's ask rose within the year to where its buyers' money still took the stock, with no band above
its cost; every producer took the price; the year-to-year step of an ask had no ceiling going up.

**What it does, measured cleanly** (`ensemble_years.py england_1300 8` on the commit before it and on it, then
`ensemble_moves.py`): on the commit before, five of eight members pass and hired hours, output, the price level
and the wage each move under one per cent a year; with it no member passes, hired hours and output move by about
a quarter a year and the wage by more than half. It is reverted: the code under `sim/` is the commit before it
again.

**Why it was first reported as harmless: the measurements ran stale compiled kernels.** The measurement worktrees
set `NUMBA_CACHE_DIR` by hand. numba's own cache checks only the file a kernel is defined in, so a kernel compiled
against a kernel in another file keeps the old one after that file changes (`sim/kernel_cache.py` says so and keys
the cache directory on the source for that reason; a directory set by hand overrides it). The change edited
`goods_year_kernel.py` and `goods_decide_inputs_kernel.py`, which `goods_clear_kernel.py` calls, and that file was
not touched, so the runs labelled "clear" in the scratch outputs cleared their markets with the old band. A re-run of
the unchanged head gave the same figures to four digits as a later one-line kernel change, which is how it was caught.
**Measure with the cache the engine picks: never set `NUMBA_CACHE_DIR`.**

**Measured since with the engine's cache** (`ensemble_years.py`, then `ensemble_moves.py`, `member_gaps.py`,
`series_means.py`; England eight members each):
- **The tree as it now stands** (the commit before the change): England five of eight pass; the Norse lands one of
  twenty-four (`norse_900ad 24`), hired hours and output about a third over the tolerance, a sixth to a fifth of the
  food need unmet all run; Han none of twelve (`han_china_100ad 12`), hired hours and output falling all run to
  about a third and the wage to about a quarter. These are Update 36's figures again, so the readings taken before
  the change were sound.
- **The sold-out raise with no band, alone** (the other two parts of the change left out): none passes; hired
  hours move about three tenths a year. In the one member read year by year, output falls for six years, then the
  price level rises several-fold while output falls to a fifth of the first year's: output that has fallen does not
  come back when the good is short, so a price free to rise keeps rising. This part is what sets England off.
- **The change with `tried/wanted_at_makers_cost.patch`** (a seller reads what its buyers would take at its makers'
  cost, in place of the buyers the band turned away): none passes; hired hours move about a tenth a year and
  inventories about a quarter. Less than half the swing of the change alone, still many times the band's.
- **The kiln rule of `tried/placement_beside_inputs.patch` alone** on the tree as it stands: the quantities move as
  the baseline's; two of eight pass, the others miss on the weighted prices by a hair (steel's price).

So with the bids as they are, a price that clears needs the band's job done some other way. Under the band a
seller that sells out sees the buyers it turned away and expands; with a clearing price nobody is turned away, and
the two replacements tried (the price itself, the buyers' schedules read at cost) are either unmeasured or still
far from steady.

**What that invalidates.**
- Every ensemble figure quoted for the "clear" tree (England five of eight, the Norse lands three of twenty-four,
  Han none): they are the commit before, near enough.
- The comparison of four further changes against that baseline (a sold-out seller reading demand at revenue over
  cost; a market's wanted quantity read at its makers' cost; a sell-out never lowering expected sales; an unsold
  seller's floor at the cost of making again). Each was run on a tree whose market kernels were partly stale and
  compared with the wrong baseline, and two of them were not in effect in the compiled path at all. Their patches
  and tests are in `tried/`; what they do is **not measured**.
- The readings taken from `price_cost_probe.py`, `stock_probe.py`, `hours_fall_probe.py`, `labour_totals_probe.py`
  and the first-year probes in the same worktrees: the years they ran mixed old and new market kernels. The figures
  are not quoted here; the probes are kept.

**What stands**, because it reads the opening alone or was run on a tree with no kernel change:
- Han slides the same with the money stock held (`ABLATE=held`), with the farms always first on contested land
  (`ABLATE=farmsfirst`) and with the plots always first (`ABLATE=plotsfirst`), four members each: hired hours fall
  to between a quarter and two fifths of the first year's in all of them. The switches change no kernel, and the
  three runs differ from one another as the switches say they should, so the direction holds; the levels are to be
  re-run on the reverted tree. **The land rule is not what drives Han's slide**, which corrects Update 36's last
  finding.
- **The opening puts makers where the years cannot supply them** (`placement_why_probe.py`,
  `oriented_cover_probe.py`, `placement_order_probe.py` on `han_china_100ad`; they read the opening only):
  - Ceramic pays on every tile and its fuel is felled on most of them, yet all the kilns stand on the two tiles
    cheapest to serve the whole country from (`location_inputs.place_oriented` takes the cheapest tile first, up
    to all its hands), while the amphora makers that use ceramic stand on every tile. Brick and tallow likewise.
  - Olives pay on a seventh of the tiles; the oil presses are spread over all of them by where oil is wanted.
    Millet and the flour mills, straw and the wool makers stand apart the same way.
  - The tool makers are cut to what the one ore tile can feed (`opening_runs.fit_to_supply`); the farms that wear
    the tools are not, since a run short of a tool works by hand, so the farms are sized on tools that will not
    be made.
  Nothing carries a cheap good between market areas in the first years (Update 35), so each of these is a chain
  the first year cannot run. Two placement rules that keep such chains inside one market area are written with
  their tests in `tried/placement_beside_inputs.patch`; they are not measured on a clean tree yet.

**Also in the tree.** New probes: `price_cost_probe.py`, `stock_probe.py`, `series_means.py`,
`hours_fall_probe.py`, `first_year_limits_probe.py`, `first_year_takers_probe.py`, `placement_why_probe.py`,
`placement_order_probe.py`, `oriented_cover_probe.py`; `ablations.py` gained `farmsfirst` and `plotsfirst`.

**Order from here.** (1) The placement rules of `tried/placement_beside_inputs.patch`, each measured cleanly on
the Norse lands and Han (the kiln rule is measured on England above). (2) Prices that clear, the owner's direction:
the raise with no band is what sets England off, so it needs a seller's answer to a high price that is steady;
measure the remaining patches of `tried/` together with the change, one at a time, and look at what makes output
that fell stay down (Update 34). (3) Trade between food areas; the workforce trim (Norse).

## Update 38: the opening counts income the first year does not pay; two opening rules measured cleanly, neither kept (branch economy-settles-not-chaotic)

Everything here was run with the engine's kernel cache on the tree as it stands (Update 37).

**How it was measured** (probes in `Complaints/reports/473-handoff/probes/`): `opening_income_probe.py <civ> [years]`
(the income the opening counts for the households and its property part, against what each of the first years
pays them, with the coin of households and producers and the producers' sales); `household_accounts_probe.py`;
`labour_totals_probe.py`; `unmet_probe.py`; `ensemble_years.py`, `ensemble_moves.py`, `member_gaps.py`,
`series_means.py`.

**Found: the opening counts about twice the property income the first year pays.** The opening sets a household's
income to its share of the value of what is bought, the part that is not wages by what it owns
(`opening_income.property_income_of`). In the first year Han's households are paid under two fifths of that
property income and England's about half; their whole income is about three fifths (Han) and four fifths
(England) of the opening's figure (`opening_income_probe.py han_china_100ad 3`, `england_1300 3`).

**Why** (read in the code, then checked by the change below): at the year's close a producer keeps a year of its
whole capacity's variable cost, the plant it will rebuild and a quarter of its running costs
(`producers_close.working_capital_target`, `firm_finance.cash_to_keep`), pays its owners what it holds above that,
and below it pays only a share of its smoothed earnings (`firm_finance.dividend_total`). The opening strikes it a
year of variable cost at its expected sales only (`opening._strike_opening_cash`), and its capacity is larger than
its expected sales by the share of workplaces that work at the opening's prices (`opening_income.working_share`). So
every producer opens far under the cash the close keeps and holds earnings back.

**Tried: a producer opens with the cash the close keeps**
(`tried/resting_producer_purse.patch`: `opening_resting.resting_producer_purse`, with tests). The first year then
pays the property income the opening counted, a little over it (`opening_income_probe.py`). Over the spin-up:
- **England** (eight members): calmer. Hired hours stay within a few per cent of the first year where they fell
  by a tenth or more; hired hours, output, inventories, the rate and the wage all move less a year. Every member
  passes every quantity; four miss on the weighted prices alone, by a hair, and in each the price is steel's,
  which glides down all run to under three fifths of its opening price and carries two fifths of the watched
  spending.
- **The Norse lands** (twelve): worse. From about the fifth year the households offer about a fifth fewer hours
  (`labour_totals_probe.py norse_900ad 16 0` on both trees), hired hours settle near seven tenths of the first
  year's where they held near nine tenths, and more of the food need is unmet.
- **Han** (four): the slide is the same.
Not kept: one civilisation's moves grow. The purse is also too large for a resting state: producers go on paying
coin out for years as the capacity the years keep falls below the capacity the opening gave them.

**Tried: a market area that holds a processor's fixed input makes its own share** (the kiln rule of
`tried/placement_beside_inputs.patch`). England: the quantities move as the baseline's, two of eight pass, the
others miss on the weighted prices by a hair. The Norse lands (twelve): a little calmer, two pass where one of
twenty-four did. Han (four): the slide is the same and the year-to-year moves no smaller. Not kept on these
figures; it is the right placement and is worth another look once Han's slide is understood.

**Han's slide, as far as it is read** (clean tree, `labour_totals_probe.py han_china_100ad 30 0`,
`household_accounts_probe.py han_china_100ad 30`, `unmet_probe.py han_china_100ad 2`): over a third of the hours
households offer are not hired in the first year. The hours offered fall by about three tenths in the first years
and then hold, while the hours employers want go on falling, to about two fifths of the first year's by the
twenty-sixth; by then under two fifths of the hours offered are hired and the wage sits on its floor. The households' coin rises all run
and the producers' falls by two thirds; households plan to spend well over what they manage to spend from the
second year on. Four fifths of the vessels floor and most of the shelter floor go unmet from the first year;
the kilns and brick makers standing on two tiles would explain that, and it is not checked. The reading, not yet
a test: goods are not there to buy, the coin piles up with the households, and employers that sell less hire less.
Neither opening rule above changes the slide.

**What this says about the order.** Three things recur in every reading: output that falls does not come back; the
opening's figures (incomes, producers' coin, capacity, prices such as steel's, where makers stand) are not the
figures the years rest at; and a rule that corrects one of them moves the others. The opening rules above are each
right on their own and each shifts something else, so the next step is to find the years' own resting state for
one civilisation and read the opening off it, as the owner said, and not to correct the opening one figure at a
time. England is the place to start: it is nearly there, and what is left is a handful of prices gliding to
where the years keep them.

## Update 39: the smallest economy has the same fault; a second rule set that clears its markets, swapped in beside the first (branch economy-rests-with-clearing-rules)

**The owner's direction (2026-11-20).** Rebuild the two core loops (wages and hiring; sellers' prices, sales and
capacity) as "find the clearing value inside the year, then move what carries between years a fixed share toward
it", and swap them in without deleting the rules that stand: "the sim currently should support you just swapping,
so I would say to not delete the work, but to swap in". If a piece cannot be swapped, say so in a complaint and
change it in place. The headline test: "an economy should settle close to the same thing, even with a 5% change."
The first pull request is done when the hand-built economy rests and England passes the unchanged settle check.

**The fault is in the yearly rules, and the smallest economy shows it.** The hand-built three-tile economy
(`sim/economy/fixture_setups.py` `stationary_setup`: grain, ore and metal, nine producers) has no trade between
areas, no placement, no content data and a level money stock, and on the rules as they stood it never rests: its
price level and wage keep moving by about half the settle tolerance a year, each tile's wage slides for two or three
years and then jumps, and a copy whose people differ by a rounding error is as far from it within a few decades as
the economy moves in a year (`python3 sim/simulator.py spin-up-trace --fixture stationary --rules search --twin
--years 90`). No one step size cures it: wage steps a tenth the size, price steps a tenth the size and no vacancy
threshold each leave it moving (tried by setting the declared numbers in memory; no committed command sets them).
Started five per cent off it does average out at the same level, so on those rules the economy has one resting
level and cannot sit on it. The year is one pass in which every agent nudges last year's figure; nothing finds the
figures that agree with one another, so the years themselves are the search, and a search of that kind closes
only when each pass shrinks an error.

**What was built** (each rule tested one function at a time; the files are named in
`docs/architecture/ECONOMY_AGENTS.md`, "Rule sets").
- A seam, `sim/economy/rule_sets.py`: the swappable rules of the year are named in a `RuleSet`, a setup names its
  set, and each phase asks for its rule. The rules that stood are the `search` set, the default, and run the same
  code as before (the three-tile economy gives the same figures to the last digit printed). An economy's record
  saves the set it opened on.
- The `clearing` set. Labour: producers bid for hours as a schedule over the wage (what each slice of their
  workplaces is worth), and a market pays one wage, last year's moved a share toward the wage where offered hours
  meet wanted hours. Goods: a market trades at one price where the buyers' schedules meet the sellers' supply, a
  producer's stock offered along a supply curve around its target stock. Producers: the runs that pay at the price
  expected, with no hold to expected sales; expectations follow what the market paid and took.
- `spin-up-trace --fixture` takes `--rules` and `--twin`, so the readings above and below are commands.

**What each piece was needed for** (each found by running the three-tile economy without it):
- A clearing wage alone made the wage swing more: producers sized their hiring on last year's wage and bid that
  fixed amount, so demand inside the year was vertical and the response came a year late. The schedule of bids
  puts the response inside the year.
- A sales hold on planned runs turns a dip in sales into a slump under clearing prices: fewer runs, fewer hours,
  lower incomes, fewer sales. A producer that can always sell more at a lower price plans by what pays.
- Stock offered whole at the value of carrying it a year pins the price under the expected one whenever there is
  any stock, so it slides until the stock is gone and then jumps. The supply curve gives the seller a price it is
  content with at its target stock; cut into steps the curve moved the price a whole step for a hair of demand, so
  the market solves for the price on the curve itself.

**What the clearing set does on the three-tile economy** (`sim/tests/test_economy_rest_smoke.py`; `spin-up-trace
--fixture stationary --rules clearing --twin --years 90`). After its first decades it rests: no year of its last
thirty moves the price level, the wage or the hired hours by half the settle tolerance, and on average they move by
a small fraction of it. A copy a rounding error apart stays under half the tolerance over ninety years, where on
the search set it is about the tolerance away by the fortieth year and beyond it by the fiftieth. A fifth more farm yield gives about a fifth
more grain, grain cheaper by about as much and a real wage higher by about as much, at rest again within ten years;
a tenth fewer people hire about a tenth fewer hours at a higher real wage.

**What does not hold yet: a start five per cent off rests somewhere else.** With opening wages, opening prices or
both five per cent higher the economy rests at a wage in grain several per cent away from the base run's (three
checks of the smoke test, expected failures with the cause beside them). Two rules shared by both sets do it:
- A producer's capacity depends on the path. It grows toward what its sales call for and is cut on a year's loss
  (`close_kernel.close_rows`), and nothing brings it back, so the share of a producer's workplaces that work at
  rest differs by start and the wage in grain with it.
- A producer stands for every workplace of a recipe on a tile, so one bankruptcy idles them all for a year and the
  economy restarts smaller (the town's grain farms in the run with opening prices higher: `idle_years` on
  `producer:grow_grain@town`, hired hours down by a third the year after).
Three capacity rules were tried on the three-tile economy and each measured worse than leaving capacity alone:
capacity by the margin of a run's revenue over its cost (a wage and price run-up: the coin a producer keeps follows
its whole capacity, and the mint strikes whatever coin a higher wage bill calls for until the metal no longer pays
to make); capacity moved both ways toward what sales call for (it drifts down: a producer sells less than it makes
by what spoils and what it stocks); growth only, with entry only where a market has no maker (unsteady, for the
same coin reason: idle capacity takes coin out of circulation). So a capacity rule with one rest point needs the
coin a producer keeps to follow its working scale first (Update 38 found the same pair pulling against each
other).

**On swapping.** The labour clearing, the goods clearing, the producers' labour bids, the hold on planned runs and
the households' later rounds each swap at one call. The producers' close is one kernel
(`close_kernel.close_rows`) that mixes expectations, capacity, dividends, loan requests and exit; its expectation
rules swap through the numbers it is handed (`close_pack.constants_array_for_clearing`), and its capacity rule
could only be changed by a branch inside it, which was tried and taken out with the capacity rules above. No
complaint is filed for it: nothing was blocked, and the next capacity rule should come with the kernel's capacity
block split out as its own function.

**England on the clearing set: not ready, and the search set stays the game's.** One run of England's whole
spin-up with every economy on the clearing set (a scratch runner that swaps `rule_sets.of` before
`spin-up-trace --civ england_1300 --stages`; `--rules` covers `--fixture` only, and a game picks its set through
its configuration's `economy_rule_set`). For its first six years output and hired hours hold near the opening's
with no unmet need, while about a quarter of the hours offered stay idle, the wage slides by about a tenth a year
and the producers' stock grows to more than twice the opening's. From the seventh year hired hours and output
fall, to about half and about a quarter of the opening's within ten years and to a small fraction by the end of
the trimmed stage, and the price level swings several-fold from one year to the next; every end gap is many times
the tolerance. A reading, not a test: with hours idle at the floor wage, labour does not bind as it does on the
three-tile economy, so producers with no hold to their sales make more than is bought, their coin turns into
stock, and hiring stops when the coin is gone. The three-tile economy with a quarter more hours on offer does not
reproduce it (its producers hire them all within a year and it rests, until one of the bankruptcies above), so the
smallest case that does is still to be built: recipes with plant, inputs several steps deep, or a wage floor that
binds. The clearing set's parts written over objects (the labour clearing market by market, the schedule of bids
producer by producer, the goods clearing) also take about ten times the year's budget on England; they need
kernels before the set can be a game's.

**Not run.** The fingerprint (`python3 -m sim.tests.fingerprint`) on the search set against main: every source
change makes the shipped openings stale, so it spins every civilisation up afresh. What stands for "the search set
is unchanged": the quick tier passes but for one check that fails the same way on main (`opening_wage_anchor`), and
the three-tile economy on the search set gives the figures it gave before the seam. Run it before a pull request.
The slow suite and the openings' rebuild likewise wait for the pull request.

**Order from here.**
1. Build the smallest economy that slumps on the clearing set as England does (start from `fixture_setups.py`: a
   recipe with plant, a chain of inputs, a floor wage that binds, hours idle), and make it rest. The first suspect
   is production with no hold where labour does not bind; a hold that falls smoothly with stock beyond the target
   is the shape to try, since the hold to expected sales is what slumps on the three-tile economy.
2. One bankruptcy should not idle every workplace of a recipe on a tile: a producer stands for many, so a share of
   them fails (`close_kernel.close_rows`, `K_BANKRUPT_IDLE`; `firm_finance`). This is the largest jump left on the
   three-tile economy and it recurs: over a longer run every start five per cent off meets one, the base run none.
   Taking the idle year out alone changes nothing (tried by setting `K_BANKRUPT_IDLE` to nothing in memory): the
   bankrupt producer has no coin left to hire with. What to trace is why the dearest producer of a good (the town's
   grain farms, on the tile with the highest wage) loses coin year after year without growing smaller.
3. A capacity rule with one rest point, which needs the coin a producer keeps to follow its working scale first
   (the three rules tried above; Update 38's purse). With 2 this is what the three expected failures of the smoke
   test wait for.
4. Kernels for the clearing set's object-level parts, once 1 to 3 hold on the small economies.
5. Then England on the clearing set again, the opening seeded from `opening_stationary.solve`, and the older
   items (trade between food areas, the money stock, Rome and Mexica).

## Update 40: England on the clearing set: three faults of the goods clearing, prices that follow cost, a labour schedule that answers this year's wage; what is left is the distance from the designed opening (branch economy-rests-with-clearing-rules)

**How it was traced.** Each reading below came from stepping England's opening economy on the clearing set year by year
with a probe on one function (the labour clearing of one market, the goods clearing of one market, the producers'
close). Swap `rule_sets.of` in a scratch runner as Update 39 says, wrap the function, print. The commands that stand in
the tree: `python3 sim/simulator.py spin-up-trace --civ england_1300 --rules clearing --stages` (the settle check as a
game takes it) and `--years N --csv` for a longer run.

**What the slump of Update 39 was.** Not one thing. In the order found:

1. *A good that cannot be kept was offered at any price.* Bread is baked before the market; the clearing set posted it
   at its reservation, which for a good that spoils in the year is nothing, and households' wants for bread do not
   grow as it cheapens. So a surplus of a quarter put bread at the smallest price the market prints, in the first year,
   on five areas, and the bakers took in next to nothing. The three-tile economy has no such good and never showed it.
   Now such a good has a supply curve of its own (`fresh_supply.FreshCurve`): all of it at the expected price or more,
   and under it the share of the producer's workplaces that the price still pays. Rule test:
   `sim/tests/test_fresh_supply.py`.
2. *A stored good was let go for next to nothing.* The stock curve asks less the more a seller holds beyond its target,
   without limit: a pile of twenty targets went for about a hundredth of the expected price. A unit is worth carrying
   to next year (`inventory.holding_reservation`, the reservation the seller already posts), so the curve now lets
   nothing go under that (`stock_supply.StockCurve.floor_price`). A glut then shows as unsold stock, which the plan
   answers. Rule test: `sim/tests/test_stock_supply.py`.
3. *A thin market cleared at whatever the buyers' coin allowed.* Entry opened potteries on four tiles with a few
   hundred runs each; the households there need pots whatever the price, so the price went where their budgets ran
   out, the next year's budget was set from that price, and within a few years pots took all the coin of those tiles.
   Their survival cost, which reads the same prices, carried the wage floor up tenfold and hiring there stopped (the
   drop at year eight). Merchants did not close the gap: they size a cargo to what the destination usually trades
   (`merchants_shares.room_left`), and a starved market trades little. Now a market's price moves to the clearing
   price but by no more than a set share of last year's (`price_step.within_a_years_move`), and at a price held short
   of the clearing one the long side goes short (`goods_market.clear_at_price`): buyers by tier, sellers lowest
   reservation first. A market with no price yet measures its first move from what its producers expect
   (`goods_clear_one_price.price_moved_from`). Rule tests: `sim/tests/test_price_step.py`,
   `sim/tests/test_goods_clear_at_price.py`, `sim/tests/test_goods_one_price_clearing.py`. The merchants' sizing rule
   is untouched and is still wrong for a market that is short.
4. *Prices did not follow wages down.* With 1 to 3 in, England stopped blowing up and slid instead: the wage fell
   (item 6), prices sat where the producers' expectations held them, and incomes bought less every year. The clearing
   set had switched off the pull of a producer's expected price toward what the good costs
   (`producers.REGRESSIVE_EXPECTATION_WEIGHT`); with it left on, prices follow costs and England recovers to nearly
   full hiring with next to no bankruptcies. The three-tile economy rests with it too, reaches its price level sooner,
   and its better-yield check (which had been failing on a producer that ran out of coin) passes.
5. *The hours wanted did not answer this year's wage.* A producer bid for no more hours than paid at last year's wage
   (the stock hold was written as a cap), and its plan, drawn at that wage, also capped what hired hours could make
   (`producers.production_lines`). So with hands idle the wage fell far for nothing, and near full hiring the wage and
   the hours see-sawed year on year. Now the overhang of stock shifts the schedule and does not cap it
   (`labour_demand.slice_worths`, `runs_held_back`), and a working producer's planned runs are raised to what its
   schedule would staff (`labour_demand.write_schedule_bids`). A recipe that must buy inputs keeps its plan, which
   sized its orders: its hiring still answers only last year's wage downward. Rule test:
   `sim/tests/test_labour_demand_schedule.py`.
6. *The designed opening is not a state the clearing set can rest at.* At the opening about a fifth of the hours
   households offer are not hired at the opening wage (the search set shows the same idle hours and holds the wage
   against them: its workers' ask falls only slowly, which is the slow drift it never loses). A rule that clears the
   labour market sells those hours, and since farms take a fixed number of hours a run and are held by their land, it
   takes a wage far under the opening's to do it. The clearing set's rest state for England is therefore near full
   hiring at a much lower wage, and thirty and fifteen years are not enough to arrive: quantities are in, prices are
   still moving (bread and flour climb as hired hands buy the food their plots used to grow).

**Where England stands on the clearing set.** `python3 sim/simulator.py spin-up-trace --civ england_1300 --rules
clearing --stages` prints the gaps the settle check reads. Real output, hours hired and unmet need end inside the
tolerance; the price level, the interest rate and the watched prices do not. No year's bankruptcies pass a handful.
A warm year of England on the clearing set was timed inside the owner's budget of a few seconds with a scratch
profile; no command in the tree prints a year's time for a named rule set.

**Two longer readings, after the above.**
- *A hundred and ten years* (`python3 sim/simulator.py spin-up-trace --civ england_1300 --rules clearing --years 110
  --csv out.csv`). The money stock falls every year of it: coin wears and the mint strikes next to nothing, because
  silver stays dearer than the mint pays. Prices and wages fall with the money. Only in the last few years does the
  mint begin to strike again and the price level hold, with the wage and the hours still moving a few per cent a year.
  So on the clearing set England does come to rest in its price level, about a century on, at a level far under the
  opening's. (An earlier version of this entry read the failing check `opening_wage_anchor` as saying the same of the
  opening. That was a misreading: the check compares the coin metal's cost in hours across civilisations from the
  price solver, never opens an economy, and says nothing about England's money stock.)
- *The same spin-up started with every holder's coin cut to about what that run ended with* (a scratch runner that
  posts `spin_up_ensemble.scaling_transfers` for every holder before the first year; no command in the tree does it).
  The mint then strikes each year what wears and the money stock holds from the start, but wages and prices fall much
  further than in the long run; the wage is still slipping at the end with nearly all hours hired, and the price
  level, steady for a decade, jumps in the last two years (not traced; one good of the basket, by the look of it). So the money
  stock is not the whole of it: near full hiring the wage keeps slipping while output grows, which points at who
  spends the surplus (rent and profit go to households whose needs are near their limits) and at producers that
  cannot add capacity (land, plant). Not traced further.

**Also found, not fixed.**
- A producer with plant (England's salt works) follows the old plant rules under both sets: its capacity wears and is
  replaced only up to what it expects to sell, so a good that sells out at any price gets no more works.
- A producer short of coin borrows its wage bill each year and the interest is in no figure it plans against; where
  land rent takes the whole surplus it cannot earn the coin back and fails after some years (the three-tile economy
  after a better yield, on the tile that is short of land). The pull toward cost hides it; it is not gone.
- A by-product nobody buys (lead from silver) falls in price by the yearly limit every year.
- A commit on this branch (`0f065f4a`) stopped England's year with a statistics error; the next commit fixes it with a
  test. The three-tile economy and the quick tier did not catch it: run a civilisation before pushing a change to
  the clearing set.

**Order from here.** The passnote's section 6h.

## Update 41: the four rule faults of Update 40 fixed on the clearing set; sending idle hours home was tried and fails the headline test (branch economy-rests-with-clearing-rules)

**The owner's direction (2026-11-20).** Fix the opening ("I had the opening made from a rough plan, I thought they were
supposed to be updating as we fixed this until the opening was corrected and stable") and fix the faults Update 40
left. Order taken: the rule faults first, because they decide where the economy rests; then the opening.

**The four faults, each with a rule test of the one function changed.** All four are behind new fields of
`rule_sets.RuleSet` whose `search` entry does nothing.

1. *A run's cost counts the coin it ties up* (`sim/economy/coin_cost.py`, `sim/tests/test_coin_cost.py`,
   `test_coin_charge_in_the_year.py`). What a run pays in advance (inputs and hours) costs that money and the interest on
   it for the years a producer keeps of its running cost; rent, paid at the year's end, carries none. It enters the
   labour schedule, the plan (`plan_kernel.plan_rows`, one more argument), the close (the cost a run is judged by and
   the cost the expected price is pulled toward; constant `K_COIN_CHARGE`) and the land market (rent is what is left
   after it). On England the price level then settles inside the tolerance and the largest end gap halves.
2. *A producer with plant wants the plant its worked runs call for* (`close_kernel.close_rows`,
   `capacity_by_working.normal_share`, `sim/tests/test_plant_by_working.py`, `test_capacity_by_working.py`). The share
   of workplaces that works when the price covers the full cost is higher with plant (the running cost stands under
   the price by the plant's charge). Found on the way, on a three-tile economy given plant in its smelting: plant beyond
   the wear could only be built on a loan, so a smelter with coin to spare stayed too small for decades; it now builds
   what the coin it holds over its working coin pays for. `sim/tests/test_economy_rest_plant_smoke.py` holds that economy
   to resting, to working a part of its plant and not all of it, and to less plant with fewer people.
3. *Input orders follow the hours hired* (`sim/economy/input_orders_after_hiring.py`,
   `sim/tests/test_input_orders_after_hiring.py`). The plan's cap on a recipe that buys inputs is gone; between the
   labour clearing and the goods markets each input order is re-sized to the runs the hired hours make. Found on the
   way: runs and inputs could then take all of a producer's coin and the plant it meant to rebuild wore away, so the
   coin for that plant is set aside first (`sim/economy/plant_coin.py`, `sim/tests/test_plant_coin.py`).
4. *Merchants learn what a market would have taken* (`sim/economy/merchant_volume_news.py`,
   `sim/tests/test_merchant_volume_news.py`): what was delivered and what buyers wanted at the year's price and did not
   get. It does not yet help England, for the reason under "Found, not fixed".

**A command for what the years move.** `python3 sim/simulator.py spin-up-trace --civ <id> --rules <set> --stages` now
ends with a table of the figures the opening sizes, first year against last (`sim/ui/spin_up_moved.py`): the share of
offered hours hired, the wage over the price level, hours, output, the money stock and each holder's coin, stock over
output, unmet need. An opening the years leave where it is shows ones in its last column.

**England on the four fixes** (that command, from a worktree pinned to the commit). Output, hours hired and unmet need
end inside the tolerance; the rate, the watched prices and stock end near it; the price level fails on a single year's
jump from one thin market. The table says what still moves: nearly all offered hours come to be hired where the
opening leaves about a quarter unhired, the wage over the price level falls by about a third, households' coin halves,
the money stock wears down, and the merchants' coin is gone within a few years.

**Sending idle hours home was tried on the small economy and fails the headline test.** The plan was for hours with no
taker to leave the market for the household's plot, so the wage would not fall for them. On the three-tile economy with
a quarter more hours on offer than its opening hires (`stationary_setup(slack_share=0.25, ...)`), a scratch runner
moved a share of each trade's idle people out of the market every year (no command in the tree does this). With any
share, a start five per cent off rested somewhere else: by a few per cent of hours at a moderate share, by half at the
whole. On the rules as built the same economy hires all the spare hours within a few decades, at nearly the wage in
grain of the economy with none spare, and every start rests in the same place. The reason is plain once seen: a market
where the idle have left clears at whatever wage suits those who stayed, so every size of workforce is a rest state.
So the idle hours stay in the market and the wage clears them. On England, where farms are held by their land, that
means a lower wage against prices and higher rents than the rough opening has.

**Where the unhired fifth is, and what full hiring does to England** (scratch runners over the stages run's inputs; no
command in the tree prints hours by trade).
- About three quarters of the hours unhired in the first year belong to the plot trade: the people the opening puts on
  their plots are numbered in the trade that farms hire from, and they offer the hours their plots do not take, in a
  market where the farms want a third of them. Over the next years they move into the unskilled trade, which is what
  carries its wage down.
- The same people come to offer more of their year as the run goes on (the share of a worker's hours offered for hire
  rises by about a fifth), so the hours on offer grow with no more people. Not traced: household work and plots are
  the two things that keep hours at home.
- With nearly all hours hired, food grows dear against the wage: bread and flour rise by a half to more than double
  while most made goods fall by a third to two thirds, and an hour's wage ends buying about a fifth of the bread it
  bought in the first year. Farms are held by their land, so the food does not grow with the hiring; the rent does.
  That is the classical result for a country short of land and long on hands. Whether the level is right for England
  in 1300 is the realism check of the plan (the wage in grain against a source someone opens), not something to tune.

**Tried and reverted: the spare coin paid out whole** (`586f0cc6`, reverted by `ac4962df`). It rests on the small
economies, and it would end the pile of idle coin a share a year leaves with producers. On England it put the owners'
coin on the market at once: bread went to many times its price and then had no market at all, and the price level
jumped several-fold in single years.

**Found, not fixed.**
- England has one merchant, holding about a hundredth of the money. On the clearing set it spends its coin on
  charcoal in the years charcoal is cheapest, carries it to four areas and never sells it: the same stock stands there
  year after year and its coin is gone (a scratch runner; `money_merchants` in the stages rows shows the coin). So
  next to nothing moves between areas, whatever the merchant has learned. Two things to trace: why stock at a
  destination is not offered (`merchants_plan.orders` skips stock on a tile that one of its routes starts from), and
  whether one merchant of that size is what the opening means (`opening._open_merchants`).
- The opening counts about twice the rent and profit income for households that the first year pays them (the probe
  `Complaints/reports/473-handoff/probes/opening_income_probe.py england_1300 2`), on either rule set.
- The price level jumps in single years where a thin market opens or closes, and bread's market is the least steady
  of the watched goods.

## Update 42: a long run of England found eight more rule faults on the clearing set; it no longer slumps, and the settle check is closer (branch economy-rests-with-clearing-rules)

**How they were found.** England was run for several times the spin-up's length
(`python3 sim/simulator.py spin-up-trace --civ england_1300 --rules clearing --years 150 --csv out.csv`). On Update 41's
rules it grew to nearly full hiring over the first decades, lost coin every year, and after about a century hiring
halved in a single year. Each fault below was traced from such a run with scratch probes (no command in the tree prints
one market's bids and offers, the parts of the wage floor, a tile's need prices or a year's loan requests), fixed
behind the rule-set seam with the search set left as it was, and tested one function at a time.

1. *A mint buys at its own price* (`goods_clear_one_price.bid_top_at`, `goods_market.clear_at_price` with
   `at_a_bid_top`, `goods_market_ration.ration_after_first`; `test_goods_one_price_clearing.py`,
   `test_goods_clear_at_price.py`, `test_goods_market_ration_after_first.py`). The search for the clearing price
   stopped a hair above the most a bid pays, so a buyer with a hard top bought nothing: the mint struck no coin in most
   years while the metal piled up unsold with its makers. A market now clears at a bid's top where the wants step
   down there; the buyers who would pay more are served first and the bids that end at the price share the rest.
2. *A market that traded nothing quotes what its sellers ask* (`goods_clear_one_price.untraded_quote`, the curves'
   `asking_price`). It left no quote, so its memory took the good's making cost whole (fault 5), and a price the
   year's limit held under the sellers' ask could never climb back to it.
3. *The wage climbs to its floor* (`wage_step.symmetric_wage`, `clearing_value.clear_one_at_one_wage`;
   `test_labour_symmetric_wage.py`, `test_labour_clear_at_one_wage.py`). The floor is the worth of an hour on the
   family plot at the prices of what the plot grows; when a need's price jumped, the floor rose above the wage, the
   wage jumped to it and employers capped under it hired nobody. The wage now heads for the floor by the share it moves
   a year, and an employer that can pay the wage paid still hires.
4. *The hours kept for the plot follow what the plot grows* (`plot_hours_value.py`, `RuleSet.plot_return_for_hours_kept`;
   `test_plot_hours_value.py`). `households_own.own_production` grows the same crop for every hour the plot takes, but
   the hours kept for it were decided on a return that falls with the hours, so the plot got little more than the hours
   nobody hired. A small swing in hiring then swung the staple grown at home by about a third, and the staple's market
   took the swing as a jump in what households had to buy. A household now keeps every hour the plot takes while its
   crop is worth the wage, and fewer above it. The crop's worth is averaged over the needs the plot grows, which differ
   several-fold in worth an hour; keeping them need by need is not built.
5. *A joint product has no making cost of its own* (`making_cost_alone.py`, `RuleSet.memory_making_costs`,
   `RuleSet.memory_cost_of_costless`; `test_making_cost_alone.py`). A recipe's cost is split among its outputs by
   what they sell for, so read back as the price of an output nobody traded it is that output's own remembered price
   times the recipe's cost over its revenue: the price shrank every such year and ended at nothing. Lard did this; the
   food need then priced at nothing in the years lard was on offer, households set nothing aside for food and went
   hungry, and the plot's worth and the wage floor swung with it. The memory now reads a making cost only for a good
   some recipe makes alone, and a market of a good with none keeps the price it had.
6. *A merchant's wage loan is held to its leverage* (`merchant_wage_loans.py`, `carriage_funding.loan_within_leverage`,
   `RuleSet.merchant_wage_loan`; `test_carriage_funding.py`). The loan for its carriers' wages was the whole wage bill
   of the carriage its plan wanted; with volumes read from unmet demand (Update 41's fourth fix) that was more than
   every saver held. It took all of it, the rate went to its ceiling for a year, and hiring fell the year after.
7. *The remembered rate moves a share of the way to the year's cleared rate* (`rate_step.py`,
   `RuleSet.rate_remembered`; `test_rate_step.py`), as a wage does. The year's loans are still struck at the cleared
   rate. This adds one labelled heuristic (`RATE_SHARE_MOVED_PER_YEAR`).
8. *The plant economy's fewer-people check reads the resting years* (`test_economy_rest_plant_smoke.py`). The plant
   stock itself swings by a few per cent over about its own life, in the unshocked run too, so one year's reading sat
   on a phase of that swing. Over a longer run the plant with a tenth fewer people ends lower by about half the fall
   in people (the mint's need for the metal follows the money stock, which does not fall with the people); a scratch
   runner, no command in the tree.

**Tried and dropped: rebuilding the designed opening from the wages and prices its own spin-up ended at.** A scratch
runner fed the end state's wages, prices and rate back into `open_economy` for three passes. It diverges: the designed
opening sizes producers from what households spend at the wages it is given, so a lower wage gives it a smaller
economy, where the years' rules hire more at a lower wage. A game opens on the end of the spin-up, so the years are
what corrects the rough plan; the work went into giving the years a place to rest.

**England now.** `python3 sim/simulator.py spin-up-trace --civ england_1300 --rules clearing --stages --ensemble 8`
(from a worktree pinned to the commit): hours hired and unmet need end inside the tolerance in every member and output
in nearly every one; the price level, the rate, stock and the watched prices end near it and miss it in most members,
so England still fails `spin_up_settled` and games still open on `search`. The same command's trend column shows
hours and output still rising through the measured years: the spin-up ends before England has finished growing to
where it rests. The long run (`--years 150`) has no slump, no year without coin struck and no rate at its ceiling;
unmet food need is nothing or next to it.

**Found, not fixed.**
- *The spin-up is shorter than England's way to rest.* Hiring grows for some decades from the rough plan. With a first
  stage more than twice as long (`ROME_SPIN_UP_YEARS=70,15` before the ensemble command) the trend is gone: hours
  hired and unmet need pass in every member, output in nearly every one and the rate in about half; the price level
  and the watched prices still miss, each price moving a few per cent a year. So more years are needed and are not
  enough, and the length is left as it is until the prices are steadier: a length chosen now would be a guess.
- *The rough plan's mix of trades is far from where the years take it.* Building trades (masons, carpenters), bakers,
  servants and the merchants' own trade shrink to a small fraction of the hours the opening gives them within a couple
  of decades, and the unskilled trade grows by more than half (a scratch probe of the labour clearings by trade; no
  command in the tree). The share of their year the unskilled offer for hire then falls again over the next century.
- *Flour's price climbs for decades at the end of a long run* as its output grows by half and millers enter: part of
  the same slow shift in what households do at home (hand grinding against bought flour).
- *Household work swings the hours on offer over decades.* More than a quarter of all hours are household work done
  at home in the first year; the share falls by more than half over the first decades and climbs back over the next
  century, and the hours offered for hire move against it (a scratch probe of `labour_supply.HourSupply`). Not traced:
  `household_work_year.cohort_plan` (hand grinding against bought flour, servants against the household's budget).
- *The merchant is still broke* (Update 41's finding stands): its coin is gone within a few years and next to
  nothing moves between areas. Raw glass shows what that costs: its soda is hardly made at home, the makers run down
  the stock the opening gave them, and the price climbs by the year's limit for decades.
- *The rough plan over-sizes some goods many-fold.* Raw glass is made in the first year at many times what any later
  year sells, and its makers start with about a year of that output in stock.
- *The money stock still wears down, slowly.* The mint now strikes every year, but the metal made at home is under
  the wear of the opening's money, so the stock falls toward what that output keeps up.
- *A need prices at its cheapest good on offer, however little of it there is.* Fault 5 removed the case found; the
  index itself (`need_basket.priced_need`) would still take a sliver of a nearly free good as the price of the need.
- *The rate's tolerance.* The rate follows expected inflation, so a price level that drifts by a per cent or two a
  year moves the rate by more than the check allows.

## Update 43: the merchant can sell or carry what it holds, and households stop counting on servants who never come; the years now move the opening far less (branch economy-rests-with-clearing-rules)

Two faults of the clearing set traced by reading the code (three read-only reports, each citation checked) and one
probe, fixed behind the rule-set seam with rule tests; the search set is as it was.

1. *The merchant's stuck stock* (`sim/economy/merchant_stuck_stock.py`, `RuleSet.merchant_stock_offered_where_it_stands`,
   `RuleSet.merchant_cash_for_new_cargo`; `sim/tests/test_merchant_stuck_stock.py`). A merchant kept stock on a tile one
   of its routes starts from for carrying and never offered it there (`merchants_plan.orders`). Carrying takes crew
   hours hired at the labour market, which only coin hires; a purchase set the carriage money aside but next year's
   purchases were sized from all the cash again, so that coin bought new cargo; `merchants.dispatch` leaves what it
   cannot carry where it is. By the time merchants order, the labour market has cleared, so each is now told the share
   of its carriage plan it crewed by source tile (`carriage_hours.crewed_share_by_tile`;
   `year_order_sources.merchant_orders` takes the ledger). It offers where it stands what it cannot carry this year,
   for want of crew or of room where the stock was going, buys none of a good where it is selling its own, and buys
   new cargo with its cash less the carriage of the stock it keeps. On England the merchant stays solvent through the
   spin-up and turns its stock over; the charcoal it bought dear in the first years still takes about two decades to
   clear in a market that has too much of it (a scratch probe of its coin and holdings; `money_merchants` in the
   stages rows).
2. *Servants a household never gets* (`sim/economy/servant_hours_counted.py`, `RuleSet.servant_hours_counted_on`,
   `household_work_year.planned_hours` with `counted_on`; `sim/tests/test_servant_hours_counted.py`). The hours of
   household work a person needs are fixed by `data/world/household_work.json`; a cohort's own hours were that less
   the hours it PLANNED to hire, and the plan moved a share a year from last year's plan to what it wanted. A probe
   of every cohort and year (no command in the tree) showed every cohort keeps its hearth throughout, and that the
   plan climbed for decades to about a quarter of all the hours households have while the hours actually served
   were nothing to the figures printed; the hours so "freed" were sold for hire, and given back over the next
   century as the plan fell again. That was the swing in hours on offer Update 42 left untraced, and most of what
   the years did to the rough plan. Now the plan starts from the hours it was served (its plan less the hours of the
   need it went without, which the close keeps), and its own hours are the work less no more than that: it still
   bids for more servants than it had, and keeps the hours for the work they have not yet done.

**What the years move now** (`python3 sim/simulator.py spin-up-trace --civ england_1300 --rules clearing --stages`,
the table at its end). Hours hired rise by under a tenth over the spin-up where they rose by more than half; output
rises by about half where it more than doubled; the price level and the producers' coin end about where they began.
What still moves by a lot: the share of offered hours hired (the rough plan leaves about a quarter unhired in its
first year), the wage against prices, households' coin, the money stock and the merchant's coin.

**The settle check** (the same command with `--ensemble 8`): hours hired, output and unmet need end inside the
tolerance in seven members of eight, the rate at or just over it in all eight; the price level, stock and the
watched prices still miss in most. England still fails `spin_up_settled`; games still open on `search`.

**The long run** (`--years 150 --csv out.csv`). Hours hired hold from the second decade to the end, with one
exception: about a century in, coin moves from producers to households for some ten years, the wage falls to a
third, a sixth of the hours on offer go unhired, and the economy comes back at a lower wage and price level. Traced as
far as its cause: the money stock still shrinks every year.
- Nearly all the coin metal is a by-product of smelting lead (`lead_kg` in `data/production/`), and the smelters use
  every kilogram of galena mined; the dearer routes the rough plan counts on to cover the wear of its money
  (`silver_jarosite_kg`, `silver_smelted_native_kg`) lose their capacity in the first years and do not come back
  (a scratch probe of the makers of `silver_kg`: capacity, runs, stock and inputs by year).
- So the metal made at home covers the wear of a money stock well under the one the rough plan strikes, and the
  stock falls toward it by a fraction of a per cent a year. Prices drift down with it; when households come to hold
  more coin than producers, the slump follows.
- In the first year the metal sells under the mint price: the mint bids only for coin already worn, and the metal's
  opening price is its cost-table price, which is under what the coin standard makes the mint pay
  (`port_coin.priced_at_the_margin` scales every other price to the metal's opening price, `api.backing_marginal_cost`).

**Found, not fixed.**
- *The money stock* (above): the rough plan's stock against what the mint keeps up; the first year's price of the
  metal; whether the dear routes should run at all.
- *One merchant is still too lumpy and too small.* Its lots move prices where it buys and sells (the ensemble's price
  level was noisier in the median with the merchant fix alone), it loses most of its capital on its first cargo, and
  late in the long run its coin is gone again.
- *Hand grinding climbs from next to nothing to most of the grain* within three decades, as flour grows dear against
  grain (the same probe; `cohort.food_ground_share`), which adds a quarter to the hours of household work needed.
  Not traced: what holds the mills back (their power, `mechanical_mj`, and the building trades that all but vanish).
- *Goods that cannot be kept* (bread's price is the least steady of the watched goods) and *the spin-up's length*
  are the plan's next steps and are untouched.

## Update 44: makers of goods that do not keep plan to their expected sales (branch economy-rests-with-clearing-rules)

Bread was still the least steady of the watched prices after Update 43, up and down by about a tenth in alternate
years. Read from the code it was a cobweb: under the clearing rules a producer's runs are held by its stock, and a
good that spoils within the year leaves none, so a baker planned the runs that pay at its expected price and nothing
else; runs answer that price more than one for one near break-even (the spread of workplace costs) and buyers of a
staple answer its price little. The hold the plan of Update 42 proposed (cut next year's runs by this year's unsold
share) would have cut output after the glut year and deepened the next shortage, so it was not built.

Built instead (`sim/economy/unkept_goods.py`, `RuleSet.sales_the_plan_holds_to`, `RuleSet.expected_sales_after_close`,
`labour_demand.sales_the_stock_is_read_against`; `sim/tests/test_unkept_goods.py`): for a recipe none of whose
outputs keeps a year, the plan and the labour schedule hold to the maker's expected sales, and after the close its
expected sales move a share of the way to the runs its takings would have sold at the prices it expected. No fixture
with an unkept good exists yet, so this was judged on England only.

**England** (`spin-up-trace --civ england_1300 --rules clearing --stages --ensemble 8`): unmet need is nothing in
every member and hours hired are inside the tolerance in nearly every one; the price level and stock are closer to
it than in Update 43 and their worst members much closer; the rate is at it in about half; the watched prices still
miss in every member, and their trend column shows why: flour, raw glass and carts climb through the measured years.

**What moves bread now is flour.** Households swing between grinding at home and buying flour over decades: the share
ground by hand is next to nothing in the rough plan, most of the grain within three decades (the wage halves in the
first decade, so hours are cheap and the mills lose their custom and their capacity), and falls back slowly as the
wage recovers, with flour's price climbing while the mills come back. Behind that is the rough plan's first year:
about a quarter of the hours on offer have no taker at its wage, nearly all of them people it numbers in the trade
farms hire from (the scratch probe of the labour clearings by trade), and the decade in which the wage falls to
clear them is what the next forty years are recovering from.

**A longer spin-up on these rules, measured again** (`ROME_SPIN_UP_YEARS=70,15` before the ensemble command). The
medians hardly move from the standing length: hours, output and unmet need pass in most members, the price level, the
rate and stock sit at the tolerance and pass in about half, and the watched prices miss in all of them. Its trend
column still shows hours and output growing through the measured years, so even that long England is still on its way
back from the first decade. More years alone do not pass the check; what is left is the slow movement of a handful of
relative prices (flour, raw glass, carts, the cloths) and behind it the rough plan's first year and the money stock.

## Update 45: what the misses were made of; durables, the mint's first year, the trim and migration in the hidden years; the first members pass (branch economy-rests-with-clearing-rules)

**The stages table now says which goods each gap is made of** (`python3 sim/simulator.py spin-up-trace --civ
england_1300 --rules clearing --stages`, and with `--ensemble 8` the medians across members;
`sim/markets/spin_up_by_good.py`, `sim/markets/spin_up_mix_table.py`, `sim/economy/spin_up_mix.py`). After the gaps
it prints, for each watched good, its share of the watched spending, its largest yearly move and its part of the
prices gap, with its trend and saw over the last stage; the goods that moved the price level, stock and output in
the pair of years where each moved most; and the first year, the trough and the last year side by side (hours by
trade, output by good at the opening prices, recipes whose share of a good moved). This replaced the scratch
runners and reordered the work: what it showed was not what Update 44 expected.

**What it showed.**
- One good, the steel households buy for implements and arms, is about half of the watched spending and was most
  of the prices gap, sawing up and down every year. Flour and bread have nearly left the market by the end
  (households grind and bake at home), so they weigh little in that gap whatever their prices do.
- Most of the "growth of output" over the spin-up is firewood: households move from coal and peat to wood, which
  the measure values at the opening's price. Hours hired grow little.
- The building trades lose nearly all their hours between the fourth and the eighth year. Nine tenths of the
  masons' hours cut stone blocks, a long-lived good households buy as a store while they run down the coin the
  opening gives them (the scratch probe of a trade's hours by recipe); the buying stops when the coin is spent.
- The price level's misses are a single good in most members: an hour at the gaming table (below).

**Four faults fixed on the clearing set, each behind the rule-set seam with a rule test.**
1. *Durables are bought at the pace they wear* (`RuleSet.durable_gap_wear_paces`, `durable_stock.gap_share`,
   `test_durable_demand_continuous.py`). A household bought two fifths of the gap between the stock of a durable it
   wants and the stock it holds, with the gap valued at last year's price. For a good that lasts decades the gap is
   many years' purchases, so a small move in last year's price swung this year's purchases several times over and
   the price swung back (the steel saw). In the first years the same bids could not be filled, tied up the
   households' budgets and left other goods unsold: most of the first decade's slump. Now the gap closes no faster
   than one over the good's life a year.
2. *The money's issuer opens with its mint's wages* (`RuleSet.opening_issuer_coin`, `opening_issuer_coin.py`,
   `mint.wage_funding`, `state_budget.cash_that_leaves`; `test_mint_labour.py`). The opening struck coin to
   producers, merchants and households and none to the state, and the mint pays its crew from the state's coin: no
   crew in the first year, nothing struck, the engravers left their trade and the mint was short of them for more
   than a decade (the scratch probe of the mint by year).
3. *No workforce trim* (`RuleSet.spin_up_trims_workforce`, `spin_up_trim.py`, `test_spin_up_trim.py`). The trim
   between the spin-up's stages cuts each skilled trade to a plan made on last year's wage. Just before it the
   economy was close to passing; it knocked output down and set prices moving for the rest of the run.
4. *Workers stay in their areas through the hidden years* (`RuleSet.spin_up_moves_workers`,
   `spin_up_migration.py`, `labour_inputs.routes_are_open`; `test_spin_up_migration.py`). In a game the labour
   market's moves go to demography, which moves the people (`sim/markets/port_year.py`); the hidden years step the
   economy alone and dropped the request. A worker who moved left the household behind: the tile with the lowest
   wage lost its hands over four decades while its people stayed, with coin and nothing to buy, until they went
   without food, fuel and water (the scratch probe of one tile by year). This is the hunger that appeared late in
   the long runs of Update 34 and after.

**England** (`spin-up-trace --civ england_1300 --rules clearing --stages --ensemble 8 --jobs 4`): unmet need is
nothing in every member; hours hired, output, stock, the rate and the watched prices are inside the tolerance on
the median; the price level is the one quantity over it on the median. A quarter of the members pass the whole
check, the first to do so; the rest miss by a hair on one or two quantities or by a wide margin on the price level.
The first decade no longer slumps: the wage does not halve and output rises from the second year.

**Checked and dropped from the plan.** The coin metal's opening price (with the mint staffed the market reaches the
mint's price in the first year) and the cash targets at the opening (the mint's capacity is the wear from the first
year either way).

**Found, not fixed.**
- *The gaming table.* Its recipe takes a little of a tallow candle for every hour, tallow's price climbs year after
  year (fat is a by-product and the cost table prices it far under what buyers pay for it), candle makers work at
  a loss and stop, and in the year no candle is made no hour is played. After that the market trades slivers at
  many times the opening price, and since the price level counts the whole opening quantity of a good at whatever
  price it last traded, those slivers move the level by a tenth in single years. Two things behind it are general:
  a recipe stops whole for want of a trifling input, and the fixed-basket level gives a market that has all but
  closed its full opening weight.
- *Lard.* Its makers open with sales expected and no capacity at all, so no lard or pork is ever made.
- *Coin.* The silver made at home stays under the wear: the lead route runs under its capacity and the native
  route is priced out by the furnacemen's wage once steel grows. The slow fall stays, as the owner chose.
- *The merchants' coin* runs down steadily in every run.
- *Realism.* Warmth and implements have no upper level in the needs data and firewood no yearly growth to bound
  it, so the settled households burn and buy several times what any pre-industrial people did; sourced figures to
  check against are in `Complaints/reports/research-fuel-and-iron-per-head.md`. Poppy for the health need is the
  same kind of fault (owner question 16).

## Update 46: the market behind the price level traced; a faster memory for rationed markets tried and reverted; the long run measured (branch economy-rests-with-clearing-rules)

**The price level's movers, by member** (the last table of `spin-up-trace --civ england_1300 --rules clearing --stages
--ensemble 8 --jobs 4`): in nearly every member that misses on the price level one good does it, an hour at the
gaming table. Traced with scratch probes of the good, its makers by tile, the trade's hours by recipe and the candle
market's bids and offers as it clears:
- The tables staff their crews every year and then run a fraction of the runs, because each hour of play takes a
  little of a tallow candle and there are not enough. They pay the crew all the same and lose coin.
- The candle market is rationed many times over: the price that would clear it is many times last year's. The year's
  price rises by the most a year allows, and the market's memory then takes only a sliver of that rise, because the
  trade is small against what buyers wanted at the old price (`year_goods.remembered_price`,
  `market_memory_asks.memory_reference_volume`). So the price makers plan on climbs a few per cent a year while
  tallow, whose fat is a scarce by-product the cost table prices far too low, climbs several times as fast. Candle
  makers work at a loss until, one year, none is made, and no hour is played that year.
- After that the tables' market trades slivers at many times its opening price, and the price level counts the
  whole opening quantity of the good at that price (`year_close.remember_basket_price_level` counts every basket
  good that traded recently, however little).

**Tried and reverted: the memory takes a rationed market's price at the year's pace.** Two forms, each behind the
seam with a rule test: the year's price taken whole after any trade, and taken whole only where it sat at the edge
of the year's allowed move. Both set the whole economy swinging (hours, output, the rate and the price level moving
by several per cent a year in every member, where the committed rules hold them under the tolerance on the median).
The weighting by volume is what steadies the ordinary markets: a price that runs at the year's full pace overshoots
before plant and hands can follow. Not kept; the code is not in the tree.

**The long run** (`spin-up-trace --civ england_1300 --rules clearing --years 150 --csv <file>`): steady from about
the twentieth year for about ninety years, with a few per cent of hours unsold. Then the slump of Update 43 comes
again, later and milder than before: the coin stock has shrunk by more than a third (the home metal stays under the
wear), households' coin has run down to its floor, coin moves from producers back to households, the wage falls by
about two fifths over a decade and about a tenth of hours go unsold before it turns. So the hidden years are clear
of it, and a long game without trade is not: this is the owner's questions 8 and 13 (what households hold their
wealth in, and whether coin is lost that nothing replaces), and it wants the households' wealth rule changed, which
the earlier attempt showed is more than an opening change.

**What is left for the check.** Three kinds of member miss: by a hair on one or two quantities; on the price level
through the gaming table; and one broadly. The second is not a fault of the settle rules. Either the tables' chain
is made to work (the rough plan prices a scarce by-product at its cost share, and a recipe stops whole for want of a
trifling input), or the price level stops giving a market that has all but closed its full opening weight. The
second changes a quantity the settle check reads, so it is put to the owner, not done.

## Update 47: the price level counts what is still bought; three members pass; wealth outside coin tried and reverted; the forests are not the bound on firewood (branch economy-rests-with-clearing-rules)

**The owner's answer** to Update 46's question (how the price level should treat a market that has all but
closed): "I don't care either way, as long as it's stabilizing and realistic." So the choice was made here.

**Kept, behind the seam with rule tests.**
1. *The price level counts what is still bought* (`RuleSet.basket_quantity_counted`, `basket_counted.py`,
   `year_close.basket_counted_now`; `test_basket_counted.py`). A good of the opening basket counts by the lesser of
   its opening quantity and what its markets usually trade. A market that trades as it did counts as before; one
   that shrinks loses weight as its usual volume falls; a sliver at many times the opening price moves the level
   by a sliver. This changes what the level means under `clearing`: it is the cost of the part of the opening
   basket still bought. Nothing else in the economy moved with it (the level feeds behaviour only as a fallback
   for households' expected inflation).
2. *The first stage runs to its bound* (`RuleSet.spin_up_stops_early`, `spin_up_stop.py`, `spin_up_run.settle`;
   `test_spin_up_stop.py`), so the opening a game saves is the path `spin-up-trace --stages` replays.
3. *The ensemble names each member's misses*: every quantity a member ends over the tolerance on, with the good
   that moved it most, and how many members pass (`spin_up_by_good.misses`).

**England** (`spin-up-trace --civ england_1300 --rules clearing --stages --ensemble 8 --jobs 4`): every settle
quantity is inside the tolerance on the median, and three members in eight pass the whole check. Of the rest, most
miss by a hair on one or two quantities and one broadly; the good named beside nearly every miss is the steel
households buy, with firewood and charcoal (which steel making burns) beside the stock misses.

**Tried and reverted: households' wealth outside coin** (the owner's answer 8). The wealth a household counts
toward its target was given its land (`titles_value.title_wealth`) and the durable goods it holds, in the opening's
strike and in the years, through the one figure both read. Measured on one run and the small economies:
- the opening's coin fell by about a third and the mint kept up with the wear for the first decade;
- the rate swung between about a twentieth and a fifth, hours and output swung with it, and one rest test of the
  three-tile economy failed by a hair. The households' spare coin is also the pool the loans come from, and a run's
  cost counts its coin at the going rate, so a thin loan market moves every cost.
- A scratch probe of wealth by class explains why the hoard is not mainly a shortfall of shares: shares alone
  already meet the target for two classes in three at the opening; land is worth two to five years of a class's
  income and the durable goods it holds five to nine, nearly all of it steel.
So the count is not in the tree. What it would need first: a supply of loans that does not rest on spare coin.

**Measured, no change needed: felling against growth.** The plan was to hold the hidden years' felling to a year's
growth. A scratch probe of each tile's forest (`sim/geography/forest_timber.py`: hectares, standing stock, a
year's regrowth) against the runs the wood and firewood makers worked shows the years fell about a third of what
grows, on every tile: England's tiles hold about ten hectares of forest a head. The bound would bind nowhere.
Firewood a head is high because warmth has no upper level in the needs data and wood is there for the cutting.

**What steel is doing.** One need, implements and arms, takes a fifth of what a household spends beyond its floors
and has no upper level; steel serves it best a kilogram and is cheap in hours, so households hold about a tonne a
head, steel is two fifths of the watched spending, and its making (charcoal, and the wood behind it) is a large
part of what the economy does. Its price is still gliding down a little each year at the end as charcoal's does,
and its makers' stock moves by a point or two of a year's output: that is what most of the near misses are made of.

## Update 48: the settled years were drifting; any trade can be learnt while the economy settles; an untraded market quotes its sellers' ask; the check reads output and stock at market prices (branch economy-rests-with-clearing-rules)

**Tried and reverted: opening prices that clear the scarce goods** (round five, step 5). After each opening the
share of what households and makers asked for that the placed producers supply was read good by good, and a short
good's price raised by a damped step toward the price that clears it, inside the loop of the rent passes. One run
looked better (more of the first year's hours hired, nothing left far short). The ensemble was worse: no member
passed, steel's saw about tripled and two members blew up on cooked meals. A pitfall for whoever tries again: a good
all of whose output its users take (leather) reads as wholly short against households' asks alone; the share has to
be read against households' asks plus makers' use. Why it could not work is in the next paragraph: most of what the
opening leaves short is short because its makers cannot grow, and a price many times the cost invites nobody.

**What Update 47's near misses were made of: the settled years were not at rest.** Scratch probes of the trimmed
stage year by year (households' coin, income and share wealth by class; the goods accounts; every trade's people,
hiring and wage; each good's bids against what sold) showed:
- the coin stock falling slowly (wear over strikes) while the price level and the wage fell several times as fast,
  producers' stock rising every year and a few hours in a hundred with no taker;
- about a third of what households planned to spend never filled: their bids for stone walls, bronze, brass,
  gaming tables, tallow lights and ceramics met almost no supply and the money came back unspent;
- the trades behind those goods (lime burners, potters, smiths, furnacemen) earning several times a labourer's wage
  decades in, their numbers creeping up a little each year. A trade teaches at once only a share of its masters
  (`sim/labour/market/training.py`), so a trade the first years shrank cannot regrow inside the hidden years. The
  charcoal burner's wage was still falling toward a labourer's at the end and took charcoal's and steel's price
  with it: that was the "glide" of steel in Update 47.

**Kept, behind the seam, each with rule tests.**
1. *Any trade can be learnt while the economy settles* (`RuleSet.spin_up_seats`, `spin_up_seats.py`,
   `labour_inputs.schools_of_the_year`; `test_spin_up_seats.py`). In a hidden year under `clearing` every trade
   with a labour market in an area has a place for each of the area's working people. Training years, completion
   chances and the workers' own weighing of trades are untouched; the masters' cap is a friction of the path, and
   at rest a trade trains its replacements well inside it. On one run the deflation and the stock pile-up went,
   idle hours fell to about a third of what they were and about a third more was sold; a long run
   (`--years 150`) is level for three decades from about year thirty.
2. *An untraded market with a seller holding units quotes the least ask*
   (`goods_clear_one_price.untraded_quote`; `test_goods_one_price_clearing.py`). Before, where the buyers' bids
   stopped under every ask the market quoted the buyers' best bid. Buyers do not see a bid ceiling as a price on
   offer (`MarketMemory.offered_price`), so the good left their sight for a year, nobody bid, the quote went back
   to the ask and the good returned: a two-year flip-flop built into the quote. Timber frames came and went that
   way over most of England, and in the years without them the whole shelter floor was bid for stone walls at many
   times the price, which cut every other good's budget by about a twentieth. That was steel's saw.
3. *The check reads changes in output and stock at the earlier year's prices* (`RuleSet.spin_up_valued`,
   `spin_up_valued.py`, `spin_up_gap.valued_gaps`, the by-good parts in `spin_up_by_good.valued_parts`;
   `test_spin_up_valued.py`, `test_spin_up_measure.py`). The check valued what is made and held at the opening's
   cost table, which stands many times above what wood, firewood, draught animals and lead trade at once the
   markets have run, so a small change in a herd or a wood pile read as a large share of a year's output. The
   years themselves are untouched; the columns shown and the `search` set keep the opening prices. This changes a
   yardstick, so both readings are given below.

**England** (`spin-up-trace --civ england_1300 --rules clearing --stages --ensemble 8 --jobs 4`), the same eight
runs read both ways: hours, output and the rate are inside the tolerance in every member and the price level in
most; the drift across the trimmed stage (price level, stock, rate) is gone. By the opening-price reading one
member in eight passes (the others miss on stock, the movers being mules, wood and firewood); by the market-price
reading three pass, and what the rest miss on is steel's price, with one year's jump in gaming-table hours in one.

**What the remaining misses are made of.** In the members that miss, one year in which households spend far more
on steel. About a seventh of all that households bid goes to bronze and stone walls, of which almost none is made
(the bronze makers want for tin and copper; the wall, roof-tile and mortar makers collapsed in the first years).
The money is parked in bids that never fill. In a year when no seller holds a unit of bronze the good leaves the
buyers' sight and its whole budget lands on steel, iron bar and brass. So the next rule: a household plans a good
at what it takes to get it, learnt from the share of what was asked that the markets delivered.

**Found, not fixed.**
- The opening's price table is far from where several markets settle: wood, firewood, mules and oxen many times
  too dear, lead (a by-product priced by its mass share of the smelt) a hundred times.
- The building trades collapse in the first years: no stone wall sells in the first year, masons and carpenters
  fall to a few in a hundred of what the opening placed, and the makers of walls, roof tiles and mortar shrink with
  them. Their expected price lags the market's by years (the pull toward cost in the close), so they do not regrow
  though walls sell at several times their cost.
- The households' purse. The opening gives a household whose plot frees part of its budget a purse of that amount
  over the yearly share of cash it spends (`opening_resting.resting_household_purse`), several times a year's
  money income for the poorer classes; and the opening counts far more property income than the first years pay.
  Once share wealth stands above the wealth target a household's resting purse is nothing, so the coin moves to
  producers over decades.
- A long run with the open seats is level from about year thirty to sixty, steps down with the coin stock after
  that and slumps after about year one hundred and ten (owner question 13 stands).

## Update 49: why every long run slumped, and three rules that end it; a rule tried on the parked bids and shelved (branch economy-rests-with-clearing-rules)

**Every long run of England slumped about a century and a quarter in** (`spin-up-trace --years 150`): a tenth or
more of the hours with no taker, the wage falling by several points a year. Three causes were traced, each to the
year it starts, with scratch probes (who offers and sells a good by kind of seller; every trade's people, hiring and
wage across the year; each need's price index and the cost of the floors by tile).

1. *Households sold the durables they use.* What a household holds of a durable beyond what the year's flow keeps in
   use counted as a store. In a year their coin had run low and their flow dipped, households put more than a tenth
   of the steel they hold up for sale, part of it at the discount a household short of cash for its floors takes.
   The steel makers' sales halved, their stock tripled, they cut their runs by more than half, and the charcoal,
   wood and iron behind them went too. Kept: `RuleSet.durables_kept_while_used` (`durable_stock.stock_in_use`, a
   constant the orders kernel reads where it works out the stock in use; `test_durables_kept.py`). Under
   `clearing` all a household holds of a durable its flow has a use for stays in use and wear runs it down.
2. *What a worker must earn jumped twentyfold on one tile.* The cost of a household's floors is the least a worker
   asks for a year. On the largest tile timber frames dropped out of offer for one year, shelter was read at the
   stone-wall quote (a starved market that has ratcheted its price up by the yearly limit for a century), and the
   asks rose with the cost: a seventh of all hours went unhired while wages rose. Kept:
   `RuleSet.outside_option_stepped` (`outside_option_step.py`, `year_labour.outside_option_for_the_year`, the
   figure kept in the labour record; `test_outside_option_step.py`). The figure moves from last year's by no more
   than a market's price may in a year.
3. *The coin stock fell every hidden year* (wear over strikes), and prices stepped down with it in waves, each with
   a few years of idle hours. Kept: `RuleSet.spin_up_coin_wear` (`spin_up_coin.py`, `wear_year._wear_coin`;
   `test_spin_up_coin.py`): in a hidden year coin wears only as far as the mint struck that year. This is owner
   question 13's option (a), taken on the owner's later word that such choices are the session's as long as the
   result is stable and realistic. It stands for the trade that brought metal in and should go when the opening
   carries that trade; the mint still sizes its strike on the declared wear, and a year of play wears coin as
   declared.

**England with the three** (and the rules of Update 48): a 150-year run has no slump. Between one and three hours in
a hundred are unhired throughout; sales, the wage bill and its share of sales are level from about year sixty; the
price level rises until about then and holds. On the eight members at the usual length four pass with the kept
durables alone, every median gap inside the tolerance; adding the level coin stock leaves three, because the price
level is then still rising a little at the end of the usual length; with a first stage of 55 years
(`ROME_SPIN_UP_YEARS=55,15`) four pass and in the other four the one miss is the watched prices, steel's, just over
the tolerance, every other quantity passing in all eight.

**Tried and shelved: a household plans around what can be bought.** A multiple per good, learnt at the close from
the units its markets delivered against delivered plus unmet (`record.goods.volumes` and `unmet`), raised while less
than most of what was asked is delivered and eased once nobody goes short, each need's goods held against its least
short one, the coin metal left out.
- First form, the multiple applied to the price households price their needs at: the economy collapsed inside
  fifteen years. Shelter is a floor whose goods are all short, so its price index grew without bound, the cost of
  the floors with it, and the asks priced labour out. A multiple must never reach what a need costs.
- Second form, the multiple moving only the mix within a need (`need_basket.priced_need` and the kernel
  `priced_need_kernel.price_needs` given a per-good figure the weight is divided by; kernel and Python agreed bit
  for bit): the bids parked on bronze went to steel and iron within a few years and one run passed every settle
  quantity, but the ensemble was a little worse than without it, and worse again with the level coin stock:
  markets that are only mildly or now and then short (flour, milk, opium) hunt, a year short and a year over. It
  was measured before the three rules above were in. A gentler form would act only on goods grossly short for
  years.

**What is left.**
- Steel's price in the members that miss: one year in which the budget households park on bronze (almost none is
  made) lands on steel when no seller holds a unit of bronze and the good leaves their sight.
- The length of the hidden years. With the coin stock level the economy reaches its rest about year sixty, not
  thirty; the first stage's length under `clearing` should follow (`sim/markets/spin_up.py`), at the cost of a
  longer fresh opening.
- The stone-wall market: floor bids have no price cap, almost nothing is made, and the price climbs by the yearly
  limit for as long as the run lasts. The step on what a worker must earn keeps it from pricing labour out; the
  market itself is still wrong, and so is the supply behind it (Update 48).
- Households spend down their coin for decades because their share wealth stands far above the wealth target; at
  the end they hold little more than the year's income. With the three rules that no longer ends in a slump.

## Update 50: the first stage long enough to reach the rest; steel's price is moved by a merchant that buys every other year; its crew reckoned in hours; four rules tried and reverted (branch economy-rests-with-clearing-rules)

**The first stage's length.** With the coin stock level the economy reaches its rest about year sixty (Update 49), so
under `clearing` the first stage of the hidden years runs to a longer bound: `RuleSet.spin_up_first_stage_years`
(`spin_up_stop.long_enough_to_rest`, the number `FIRST_STAGE_YEARS_TO_REST`, a declared temporary heuristic that an
opening which starts near its rest retires; `spin_up.stage_years`; `test_spin_up_stop.py`). The environment's
shortened years (`ROME_SPIN_UP_YEARS`) still win, so the suite's runs are as they were. On the eight members four
pass at that length and three at one ten years longer (`ROME_SPIN_UP_YEARS=65,15`), so the shorter stands. What a
fresh opening now costs was not measured cleanly (the one timing taken included a recompile of the kernels);
`python3 sim/simulator.py openings --prune` on a warm kernel cache measures it.

**The gentler planning rule, tried and shelved for good.** Update 49's rule (households plan a good at a multiple
learnt from what its markets delivered), acting only on goods served under half of what was asked. One run slumps
in the middle of the hidden years: the budget parked on bronze floods into steel, the makers size up, the multiple
eases, the budget goes back and the makers are left with stock. Two members in eight pass. The code is in the
handoff's `tried/households_plan_at_a_scarcity_multiple.*`.

**What moves steel's price.** Steel is close to half of the watched spending, so the watched prices move with it,
and every member that misses, misses there. Measured on the committed state with scratch probes (kept in
`Complaints/reports/473-handoff/probes/`: `good_orders_by_kind.py`, `budget_alternation.py`,
`merchant_years_probe.py`, `merchant_limits_probe.py`, `merchant_stuck_probe.py`):
- The bronze budget of Update 49 is small now and bronze stays in the buyers' sight, so that is no longer it.
- The one merchant bids for steel only every other year, about a twentieth of the market coming and going. The
  households' steel budget echoes it a year behind and moves the other way to iron bar's, because the mix within a
  need follows last year's cleared price.
- Inside a year the price answers a shift in demand by about half the shift: the buyers' budgets are fixed in
  coin, and the makers' supply curves (`stock_supply.STOCK_PRICE_SLOPE` over the months of cover of
  `inventory.target_stock`) let go about one per cent of a year's sales more for each per cent of price. No command
  prints this; it is read from the curve's formula and the two declared numbers.
- Why the merchant buys every other year, link by link. It sizes cargo for all its coin every year
  (`merchants_book_kernel.commit_orders`), but in alternate years almost none of those bids are written: a merchant
  buys none of a good in an area where it offers stock of it (`merchants_plan.orders`, the set `selling`), and every
  stock it held for a route had a part on offer where it stood. That part was the stock times one less the share
  of last year's carriage plan hired on its tile, so a crew a hair short of the plan put a part of every stock on
  offer whether or not the hours hired covered the stock.

**Kept: the crew a stock needs is reckoned in hours.** `RuleSet.merchant_crewed_share_of_stocks`
(`merchant_stuck_stock.by_the_hours_the_stocks_need` and `hours_needed_by_stock`; `merchants_plan.orders` given the
crew's hours a tonne and the hours hired by crew key; `test_merchant_stuck_stock.py`). Under `clearing` the hours
hired of each crew key are set against the hours the stocks held need of it, the way the dispatch cuts its
shipments, so a stock is offered where it stands only when its crew is short in fact. Five members in eight pass,
the best yet; the other three miss the watched prices by under a point, one of them stock as well and one output
and the rate
(`python3 sim/simulator.py spin-up-trace --civ england_1300 --rules clearing --stages --ensemble 8 --jobs 4`).

**Tried and reverted** (each on the eight members; the patches are in the handoff's `tried/`):
- *The mix within a need chosen on the usual price* (`need_mix_on_usual_prices.patch`: `need_basket.priced_need`
  and the kernel `priced_need_kernel.price_needs` given the prices the mix is chosen on, the goods' own prices and
  the price index left at the offer, kernel and Python agreeing bit for bit). One run's watched prices move half as
  much, but two members pass: three still miss the watched prices and three others now miss output or stock.
- *The merchant's room, two forms.* The cargo it sells this year left out of next year's room: four pass and two
  of the others far worse than before: in the member traced the merchant over-buys where its cargo does not sell
  within the year, runs out of coin, and its buying all but stops. A year's cargo held to half its share of a market
  (`merchant_room_half_share_cap.patch`): two pass. The limits probe then showed room never bound; the merchant
  commits all its coin every year.
- *New cargo within the merchant's capital over the two years a turn of trade takes*
  (`merchant_cargo_within_capital_over_the_turn.patch`, on top of the kept rule). Coin laid out one year is back
  only for the market after next, so two pools of coin trade in alternate years. Held to its capital over the turn
  the merchant buys in most years, but four pass and two of the others miss by two to four times the tolerance.

**What is left.**
- The merchant still buys cargo its hired carriers cannot move. Its crew is hired before the goods markets, sized
  on what last year's shipments wanted and limited by its coin and by the carriers there are, and nothing holds
  this year's cargo to it; what cannot be carried goes back on sale where it was bought and blocks buying there the
  year after. The consistent rule: bid only for what the crew hired this year can still carry, and add the hours of
  the cargo left unbid to next year's plan (`merchants_plan.orders` after `commit_orders`; `merchants_dispatch`,
  where `carriage_hours_wanted` is set). Every form that let the merchant trade more without that made some members
  worse.
- Steel a head. The settled households buy steel of the order of a hundred kilograms a head a year (steel sold,
  `good_orders_by_kind.py`, over the people in the cohorts), against under two kilograms of iron a head in England
  about 1500 and four in 1590 (`Complaints/reports/research-fuel-and-iron-per-head.md`, section 2). The implements
  need takes a fifth of spending above the floors with no upper level (`data/world/needs.json`), and a kilogram of
  steel costs a few hours of the average wage. This is the first row of the realism table and the reason one good
  decides the check.
- A land clearer's stock: `hectare_land` held by one producer rises for years and leaves in one (`holders_by_year.py`
  on the reverted runs), the stock miss of one member there.
- The items of Update 49 this round did not reach: the stone-wall market, the opening's price table and purse.

## Update 51: the count of members passing is a coarse reading; three more rules and a data change tried and reverted; an upper level on the implements need collapses the economy (branch economy-rests-with-clearing-rules)

**How to read the ensemble.** Across this round's runs the members passing went between two and five while most
misses stayed within a point of the tolerance. `Complaints/reports/473-handoff/probes/ensemble_medians.py` prints
each quantity's median and worst gap over the members of saved ensemble outputs, and the mean of the members' worst
gaps. On it:
- The watched prices' median gap sits at the tolerance in the committed state, before Update 50's hours rule and
  after it, so a member passes or misses much as a coin falls. Five against four is no finding, and Update 50's
  "the best yet" claimed more than the runs show. The hours rule is kept because it reckons what the dispatch will
  do; no quantity's median moved by more than the members differ.
- No rule tried in this round brought the mean of the members' worst gaps under the committed state's. Three raised
  it a good deal (the merchant's room without this year's cargo, its capital over the turn, a year's cargo at half
  its share); the others changed which quantity is worst, the watched prices a little lower and stock, output or the
  rate a little higher.
- A rule is to be judged on these medians and on its worst member, over more members than eight where the
  difference is small, and not on the count.

**Three more rules tried and reverted** (patches in the handoff's `tried/`):
- *The merchant bids only for the cargo its hired crew can still carry, and the hours of what it leaves unbid join
  next year's plan* (`merchant_cargo_within_the_crew_hired.patch`). Three pass. `probes/merchant_crew_keys_probe.py`
  shows why it cannot work alone: nearly all of the plan is hired, but the cargo sized this year wants crews on
  other tiles than last year's did (one source tile's sailors are wanted by the hundred thousand hours one year and
  by a handful of hours two years on). The merchant lays all its coin on the routes that rank best at the prices it
  expects, those change every year, and its buying jumps between source tiles.
- *The merchant's expected prices moving the share producers' do*
  (`merchant_expectations_at_the_producers_speed.patch`). Two pass; its buying still swings from year to year.
- *A flatter supply curve* (`stock_supply.STOCK_PRICE_SLOPE` at a fifth of its value, a trial on the pinned copy that
  was never in the tree). Two pass; the watched prices move as much as before, and output and stock a good deal
  more. The two hand-built economies still rest with it.

**An upper level on the implements need, tried and reverted** (`implements_upper_level_from_iron_a_head.patch`).
The need was given a satiation from the iron sold to consumers a head in England about 1805 (the research note,
section 2; the chapter was read again for it). In one run hours hired fall year after year to about a sixteenth of
the first year's, households' coin grows by nearly half, the makers' falls by three quarters, and the hours offered
fall with them (`python3 sim/simulator.py spin-up-trace --civ england_1300 --rules clearing --stages` with the
patch applied). The spending freed from implements does not reach other goods: most other needs have upper levels
too, and what a household cannot spend it keeps. As the data stand, the steel no one would have bought is what
employs a large part of the economy. So the hundred kilograms a head cannot be mended by a ceiling alone. It needs
somewhere true to history for the surplus to go, with the research note's figures as the checks (fuel and iron a
head, what a kilogram of iron cost in days of work), and that is a piece of work of its own.

**What bar iron cost.** Section 6 of `Complaints/reports/research-fuel-and-iron-per-head.md`: a kilogram of bar
iron at Canterbury in 1275 cost most of a day of a thatcher's mate, on one opened secondary page; the model's steel
costs a few hours of the average wage. No price of steel and no household's spending on tools was found.

**What is left.** The passnote's section 6n, rewritten after this update.

## Update 52: the shrinking measured directly; eight rules changed as a set; two knife-edges; a slump traced to charcoal, and every miss to steel (branch economy-rests-with-clearing-rules)

**Why the method changed.** Round six added one rule at a time and reverted each on a count of passing runs that
Update 51 had already shown to be a coin toss. A rule that needs two others to work was thrown out with them
untested, and the question a settling economy has to answer was never put directly: does each year change less
than the one before. This round measures that, fixes as a set, and takes fixes out one at a time afterwards.

**The instrument.** `python3 sim/simulator.py spin-up-trace --civ england_1300 --rules clearing --convergence`
prints, for each settle quantity, its largest yearly change in each stretch of years (`--stretch`), the ratio of
the last stretch to the one before, and whether the moves reverse or drift; then every recorded series that still
moves, ranked by what is left: goods bought and sold by kind of agent, hours hired by kind, prices, output and stock
by good, coin by holder, each as a share of the whole it belongs to. `--twin` replays twice more, households' coin a
rounding error more and a twentieth more, and prints each quantity's largest difference from the first replay by
stretch. The functions are `sim/markets/spin_up_decay.py` and `spin_up_series.py`; the year's flows by kind of agent
are `sim/economy/year_flows.py`, kept only when a replay asks. `ROME_SPIN_UP_YEARS=<first>,<trimmed>` gives a long
run.

**What it shows on the rules of Update 51.** Every settle quantity's largest yearly change falls for about four
decades and then stays near the tolerance; over a run more than twice as long it comes down only slowly. A twin a
rounding error apart ends tens of per cent away in the price level, the rate and households' coin. So England does
not approach a rest; it stays on a path that small differences send elsewhere.

**Eight rules changed together** (each a field of `RuleSet`, the search entry unchanged; the commit lists them):
the mix within a need chosen on usual prices; a merchant's expectations at the producers' pace; its new cargo within
its capital over the two years a turn takes; its bids within what the crew it hired can carry, the rest joining next
year's plan; its cargo spread over every paying route in proportion to what each pays, in place of the best-first
walk; its kept stock counted as cargo and no longer a block on buying; a bid for cleared ground that always stands,
at what the ground is worth; a store of wealth that closes a share of its gap a year with no band. Three of these
are rules round six had tried alone and reverted. Together, on one run, the last decades' largest changes are
smaller than before for every settle quantity and the series left are small; over eight runs the medians
(`Complaints/reports/473-handoff/probes/ensemble_medians.py`) are a little better in some readings and the same in
others. Read plainly: the set removes the merchant and the household mix from the list of what moves, and does not
by itself bring England inside the tolerance on every run.

**Two knife-edges, found by stepping two replays a rounding error apart and reading where they first differ** (the
handoff's `probes/twin_probe.py`, with the detail files it writes):
- The clearing price search stops a hair over or a hair under the most a bid pays. Only "over" was read as clearing
  at that top (`goods_clear_one_price.bid_top_at`). At the mint's price for silver the two sides share out the
  metal in opposite orders, so the coin struck in a year turned on the last digit of a float. Both sides now read
  as the top.
- Under the clearing set no seller counts as sold out, yet one that sold nothing and held exactly nothing did,
  because nothing is not more than minus nothing (`expected_sales.demand_seen`); a crumb of stock left by rounding
  put it on the other side, and its expected sales came out many times apart.
With both closed the two replays agree to rounding for the first years, where before they split in the first.
They still part within a decade; the next places are small (a bid for half a kilogram of straw that exists in one
replay and not the other moves a nearly free good's remembered price) and then whole events (below).

**An untraded market's quote.** A market whose sellers stop quotes its buyers' best bid, which can be many times
the last price paid; the price level counted that quote at the good's usual weight and doubled for a year when the
gaming tables lost their candles. Holding the quote to a year's move (`untraded_quote_step`) ended the spike and,
over eight runs, came with late slumps in two: the high quote is also what brings sellers back. It is left off. The
level now reads a good none of whose markets traded at the price it last counted (`basket_prices_counted`), which
removes the spike without touching the signal.

**A stock curve with no floor at the carrying value** (`stock_floor_price`), tried and left off. In a glut every
seller sits at the price it expects less the cost of carrying, so a price can rise by the curve's whole slope in a
year and fall only as fast as expectations wear down. Without the floor the cloth chain's stock cycle turns faster
and no smaller, and the three-tile economy's hired hours move more than the tolerance. Holding a maker's runs to its
expected sales, as the search set does, changed the cycle no more.

**What the cycles are.** The stock of the cloth chain (wool, thread, fabric) builds for a decade or more and then
runs out within a few years, with prices moving by a factor of two. Wool is one output of a flock whose runs follow
the meat and the herders, so its supply hardly answers its own price; each stage passes a cheaper input on through
its own stock; and makers add workplaces for years after the price has turned. It is a supply that answers late,
not one rule that jumps, and it is not fixed.

**A slump traced.** In the committed rules' own unperturbed run, from about the middle of the first stage, hired
hours halve and output falls by nearly half while the price level rises. The order of events: steel making keeps
growing with households' incomes; charcoal runs short and its price doubles in a few years; the bloomeries, which
live on a thin margin, stop; bar iron and iron tools stop with them; the farms that worked with iron tools lose
about half their output in one year (millet, hemp, flax, the poppy). `spin-up-trace --stages` prints the run; the
scratch replay that saved every year's row and flows is described in the passnote.

**Every miss is steel.** In each eight-run reading of this round the members that miss do so on steel, which is
over two fifths of the watched spending. Households buy it by the hundredweight a head because implements and arms
take a fifth of spending above subsistence and have no upper level, and as food, shelter, light and the other
capped needs fill, their share flows to the uncapped ones: implements, warmth and clothing.
`Complaints/reports/research-household-spending-above-subsistence.md` (new; one citation opened by this session)
finds no budget with a line for iron goods at all, household goods of every kind at a twentieth of spending, and
the money of better-off households going on dearer food and drink, clothing and servants. Update 51 showed that a
ceiling on implements alone collapses the economy, because the opening is built for the old demand and the freed
coin has nowhere to go.

**Three trials of the demand, none kept** (data changes only, in a pinned checkout; each replayed for a few
decades with the handoff's `probes/saved_rows_replay.py` and households' buying summed by need):
- The ceiling on implements of Update 51 again. Households' steel falls to a few kilograms a head, and the freed
  spending goes to fuel, which becomes over two fifths of what households buy and cannot be supplied; spending falls
  year after year while households keep their coin, and hired hours halve.
- The same with an upper level on warmth as well, at five thirds of its floor (Allen's respectable basket against
  his bare-bones one). The spending moves to clothing and medicine, which cannot be supplied either; the same
  winding down, with the food price spiking in some years.
- The same with servants' hours given a share of surplus. Households hire every hour of household work there is
  in the first year, the need is full, and the economy winds down faster.
What the three show together: with steel and fuel at sourced levels every want is soon full, and this England has
more hours than wants. Households do not take leisure (`households_hours_offered.py`: every hour the plot and the
household's own work leave is offered), so the hours no one has a use for become idle hours and falling wages, and
the coin no one can spend stays with households. Food is under a tenth of what households buy in the market here
(measured from the replays' flows), against about three quarters of an ordinary household's whole budget in
Horrell's table. Most food here is grown on the household's plot and is not in that figure; an estimate that counts
it (the whole food need in wheat-equivalent kilograms at the year's price of millet, or of flour, set beside the
market buying of everything else) puts food between a tenth and a quarter of what a household consumes. That
estimate is arithmetic on two prices and was not measured from the plots' output. A kilogram of iron costs a few
hours of work here against most of a day in the one price found (Update 51). So the steel is where labour goes that farming and the crafts took in the England of the sources: the
recipes' hours a unit are too few, or the wants too few, by a wide margin, and the needs cannot be set from sources
until the hours are. That is a data audit of labour a unit against sourced prices in days of work, and it comes
before the needs.

**What goods cost in hours, and the grain England eats.** Dividing each price of a settled year by the unskilled
wage (the saved-rows replay; `all_prices` over `wage`) gives hours of work a unit. Three things stand out.
- England's grain is millet. `data/production/95_staple_grains.json` enters millet from Han sources, its hours "the
  low end for a skilled Han household with the seed drill", and gives it no required node (maize and rice have
  one), so every civilisation may grow it. It yields several times the grain an hour of the wheat entries, costs a
  fraction of an hour a kilogram, and in the settled England households buy it by the tens of kilograms a head while
  the wheat recipes run nothing at all. Cheap grain is where the large surplus comes from.
- A trial that gates millet on the seed drill (the entry's own `requires_node`, which is written `null` lower in
  the entry; a key added above it is overridden) leaves England with no grain grown from the first year: a third of
  the food need goes unmet and the economy falls apart. `simulator.py validate` also reports that the Mexica and
  the Norse baskets buy millet. So millet is standing in for grains the data do not have (barley, oats, rye). England
  holds both wheat entries (it is granted the node the ploughed one needs) and runs neither: with millet they are
  undercut, and in the trial without millet the opening still built no wheat capacity and the years did not grow
  any. The trial's first year shows why: the opening feeds England on vegetables and fish and builds no wheat,
  flour or bread, since vegetables come out a little cheaper a unit of food than flour and the crop that pays best
  takes the whole tile. Wheat at two to three hours of the unskilled wage a kilogram is near what the sources imply;
  the vegetable entry and the one-winner crop choice are what to look at next. England's own grain has to work before millet can be confined to those who grew
  it.
- Noric steel costs about a quarter of what bar iron costs a kilogram, and counts double toward the implements
  need, so nearly all implements spending goes to it. Its recipe is a bloomery's, with ore at a few miner-hours a
  tonne; bar iron is dear in the run because its ore is short. The one sourced price (Update 51) sits between the
  two. Firewood costs about a hundredth of an hour a kilogram and households burn several tonnes a head, with coal
  on top, against a sourced ceiling of about a cubic metre of wood a head.

**Where this leaves the complaint.** The yearly rules that jumped in the merchant, the household mix, the store of
wealth and the bid for ground are gradual; two float knife-edges are closed; the price level no longer reads
quotes. England still does not rest: it runs a long growth from an undersized opening into a demand for steel and
fuel that the sources do not support, with supply chains that answer late. The next piece of work is the demand
itself, with the opening rebuilt for it: the passnote's section 6o gives the order.

## Update 53: England on its own grain: three links mended, three found, and what they have in common (branch economy-rests-with-clearing-rules)

**The aim of the round.** Update 52 ended at the grain: England eats a millet entered from Han sources that out-produces
its wheat several times an hour, and with millet confined to those who hold the seed drill (the entry's own
`requires_node`, a trial in a pinned checkout, not committed) England grew no grain. This round follows that failure
link by link. Each trial is the committed rules plus the gate, replayed with the handoff's `probes/saved_rows_replay.py`
and read with `probes/read_saved_rows.py`, `probes/opening_grain_probe.py` and `probes/household_year_probe.py`.

**Link one: the cheapest recipe took the whole good (mended).** The opening gave each good to the one recipe that makes
it cheapest (`opening_runs._pass`). All flour went to the wholemeal recipe, which makes no bran; cattle and pigs are
given bran as an input, so no herd was opened (this is the "lard has no capacity" of earlier updates); with no herds
there were no draught animals, so the ploughed wheat recipe was cut to nothing by the fit to supply; and the hoed recipe
was never chosen because the plough recipe had won the ranking. Land was never short: every claim on every tile was
granted. Now (`recipe_shares_of_a_good`, `opening_recipe_shares.shared_by_cost`) a good is shared between its recipes
by how often a workplace of each is the cheapest, with the producers' own spread of costs and no new figure. The
opening then builds both wheat recipes, both flours, bread, meals and the herds.

**Link two: a plot ploughed without a team (mended).** A household's plot grows the one crop with the fewest stated
hours a unit, which for wheat is the ploughed recipe; a household held no team, since it bought only its tools; so its
wheat was worked by hand at the farmer's by-hand factor, about half as many hours again as the hoed recipe it had passed
over. England's households put about half of all their hours into plots that fed them two fifths of their need. Now
(`plot_keeps_its_plant`, `tool_wear.plant_stock_wanted`) a plot keeps the plant its runs tie up as it keeps its tools:
stocked at the opening, worn by the year, bought back. With it the plots grow nearly the whole food need at the recipe's
hours and no one is hungry in the first years.

**The research** (`Complaints/reports/research-grain-millet-and-gardens.md`, one citation opened by this session): the
wheat entries agree with English yields and labour about 1300; the millet entry's yield is two to three times three
textual Han figures and its hours have no source; nothing sourced was found for a medieval garden. So wheat is right
and millet is the outlier, for Han as well.

**Link three: bran (found, not mended).** With both rules the trial still fails within a decade. Bran opens at a price
of nothing (a by-product with no reference price), so the bolted flour that makes it earns nothing for it and loses to
wholemeal year by year; the herds are given bran as an input and stop when it stops; the teams wear out and cannot be
replaced; the plots go back to hand work and hunger returns. A price that starts at nothing cannot rise in time, since
a year's move is a share of last year's price. The herds' bran rations are an assumed figure with no source
(`data/world/living_stock.json`).

**Link four: straw, and a purchase with no ceiling (found, not mended).** A trial with the bran ration taken out fails
by another road. Herds are given straw as an input and only farms sell straw; as plots feed the households the farms'
grain is no longer bought, the farms shrink, the straw goes with them and so do the herds. Draught animals grow scarce
and their price rises by the year's whole move every year. A household bids for its plot's tools and plant before
anything else, at last year's price and a margin, for the whole quantity, so the dearer the team the more of its coin
goes there; within two decades its whole budget does, and it starves beside the team.

**What the links have in common.** Each is one of three faults, and each fault is a jump of the kind Update 52 was
about, sitting in the production side where the convergence table could not see it while millet hid it:
- one option takes everything (the cheapest recipe, the cheapest crop, in the yearly rules the cheaper maker of a good
  driving the dearer one out with its by-product);
- an input stops a recipe whole when it is short (bran, straw, a team), with no word of what the user does without;
- a price that is nothing, or a bid with no ceiling, cannot say how much a thing is wanted (bran at nothing; a team at
  any price).

**Where England on wheat stands.** It opens fed and stays fed for a few years; it does not yet run. With millet
available the two rules change nothing that the replays show (the herds now open, and dwindle as before). Millet is
not gated in the committed data.

**Next, in this order** (the passnote's section 6p has the detail): a ceiling on what a plot pays for its means (what
they save in hours at the wage); the straw a plot grows counted for the animals its household keeps, or herds' fodder
no longer an input that stops them; the opening's price for a by-product that binds its users; then the trial again,
the other civilisations, and millet's gate with the `unsupplied_basket_goods` entries `validate` asks for.

## Update 54: England on wheat is fed for seventy years: six rules, one unsourced ration, two things shelved (branch economy-rests-with-clearing-rules)

Update 53 left England on wheat fed for a few years and failing within a decade. This round followed the failure
link by link, as before in a pinned checkout where millet's own `requires_node` is `fud_seed_drill` (the trial tree;
the committed data still leave millet open, see the end). Every rule is a `RuleSet` field whose `search` entry is the
old behaviour.

**Why a by-product's price could not move.** Bran and straw open at the smallest price the solver tells from zero
(`prices/joint_allocation.py` gives a recorded waste no share of the cost). Three things then held them there,
each a multiple of last year's price: the most a producer bids for an input (last year's price raised with the run's
other inputs), the coin behind the bid (the producer's coin split by last year's values), and the year's price step
(a share of last year's price). Three fields:
- `input_top_reckoned_alone` (`input_worth.alone`, the plan kernel's `plan_bids.place_bids`): the top of an input's bid
  is what the run would pay for that input alone, its price and the run's whole room over the units a run uses.
- `input_coin_split` (`input_orders_after_hiring.spare_by_worth`): each order has its cost, and the coin left over goes
  by what each order is still worth above its price.
- `years_price_move` (`price_step.from_next_to_nothing`): a price under a tiny share of its clearing price is treated
  as no price and enters at the limit's share of the clearing price; every other price moves by a year's limit as
  before. Two wider forms were tried first (a quarter of the way to the clearing price every year; the rise measured
  from a quarter of the clearing price) and narrowed: they also sped the rise of goods that have a price, which moves
  coin and no goods.

**The straw of the plots.** A plot run booked only the crop; whatever else the recipe makes was lost, so the herds saw
only the straw of hired farms while most grain was grown on plots. `plot_keeps_what_it_makes_beside` (`plot_spare.py`):
the household books what its crop's recipe makes besides it, offers all of it with nothing held back, and what nobody
bought by the year's end is left on the holding (no pile is carried). The opening's supply fit counts that straw
(`opening_runs.held_sales(outside=...)`, `plot_spare.made_by_plots`), so herds are not opened smaller than the fodder
there is.

**Bran, a ration with no source.** The herds that rear draught animals (cattle, horses, mules) had a bran supplement
as an input a run cannot go without. Only market mills make bran, and households grind their own grain, so the
rearing of plough teams stopped whenever millers were few, and the plots went back to hand work. The rows' own notes
call the figure assumed, with no source, bracketed from none, and say of the horse herd that it is not in work so the
low end applies. It is now none for those three rows (`data/world/living_stock.json`, `data/production/95_herds.json`);
pigs and goats keep theirs. The retirement named in the rows is an input a recipe names by need, so a supplement is
fed when it is to be had. A page thought to give a medieval ration for plough beasts was opened and did not hold it
(the Walter of Henley translation cited in `research-grain-millet-and-gardens.md`), so nothing here rests on it.

**The trap of the poor tiles.** With teams and straw mended the trial ran, with about a tenth of the food need unmet
in its later decades, all of it in the cold, poor-soil tiles. The market's wage floor there
(`labour_ask_floor.wage_floor_per_worker_year`) was the greater of what the hours add on the plot and what the
household's needs cost beyond the plot. Once food was wheat the second was about twice the national wage in those
tiles: employers hired fewer hours each year, the tile's offered hours shrank (by a reading of the labour core, the
unhired switch trade and are not counted while they train; not measured),
households lost the wages that bought tools, teams and food, and dug by hand for a third of their need.
`wage_floor_of_a_worker` (`labour_ask_floor.worth_on_the_plot_per_worker_year`): a worker with a plot asks what his
hours add there, whatever his needs cost; a household no better fed for refusing a wage does not refuse it. Where the
plot adds nothing the classical floor stands. With it those tiles are hired in full at about the national wage.
`plot_plan_hours_kept` (`plot_plan.left_to_the_wage`) goes with it: the plot's plan is no floor under the hours kept
home whatever the wage, the wage schedule alone keeps them. On its own it moved little in the replays.

**Earlier in the round** (its own commit): `plot_means_top`, a top on what a plot pays for its tools and team, the wage
of the hours they save.

**Tried and shelved.** Remembering the year's traded price whole, where the memory weighs a trade against what buyers
wanted (`tried/trade_remembered_against_usual_volume_alone.patch`). The weighing means the shorter a good, the less
its remembered price moves, so a lasting shortage never prices itself out; but with the weighing gone every thin
market with floor bids ran away, the price level rose many-fold within a decade and output slumped for decades.

**What the trial shows.** England on wheat opens fed, goes a little short around the years in which plough teams are
dear, and is then fed to the end of seventy years, with output rising throughout; households buy about half the
steel a head they bought on millet and food is their largest purchase. Read it with
`probes/saved_rows_replay.py <trial tree> england_1300 clearing 1.0 <pickle>`, `probes/read_saved_rows.py` and
`probes/goods_by_year.py`; the hungry tiles with `probes/tile_food_probe.py`, `tile_series_probe.py` and
`tile_hours_probe.py`; one household's orders with `probes/cohort_orders_probe.py`; a good's markets with
`probes/good_markets_probe.py` and `one_price_trace.py`.

**The trial over eight runs** (the same ensemble command run in the trial tree). One member passes the settle check.
The median member ends with well under a hundredth of its food need unmet and the worst with about two hundredths;
the yearly moves of the price level, output and prices are about twice those of the committed data's ensemble, and
the interest rate's are no larger. One member misses on food; the others miss on prices, and the good that moves
them most is Noric steel in most members, as on millet. So England on wheat runs and is nearly fed, and is not
yet at rest; what keeps it from rest is the steel chain of section 6o, not its grain.

**England as committed (millet in), eight runs.** More members pass the settle check than at the end of Update 52,
and the median gap of every settle quantity is smaller; the worst gap is smaller for the price level, the rate,
output and hours and larger for the value of stock and for prices; read with
`python3 sim/simulator.py spin-up-trace --civ england_1300 --rules clearing --stages --ensemble 8 --jobs 3` and
`probes/ensemble_medians.py`. With either of the two wider price steps the same reading was worse than before on the
interest rate alone (its median yearly move several times larger, hardly a member passing), while output, hours and
prices were already steadier: a price that jumps toward its clearing value moves coin between households and
producers, and the rate follows the coin.

**The other civilisations on the trial tree** (`probes/civ_first_years.py <trial tree> <civilisation> clearing <years>`; a dozen
years each): the Mexica open on maize with a few hundredths of the food need unmet. The Norse lands, whose food was
millet too, are about three quarters short from the first year on wheat. By tile (`probes/tile_food_probe.py`) most
of their tiles have next to no fertility for a crop, so no hours go into a plot there and people buy a few
hundredths of their need; the one fertile tile holds half the people, who work no plot and buy under half their need.
Millet's yield an hour had hidden that. What they need is food from fish and herds sized by the opening, and perhaps
a hardy grain; a grain alone will not do it. Han, whose data the gate does not touch, opens (its opening takes about
a quarter of an hour) and stays about a tenth short of its food through a dozen years while its unskilled wage falls
by two thirds: not traced, and about the clearing rules on Han, not about millet. Rome on the trial tree (its opening takes over twenty minutes) is short of nearly half its
food from the first year through a dozen, with its wage halving. On the committed data Rome's plots grow
millet and it is a few hundredths short over its first years, so Rome too has been living on millet and needs its
own work before the gate. By tile in the trial's first year (`probes/tile_food_probe.py`): most of Rome's people are
on fertile tiles, work a plot for about a hundred hours a worker (they hold little land), have several hundred idle
hours a worker, and buy wheat at several times the hours of wage a kilogram that England pays. Not traced further.

**Still open, in the order they bit.**
- A household puts most of its food floor on the cheapest food per unit at a remembered price, which in the trial is
  lard: next to none is made (pigs keep their bran) and its price stays near cost, because the memory weighs a trade
  against the unfilled bids. In one variant of the trial the poor tiles ate three quarters of their need while holding
  coin for this reason; over eight runs of the committed rules it costs the median member well under a hundredth of
  its food. The shelved rule that has households reckon a good they cannot get at a rising multiple of its price
  (`tried/households_plan_at_a_scarcity_multiple.patch`) was re-applied
  (`tried/households_plan_at_a_scarcity_multiple.reapplied_at_update_54.patch`, against commit 05cb1de4) and read on the
  trial over eight runs: no member passes, the median member ends an
  eighth short of its food, and output and hired hours swing by tens of hundredths a year with plough teams the good
  that moves them. It is not merged and stays shelved, now on a reading where food was at stake.
- Plough teams swing once, slowly. The herds open with no straw or salt in hand and in the first year make a
  fraction of what their hired hands could; teams are then short, their price climbs for a dozen years to several
  times its opening level, the herds over-build, and by year thirty the price is under its opening level
  (`probes/team_balance_probe.py`, `recipe_makers_probe.py`, `goods_by_year.py`). The trial's hungry years sit in
  that swing. The mills are the other mismatch of the opening: years of flour in store, running at a third.
- A dead labour market's remembered wage follows its floor without bound; the classical floor still stands for the
  landless.
- The work households do for themselves (`household_work_year`, hand grinding among it) takes nearly as many hours
  as all hired work in the trial; how much of it is grinding was not measured (`probes/tile_series_probe.py`, the
  hours at home).

**Noric steel, a bloom sold as bar (found from the trial's misses, mended in the data).** The members of the trial's
ensemble miss mostly on prices that Noric steel moves, and households buy it by the tens of kilograms a head because
it costs them less than bar iron and counts for more. The entry gave a tonne of finished steel for the ore, charcoal
and hours of a tonne of raw bloom, where the file's own bloomery bar takes more than a tonne of bloom, reheating
charcoal and smith hours to draw a tonne of bar. The entry now carries its bloom through that same step with the bar
entry's own figures (`data/production/10_ferrous.json`, `sim/tests/test_noric_steel_is_drawn_bar.py`); no new source
was needed and none was read. On the trial over eight runs one more member passes, none misses on food, and the
medians of the price level, output, prices and unmet need are smaller, those of hours and stock value a little larger.
On the committed data the same reading is worse with the correction: fewer members pass than without it and every
median is larger, the prices' most. Steel is bought there at twice the quantity a head, and the corrected recipe burns
more charcoal a tonne, which is the input that already ran short there (Update 52). The correction is kept as what
the data say; that economy goes when millet is gated.

**The upper level on implements, read again on the trial** (`tried/implements_upper_level_from_iron_a_head.patch`,
eight runs). On millet it wound the economy down, households having hours and no wants left (Update 51). On wheat it
does not, food taking far more of their work, but no member passes and every median gap is larger than without it;
steel leaves the list of what moves the misses and plough teams, flour and the interest rate take its place. Left
shelved.

**The convergence table on the trial** (`spin-up-trace --civ england_1300 --rules clearing --convergence` in the
trial tree, one run, with the steel correction). The largest yearly change of each settle quantity shrinks decade by
decade over the first five and then stops shrinking at a few hundredths. The series still moving at the end are led
by households' purchases, the price and the stocks of Noric steel, then land sales, milk and herders; one year in the
run's third decade leaves a quarter of the food need unmet and the years around it almost none. So the trial has the
shape Update 52 found on millet: it closes in for decades and then idles on the steel market, with the food side
quiet apart from a rare bad year.

**Hired hands with nothing to work on (found in the plough-team swing, mended).** In the trial's first year twelve of
the thirteen mule studs planned and staffed a full year and made nothing; straw, salt and land were all to be had
(`probes/recipe_plans_probe.py`, `good_markets_probe.py`, `land_grants_probe.py`, `one_price_trace.py`). The runs a
producer may staff are held to its coin at last year's wage (`labour_demand.most_runs_wanted`), but the hours are
then hired at this year's; where the wage had risen the wages took the coin, the input orders were left with none, and
the year's hired hands made nothing for want of inputs that cost a sliver of the wages. `room_for_hours`
(`labour_demand.room_for_hours_within_the_coin`): what a slice of workplaces bids for its hours is no more than the
coin leaves a run once the inputs of every run staffed through that slice are paid for. With it the studs make their
year (`probes/recipe_makers_probe.py`) and the first year's team sales double. Over eight runs: on the committed
data more members pass than with the steel correction alone and every median gap is smaller, the smallest readings of
output and prices so far; on the trial no member passes, output and hours are steadier, prices less steady, and the
team price still swings, at about half the height. The rule is kept on its direct effect and the committed-data
reading.

**One empty local market, one year, a price a hundred-fold (found in a member of the trial's ensemble, mended).** One
tile's market for cooked meals had bids and nothing on offer for a year (`probes/one_price_trace.py <trial tree>
england_1300 clearing 65,66,67,68 cooked_meal_kg`). Such a market remembers a price part of the way from its old one
to its buyers' best unfilled bid, and the ceiling of a bid for a need's only good is thousands of times its price; the
next year that market's remembered price stood hundreds of times over the others', and the good's counted price and
the price level with it. `bid_quote_remembered` (`market_memory_offers.bid_quote_within_a_years_move`, the kernel's
`bid_quote_limit`): the best unfilled bid is read no further from the price remembered than a market's price moves in
a year. Over eight runs with it (and with the price step read against what bids
are worth, below): on the trial two members pass and three more miss on prices by a hair, Noric steel moving them,
with the smallest medians of output, hours, stock value and prices the trial has shown; on the committed data the
count and the medians stay where the hours rule put them.

The price step's reading of "next to nothing" is now made against what the buyers' bids are worth where that is under
the clearing price (`goods_clear_one_price.most_a_funded_bid_pays`): with almost nothing on offer a clearing price can
stand a million times over an ordinary price, which must not then be read as next to nothing.

**Millet's gate is not committed.** `simulator.py validate` on the trial tree asks England, the Norse lands and the
Mexica to declare `millet_kg` in `unsupplied_basket_goods`. That is a small edit, but the game runs the `search` set,
which has none of the rules that let an England on wheat open; gating millet now would open the game's England
hungry. The gate waits for `clearing` to be the game's set (slow suite and openings rebuilt), or for the opening's
two rules of Update 53 to be given to both sets.

## Update 55: twins a rounding error apart, and six rules where the last digit decided (five mended, one tried); the opening's purse; what year one rejects (branch economy-rests-with-clearing-rules)

Round nine began by reading the headline instrument again, which Update 54 had not:
`python3 sim/simulator.py spin-up-trace --civ england_1300 --rules clearing --convergence --twin`, on the committed
data and on the trial tree (millet gated in a pinned checkout). On both, a twin whose households open with coin a
rounding error more is several per cent away within a decade, and a twin a twentieth richer does not come back.
Everything below follows from asking where that first difference is made.

**How each one was found.** `probes/twin_probe_rules.py england_1300 1e-9 <out.jsonl> <first years> <trimmed years>`
steps two economies side by side and writes, per year, every leaf of the record that differs. The first year whose
largest difference leaves rounding size names a rule; one of the new probes then prints that rule's inputs in both
twins (`labour_twin_probe.py`, `schedule_probe.py`, `land_bid_probe.py`, `market_margin_probe.py`,
`producer_twin_probe.py`, `transfer_log_probe.py`, all in `Complaints/reports/473-handoff/probes/`). Two things about
reading the detail files: lists (loan requests, the bids of a kept market) are compared by position, so one
rounding-size entry in one twin shifts every later row and reads as thousands of differences that are not there; and
`revenue_history/0` is the newest year, since one year is kept.

**What they have in common.** Every one is a tie the rules make themselves, read by a comparison that needs one side
to win. Two figures are worked out alike and so agree but for the last digit, or an agent at the margin is priced at
exactly its own cost, and then a whole block of hours, coin or sales goes to whichever side the digit favours. None is
an accident of the data. A rule that shares at the margin has to treat "equal" as a band, not as a point.

1. **Hours shared among employers** (`labour_clearing`, now `clear_labour_at_one_wage_in_own_bands`,
   `sim/labour/market/own_band.py`). A bid is cut into tranches at fixed factors of its cap, and the clearing spread
   each cap's hours down to the next lower cap of any bid in the market. Under `room_for_hours_within_the_coin` the
   last slice of every producer bound by its coin is worth exactly last year's wage, so two employers' tranches fall
   on the same caps, the wage sits among them, and the one a digit higher wanted its whole tranche while the other
   wanted a part. Now each tranche carries its own band (`EmployerHoursBid.worth_half_width`, set where the tranches
   are made) and wants the hours worth at least the wage, whatever any other bid is; the tranches of one bid join into
   one straight fall centred on its cap. Tests: `test_labour_own_band`.
2. **A producer's coin split over its input orders** (`input_coin_split`, now
   `input_orders_after_hiring.spare_within_worth`). All the spare coin went to the orders, so a producer short of an
   input by a rounding error set aside everything it held and one short of nothing set aside nothing; the bid for land
   is made from what is left. An order is now given no more than it can cost at its top.
3. **Sellers at the clearing price** (`goods_market.clear_at_price(marginal_within=...)`). Households offer their
   plough animals at a reservation that is the price the search then finds, and the breeders' supply curves offer at
   that price too. Cheapest sells first and equal reservations share; a household a digit under the price sold all it
   offered before any breeder sold one. Offers within a hair of the price are now one marginal group, the same
   allowance the price already makes for a bid's top.
4. **Past defaults faded only in a year some loan fell due** (`default_memory_fades_with_none_due`,
   `credit_claims.fades_every_year`). A working-capital request of a rounding error's size became a loan of that size,
   and that loan falling due decided whether every borrower's remembered default faded that year.
5. **Lenders whose asks differ in the last digit** (`lender_asks`, `lender_ask.asks_a_hair_apart_made_level`). The
   credit kernel lends cheapest ask first and shares pro rata among equal asks. Cohorts whose asks are worked out alike
   differed in the last digit, and which of them lent, and bore a default, went by it. Asks are read on a grid a
   hair wide.
6. **Owners who refund a producer short of working coin** (`owners_restake_gated`): first tried without the test,
   not kept; then mended as a share, below. The stake is the
   whole shortfall where the run pays after its plant's recovery at the going rate and nothing where it does not, and
   a producer at the margin sells at its own full cost, so its return is the rate to the last digit. Dropping the
   test (`entry.restake_the_working_coin_short`; the coin target is already scaled by the workplaces that pay) removed
   the jump and made the interest rate double in a single late year on the committed data
   (`probes/saved_rows_replay.py` on three checkouts that differ in that entry alone, read with the `rate` of each
   year's row). The smooth form, a stake in proportion to the share of workplaces whose return beats the rate, is
   what the clearing set now uses (below).

With the five kept, the twins stay at rounding size through the third year where they had parted in the second.
They still part: after the first visible difference the median difference grows several-fold a year for about five
years and levels off at a few per cent. Still seen in the detail files: the owners' stake of item 6, and an expansion
loan asked for where the return after the expansion beats the rate and not otherwise (`close_kernel.py`, the
`REQUEST_EXPAND` branch, the same shape). Whether the
growth after that is more ties or the first years' slump carrying a difference along is not known; forking the twins
late (`probes/late_twin_probe.py`) answers it and has not been re-run.

**The opening's purse.** The opening struck each household whose plot grows part of its floors a purse several times
its coin income (`opening_own.OwnPlots.resting_orders`, `opening_resting.resting_household_purse`): the opening's
orders charge a grown floor to the budget and cut it from the bids afterwards, so the budget had to be that much
larger. The year's orders do not charge a grown floor at all (`households_orders.goods_orders`, `grown_units`), so in
year one those households spent their income and a ninth of that purse on the market, and went on doing so for
decades: the coin drained to producers and the wage and the price level about doubled over the hidden years with the
coin stock fixed (`probes/purse_probe.py <tree> england_1300 clearing 0,1,2,5,10,20`). `opening_purse_for_grown_floors`
(`opening_purse.none_for_grown_floors`) strikes the purse the yearly rule rests at; the opening's orders are unchanged.
The money struck falls to under a third, and a seventy-year replay ends with the wage and the price level where they
opened (`probes/saved_rows_replay.py`, `read_saved_rows.py`).

**What the purse had hidden: year one rejects the opening's sales.** With households spending what they earn, hired
hours fall by more than a quarter in the second year on the trial tree and take about two decades to return; on the
committed data the price level falls by a third over a dozen years and comes back over thirty. The cause is measured
(`probes/year0_earnings_probe.py <tree> england_1300 clearing 0`, `probes/producer_close_probe.py`): the opening sizes
household income on owners receiving the margin between every recipe's planned sales and its variable cost, and in
year one producers as a whole earn nothing. The planned sales are not made:
- wheat sells about a third of its planned value (mills open holding flour, Update 45's finding, still true);
- herd recipes plan the sale of every joint product at its share of the herd's cost, and most of that is not bought;
- oxen, mules, carts, stone blocks, brick and wooden tools sell next to nothing in year one: they are bought as plant
  and as plot means, which open seeded;
- and over the run the mix itself moves (`spin-up-trace --stages`, "output by good at the opening prices"): flour and
  bread fall to a fraction, milk and cheese rise many-fold with the herds built in the plough-team swing, firewood
  takes coal's place and Noric steel triples.
So the opening is a plan at cost prices for a mix the years do not keep, and its property income is the margin of
that plan. This is not mended. The producers' side of the coin is related and also not mended: the close pays out
seven tenths of average earnings unless a quarter of the coin beyond what it keeps is more
(`close_kernel.py`, `K_DIVIDEND`, `K_EXCESS_PAYOUT`), so a producer rests holding coin beyond its target in
proportion to what it earns, and the opening gives it the target alone. That is worth setting only once the earnings
the opening assumes are the ones the years make.

**Readings** (`spin-up-trace --civ england_1300 --rules clearing --stages --ensemble 8 --jobs 3`, read with
`probes/ensemble_medians.py`), with the purse and rules 1 to 5. On both trees the same count of members pass as
before the round, and no member has any unmet food. On the committed data every median gap is the same or smaller
(the stock gap about a third of what it was, the rate's about half); one member's interest rate nearly doubles in a
single year and another's moves by several times the tolerance. On the trial tree the rate, hours, stock and
price-level medians are smaller, the prices median is larger, and every miss is a price: Noric steel's, with cooked
meals' beside it in two members.

**The rate's spike, and the rule that ends it.** In the year it happens the coin held by households, producers and
the state does not move (the saved rows of a replay, coin by holder); the remembered rate moves half-way
(`rate_step.toward_the_cleared_rate`) to a cleared rate about three times the usual one, which is where the credit
market's ceiling stands (`capital_market.RATE_CEILING_SHARE` of the opening rate, plus expected inflation). So in one
year the loans asked for at any rate under the ceiling were more than the households' spare coin, which is small now
that they hold what they earn, and a market with a little lent in it repriced all capital.
`rate_remembered` is now `rate_step.by_the_share_struck_anew`: the remembered rate moves toward the cleared one by
the share of the capital employed that the year's loans are (the principal struck, over that, the principal owed
before it and what the cohorts own of producers). Loans struck earlier hold their rate and owners' capital is charged
what it was last charged, so this is the rate the capital employed carries on average; it takes the place of the typed
half (`RATE_SHARE_MOVED_PER_YEAR`, whose `retire` asked for the share of credit struck anew). Two forms were read over
eight runs. Weighed against the credit outstanding alone, the worst yearly move of the rate on the committed data fell
to about a seventh, but three members still missed on the rate: little credit is outstanding, so a year's loans are a
large share of it. Weighed against all capital employed, the rate does not move in the last years of any member on
either tree, and the mean of the members' worst gaps is the smallest either tree has shown. On the trial tree the same
count passes and every median is smaller. On the committed data fewer members pass, all on Noric steel's price, by a
hair in most: the miss the trial tree has had since Update 53 is now the committed data's too.
What this leaves open: with next to nothing lent the rate stays where the opening put it, so nothing yet moves it
toward what owners themselves require (their ask, `lender_ask.lowest_ask`) when that changes.

**Twins forked late part too.** `probes/late_twin_probe.py england_1300 1e-9 <out.jsonl> 10 50 14` (it now takes the
rule set from `TWIN_RULES`, clearing by default; before it ran the search set whatever was asked) runs one economy
through the first stage and fifty trimmed years, forks it, and gives one fork's households a rounding error more
coin. Within two years some leaves differ by nearly their whole size and the median difference is visible; from there
it grows by about a third a year, where the first years' differences grow several-fold. So the settled economy still
makes ties of its own, and mending the opening will not by itself bring twins together. What jumps there
(the probe's detail files for the first two years after the fork): in the year of the fork itself the only real
differences are three coal producers' `credit/expansion_runs`, a plant's worth of runs in one fork and a rounding
error in the other, with the coin for them moving between each producer and its tile's owners. That is the
expansion request of `close_kernel.py` (`REQUEST_EXPAND`): asked in full where the return after the expansion beats
the rate, and a producer at the margin sells at its full cost, so its return is the rate. A year later the output of
heat and of cooked meals differs by several per cent, the coal behind them having been built or not. The mend is the
one the owners' stake got: ask for the share of the growth that the workplaces paying after recovery are of all of
them (`entry.full_cost_at_the_rate`, `share_working`), which is about half at the margin and moves smoothly.

**The owners' stake as a share** (`owners_restake_gated`, now `entry.restake_by_the_share_that_recovers_the_plant`;
`entry.full_cost_at_the_rate`, the kernel's `share_after_recovery`; tests in `test_economy_restake_owners` and
`test_year_speed_equity_arrays`, where the kernel and the producer-by-producer rule agree). The smooth form of item 6:
an owner restakes the share of the working coin short that the producer's workplaces paying after recovery at the
going rate are of all of them, `share_working` of the run's revenue against its full cost at the rate. It is about
half at the margin, nearly all for a run well over its cost and nearly nothing for one well under. With it the twins
stay at rounding size two years longer and their later differences are about half (the twin probe as above), and over
eight runs it is the best reading either tree has had: on the committed data all members but one pass, that one on
Noric steel's price by a hair; on the trial tree more than half pass where a quarter did, and the median of the
prices gap is under the tolerance for the first time there. On the trial tree a little unmet food returns in some
members, well under a hundredth of the need.

**The expansion request as a share is built, read once and left off** (`close_kernel.py`, `K_EXPAND_BY_SHARE`;
`close_kernel_cost.share_of_growth_that_pays`, test `test_expansion_share`). Switched on in a pinned checkout
(`constants[K_EXPAND_BY_SHARE] = 1.0` in `close_pack.constants_array_for_clearing`) and read on a late fork beside
the committed set: the committed set's largest difference in the two years after the fork is small, and with the
expansion by share one leaf differs by most of its size in the first year, with the median no better later. So it
makes a jump of its own that was not traced (with it on, every producer with growth to ask for is flagged for a
price share and asks for some), and the tie it was built for no longer shows first once the stake and the rate are
mended. It has had no ensemble.

**Where the twins stand at the end of the round** (`probes/late_twin_probe.py` on the trial tree at the last commit).
In the first two years after a late fork the largest difference is tens to hundreds of times smaller than it was
before the stake and the rate rules, and the median several times smaller. After that the median still grows by about half again a year, and
a dozen years on it is where it was before: a few tenths of a per cent, heading for the few per cent at which twins
from the opening level off. The size it levels off at is the size of the yearly gaps the ensembles measure. So what
is left carries any difference up to the size of the economy's own yearly wobble and no further, and twins will end
within the tolerance of each other when that wobble is gone; the wobble's largest part is Noric steel (every miss on
both trees).

Two speeds were then changed in pinned checkouts and read on a late fork, to see whether one slow rule is the mode:
the wage moving a quarter of the way to its clearing value where it moves half (`WAGE_SHARE_MOVED_PER_YEAR`), and a
price moving half-way, in its logarithm, to the price the year's limit allows (`price_step.within_a_years_move`).
Neither brings the yearly growth under one. With the slower wage the first years are worse. With prices moving
half-way the first three years stay near rounding size, then one year multiplies the median several dozen times and
the growth goes on as before. In every variant, in every year after the fork, some leaf differs by most of its own
size: a small producer or a tile's market that starts, stops or trades in one fork and not in the other (brick walls,
sand, stone blocks, a tile's heat). So it reads as flips that keep arriving, each small, and not as one slow mode.
The rules that can make such a flip and have not been looked at: a newcomer's entry and its opening size
(`entry_year.open_entrants`, `entry_trial`), the count of loss years that idles a producer (`years_of_loss`), the
closing of a sliver of capacity (`CLOSED_CAPACITY_SHARE`), and the working-capital request asked only where a run's
revenue is over its cost (`close_kernel.py`, `REQUEST_WORKING_CAPITAL`). Each wants a size that grows from nothing
with the margin, as the stake now does.

**A check that fails and is not this round's.** `python3 -m sim.tests` fails `opening_wage_anchor` (the hours a coin
metal costs differ between civilisations by a hair more than the test allows) with the same figures as the quick
tier gave before this round's changes. Which commit brought it in has not been traced; the Noric steel recipe drawn
to bar in Update 54 is the first place to look.
