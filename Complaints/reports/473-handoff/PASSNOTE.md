# Passnote: Complaint 473, the agent economy's spin-up never settles

For whoever picks this up next. It says what the goal is, where the work stands, how to measure, what was learned,
what was tried, and what to do first. **Start with section 6g and section 7**; section 6f is where the standing
(`search`) rules were left, and sections 2 and 6a to 6e are the history that led there. The detail behind every claim is in
`Complaints/473-the-agent-economy-spin-up-never-settles-so-the-opening-is-a-point-on-a-cycle.md` (Updates 24-39) and the
owner's answers in `Complaints/reports/473-owner-questions.md`. Figures are not repeated here: each claim names
the command that measures it.

## 1. The goal

Before a game, a hidden spin-up (`sim/markets/spin_up_run.py`: a first stage, a workforce trim, a trimmed stage) runs
the agent economy until it is stationary, and `spin_up_settled` must pass: every watched quantity
(`sim/economy/spin_up_state.py`: price level, rate, real output, hired hours, producers' inventory value, unmet food
need, and the prices of the goods the opening basket spends most on) moves less than `SPIN_UP_TOLERANCE` a year over the
last `SPIN_UP_MEASURED_YEARS` (`sim/markets/spin_up_gap.py`). 473 closes when that holds for every shipped civilisation
(`england_1300`, `han_china_100ad`, `mexica_1500`, `norse_900ad`, `rome_100ad`). Complaints 970, 511, 519, 526, 607,
545, 608, 554, 557 and the Rome group 960-963 wait on it.

The owner's requirements, which any change must keep:
- **Settled is a fixed point, and the economy must not be chaotic** (the owner's answer to question 1). The check is not
  to be weakened or redefined. A small nudge must move the economy a small step: doubling iron's price should move
  each good's price by about its iron cost share and leave the rest close to where it was.
- **Small goods do not decide it, and the economy takes a change without spiralling** (the owner, 2026-11-17: "I
  should be able to add a new good, remove a good, double the price, 1/10th the price of anything, and the economy
  would not suddenly spire out of control"). The settle measure therefore weighs each watched price by the year's
  spending on it (Update 35), and `perturb_probe.py` is the test of the second half.
- The project rules in `CLAUDE.md` (no hardcoded outcomes, no content ids in the engine, every heuristic declared with
  a `retire`, TDD, a test calls one function, no figures in markdown or comments).

## 2. Where it stands

Branch `economy-settles-not-chaotic` (on top of the merged `spin-up-settles`). Merged, each with a rule test (Updates
30 and 31 give the mechanism and evidence):
- Labour poaching is continuous in the employers' standing (`sim/labour/market/clearing.py`, `clearing_tail_kernel.py`).
- Household work is counted over the labour year's working days (owner question 7), and hiring servants is continuous
  in the budget and gradual (`households_work.py`, `household_servants.py`, `household_work_year.py`).
- The coin-metal opening check asks a metal-paid money that the mint's price covers the making cost (owner question 4).
- Households' durable purchases replace wear and close a share of the gap to the stock wanted; affordability falls
  smoothly (the former unmerged `durable-demand-continuous` patch).
- `requirements.txt` lists shapely (owner question 5).
- Expected inflation takes up a surveyed share of a year's surprise where it took up half, so the rate a lender asks
  no longer follows each year's price noise (Update 31).

Not settled. What moves, by civilisation (section 3 says how to measure):
- Norse: far calmer than before (household work was most of its swing); hired hours and output still move by one to
  two times the tolerance, the rate by about the tolerance, inventory value by many times it.
- England: hired hours, output, the price level and the rate move by about the tolerance or a little under it on
  average, with end gaps about at it; inventory value by several times it. Its price level falls through the whole
  spin-up because its money stock does (section 4).
- Han: hired hours, output and the price level move by one to two times the tolerance and the rate by under twice it;
  inventory value and the watched prices by many times it.
- Mexica: its output shrinks through the whole spin-up; not traced.
- Rome: not re-measured on this branch (its replay is slow and holds much memory).

## 3. How to measure (read this before changing anything)

**One run judges nothing, and eight end gaps judge little.** Two spin-ups whose households' cash differs at the
rounding level end in different places, and the end gap's spread across eight members is as large as its median. Use:

```bash
# every year of every member (members run one after another in one process), then each quantity's mean yearly move
# over the trimmed stage beside the end gap the check uses
PYTHONPATH=. python3 Complaints/reports/473-handoff/probes/ensemble_years.py england_1300 8 /tmp/years_england.jsonl
python3 Complaints/reports/473-handoff/probes/ensemble_moves.py head=/tmp/years_england.jsonl
# the committed command (end gaps and trends per member; members in parallel)
python3 sim/simulator.py spin-up-trace --civ england_1300 --stages --ensemble 8 --jobs 2
```

Compare two rules on the mean yearly move, on at least England, Norse and Han: a rule that calms one has more than once
made another swing.

**To find where a difference grows: twin runs** (`probes/twin_probe.py`, read with `show_twin.py`, `show_states.py`,
`show_detail.py`). Two economies from one opening, the second with households' cash scaled by a rounding-sized factor,
are stepped side by side and their whole records compared leaf by leaf after every year. `late_twin_probe.py` forks
the twins from one saved economy late in the trimmed stage; `phase_probe.py` compares what goes into and comes out of
the lending, planning and labour phases of one year; `hire_probe.py` looks inside the labour clearing. A difference
that jumps by many orders of magnitude in one year and one section is a discontinuity; follow it to the rule.

**To find what cycles: one run year by year.** `series_probe.py` (output by good, each labour market, each producer and
cohort, holdings by good) with `analyse_series.py`; `wage_probe.py` (one labour market's wage rule: last wage, goal,
reservation, hours offered, wanted and hired); `labour_totals_probe.py` (hours offered, wanted and hired over all
markets). The older probes of Updates 24-29 are beside them. All are scratch scripts written against the commit they
were used on: run them from a checkout with `PYTHONPATH` set to it.

**Pinned trees.** Run long measurements on a detached worktree pinned to the commit, never the checkout you are
merging into (`git worktree add --detach ../pin_<name> <commit>`).

**Machine limits.** A year of England or Norse takes about a second per economy with numba, Han a few times that, Rome
far more. Compiling the kernels for a tree takes several minutes and several GB in each process that does it, and a
new tree path or an edited kernel file compiles again; a replay holds one to a few GB. On a 16 GB, 4-core container
two compiles, or one compile and a Han ensemble, are the most that fit: more were killed for memory. A killed worker
aborts an ensemble with `BrokenProcessPool` and an empty output: check the `.err` file, not only the exit code. Do
not set `NUMBA_CACHE_DIR`: a directory kept by hand runs stale code after a kernel file that other kernels call is
edited (numba does not recompile the callers), and a round of measurements was lost to it (section 6e). The engine's
own cache directory is keyed on the source and shared by every worktree of the checkout (`sim/kernel_cache.py`).

**Environment.** `pip install -r requirements.txt` (numba, shapely). A container restart drops installed packages and
kills background runs silently. `ROME_KERNEL_CACHE_KEY=kernels` for edit-test loops.

## 4. What was learned

Each is in Complaint 473 with its evidence.

- **The first amplifier was poaching** (Update 30): hours moved between employers on which stood a hair higher.
  Fixed. The difference between twins forked late in England's trimmed stage grew several hundredfold a year before
  and grows about fourfold a year now (`late_twin_probe.py`): much slower, and still chaotic. The first years of the
  first stage amplify faster than the late ones. Until that growth is under one, members of an ensemble end in
  different places and the fixed-point test cannot pass.
- **England's and Norse's swing in hours was the households' own time** (Updates 27 and 30): household work counted
  over the civil year against a labour year of working days, and a yearly all-or-little choice to hire servants on last
  year's wage. Fixed.
- **A durable's purchase was the whole gap to the stock wanted** (Updates 29 and 30), an accelerator on a good whose
  making is most of England's measured output. Fixed by the stock-adjustment rule, which calmed England and Norse once
  the two causes above were gone (it had not, measured before them).
- **The money stock wears away** (Update 30). England's opening places its silver smelters on a route whose ore
  nothing in England mines, the mint strikes a small share of the coin wear, and the price level, the wage and the
  workers' reservation fall together at the wear rate with real balances level. Norse's and Han's money stocks also
  fall by their whole yearly loss on this branch. A fixed point of the price level needs a coin-metal chain the
  civilisation's tiles can supply at the opening, sized to the loss.
- **A quarter of England's offered hours go unsold in every year** and the wage stays a steady multiple of the
  reservation (Update 30; Complaints 608, 963).
- **The rate is the cheapest lender's ask every year** (Update 28): time preference plus expected inflation. The
  expectation took up half of each year's surprise; it now takes up a surveyed share (Update 31), and the rate moves
  by about the tolerance. What retires the share is a weight that follows how lasting the surprises have been.
- **The money stock falls in every metal-money civilisation, and prices and wages fall with it** (a correction:
  the settle test compares consecutive years, so a steady fall under the tolerance a year passes; the larger falls fail)
  (Update 31, Complaints 981 and 982). The opening's choice of the coin metal's recipes returns one phase of a cycle
  (`coin_passes_probe.py`); ores with no deposit on the economy's tiles, and the jarosite ore, which is tied to no
  deposit anywhere, are dug with no limit (`unsited_probe.py`); and the money stock is so large (households rest at
  years of income in coin, `money_ratios.py`) that its yearly loss is more metal than the ores give. On a scratch copy
  with a consistent silver chain England's money stock falls about a quarter as fast and its price level about a
  third as fast, and the lead that comes with the silver piles up unsold (Complaint 981). Owner questions 8 and 9 ask
  what to do; both are answered and Update 32 says what was built and what it showed.
- **Inventory value is a small share of a year's output**, so its relative move is the goods markets' yearly residual
  magnified. The bulk goods that carry it end a year with nothing left or a large share of a year's output left, in
  the same years as one another (`analyse_inventory.py`): look at the households' spending as a whole in those years
  before any one market.
- **Inventory value lumps come from buyers** (Update 29) and from single goods whose price creeps up and falls back.
- **The opening solver is not proportional** (Update 25).
- **Mexica's tool makers** (owner question 6): judging a learning crew on the cost of the crew it will become makes it
  run, but only a fraction of a run: entry sizes it to nothing (Update 30).

## 5. Tried and not merged

Patches are in `unmerged/` (against the `spin-up-settles` commit they were made on); branches are pushed.

| Patch or branch | Rule | Why not merged |
|---|---|---|
| branch `opening-cash-at-the-yearly-steady-state` (the `opening-grown-floor-budget` patch re-applied) | the opening meets own-plot floors before sizing the budget, as the yearly rule does (owner question 3, option a) | alone it calms England and Norse; on top of the durable rule England's hours move more and Han's hours and wage swing far more. The cause in Han is not traced |
| branch `learning-path-plan` | a crew still learning judges whether to run on the discounted cost of its learning path; entry takes the same path (owner question 6) | Mexica's wooden-tool crews go from no runs to a fraction of one: entry sizing still holds them to nothing, so it does not yet do what it is for |
| branch `sold-out-ramp-and-margin`; its halves on `ramp-only` and `margin-only` | (a) a producer counts its market's unmet demand in proportion to how nearly it sold out, on a narrow ramp where there was a rounding-share threshold; (b) the margin-entry streak is a standing that moves by how far the price stands from the entry price, entry goes ahead in proportion to it, and a recipe's entry is drawn in proportion to how far the price stands above its entry price | both rules are amplifiers the late twin probe found at the head, and both have rule tests; with both a late twin difference on England stays at rounding for three years and is orders of magnitude smaller after five, and with either alone it grows as at the head (Update 31). On the yearly moves England is level with all three; (a) alone makes Norse's hours and output move about twice as much, (b) alone somewhat more in the mean. So (a) is what swings Norse: anything that makes producers count more unmet demand makes them chase it, and the rule it smooths (a producer adding its market's unmet demand to its own expected sales) is the thing to change before the ramp can go in |
| `inflation-trimmed-mean.patch` | observed inflation a weighted trimmed mean | the rate moved as much or more |
| `stock-offered-in-tranches.patch` | held stock offered as up to four lots of a year's sales | inventory value moved as much |
| (not kept) | producers plan no stock cover and the ask only falls with unsold stock | prices fell every year: the step that raises an ask when stock is under its cover is what raises asks between years |

## 6. Owner questions

The first seven are answered (`Complaints/reports/473-owner-questions.md`, top). Done: 4, 5, 7. Question 1 is the
standing requirement of section 1. Question 2 needs nothing. Questions 3 and 6 are built on branches and not merged
(section 5). Questions 8 (what households hold their wealth in) and 9 (whether a civilisation has an ore the catalogue
lists nowhere on its tiles) are new in Update 31 and not answered; the price level waits on them.

## 6a. Where it stands after Update 32 (read this before section 7)

The owner answered questions 8 and 9; Update 32 says what was built (an ore with no deposit is dug nowhere, a deposit
type names its own ore, the opening's recipe choice settles, two researched deposits), what the research found (the
coin silver of England and the Norse was imported; the loss rates are not too high; coin was about a fifth of a
year's income) and one correction (the settle test compares consecutive years, so a steady fall under the tolerance
passes). Not merged: branch `money-at-the-yearly-steady-state` (opening without the coin hoard: the yearly rules
rebuild it out of the producers' coin and the economy ends smaller).

The thing in the way now is upstream of every amplifier: **the first years do not reproduce the opening.** Output
falls by a fifth in two years, households plan to spend about a third more than they can, the unspent coin piles up
with them and the wage and prices slide for decades (`household_accounts_probe.py`, `series_probe.py`). Update 33
starts on it with `first_year_probe.py`, `first_year_labour_probe.py` and `producer_inputs_probe.py`: one cause is
fixed and merged (an area short of people left the trades staffed last with nobody), together with the grinding
change that keeps Norse out of a zigzag the fix made more common. What Update 33 lists as found and not fixed is the
work to do next, in this order:
1. a producer hires and pays its hands before the year's inputs are bought, so one input that does not arrive (salt
   for the wool producer) costs it the wage bill and its coin, and everything downstream stops;
2. the opening sizes a producer past what its land or its tile's hands allow (wool at twice its pasture; the busiest
   tile wants a quarter more hours than it has);
3. a thin, cheap good takes most of a need's planned spending (cap a good's share by what its market usually trades);
4. labourers are offered exactly the hours wanted and seven eighths are hired; farmers' spare hours take no labouring
   work within the year.
Complaints 608 and 960 to 963 are the same fall on Rome. Owner questions 10 to 12 are open. Judge Norse on 24
members, not eight: its members fall into a calm kind and a zigzag kind, and eight cannot tell a change in how many.

## 6b. Where it stands after Update 34 (history; section 6f replaces its order)

Update 34 took the first item of section 6a (the first years do not reproduce the opening) and found four faults in
how the opening is built and one in the hiring rounds, each fixed with a rule test: a site-bound recipe with no
declared site stood whole on one tile; a processor tied to its input's site got no tile when the hands there were
spoken for; an employer with most of a market's posts could not staff them;
the opening ignored the land limits it had itself cleared (holding producers to them closes wheat and cheese, whose
plough teams and milk no opening producer makes: owner question 15); an input's price limit ignored the wages
already committed. The settle test now reads inventory
value against a year's output (owner question 11).

Measured on the head (`ensemble_years.py`, then `ensemble_moves.py`; England 8 members, Norse 24, Han 12):
- **England: every total (hired hours, output, price level, inventory value, rate, unmet need) and the wage move
  under the tolerance, on average and at the end gap.** What still fails the check is single watched prices: steel
  slides and zigzags, carts zigzag, and shoes (and in some members bread) have no price for years, which counts as a
  full move.
- **Norse: the price level, rate, unmet need and wage are under the tolerance on average; hired hours are about at
  it, output and inventory value about half as much again.** Its economy now keeps about three quarters of the
  opening's hours where it kept about half.
- **Han: the price level is under the tolerance and the rate about at it; hired hours, output and the wage are
  between one and a half and two times it** (hours were over three times it and the wage many times). Its hours and
  output still shrink through the trimmed stage, and unmet need and inventory value move by several times the
  tolerance.
- All three still fail on the watched prices. `spin_up_settled` passes for none.

Tried in this round and not merged, each measured on ensembles (Update 34 has the figures): the households' mix
anchored on usual spending, producers hiring within their inputs' reach, a sited-input processor placed per market
(better first year in Han, larger yearly moves in Norse and Han), holding the coin stock, and leaving wheat and
cheese open.

What is in the way now, in the order to take it:
1. **Han and the Norse lands are hungry from the first year** (`hunger_probe.py`): about two fifths of Han's food
   need and a sixth of Norse's. In Han the hungry tiles are fertile ones where producers outbid the household plots
   for all the land and then work about two fifths of their runs, because the iron tools the runs wear do not arrive
   and the work is done by hand; in the Norse lands they are the tiles with no farmland, with coin and no food
   reaching them. For Han start with the tools: why its iron chain opens at next to nothing while its ores are dug
   (`opening_sizes.py`), and whether the farms get the wooden tools the opening sizes in their place
   (`producer_inputs_probe.py` on a millet farm and on a wooden-tool maker). Then trace what the merchants carry in
   the first year against what the opening's placement needs moved (`first_year_probe.py` shows England's makers one
   tile away from the only ore working a third of their runs).
2. **A good in short supply is rationed for years because its price cannot leave the band above its cost, and the
   rationing is pro rata among households and makers alike** (Update 34). England's shoemakers lose their leather
   and Han's farms their tools to household spending, and Han's hunger follows from the second. Serve first the bids
   that would pay most (a bid's maximum price) inside a priority tier: `goods_market_ration.ration` and its kernel
   twin `goods_market_kernels.serve`, with the packers that order bids into tiers (`goods_market.py`,
   `bid_columns.py`, `goods_pack_kernel.py`, `goods_market_demand.tier_bounds`). Probably the largest single step
   left for Han.
3. **The money stock falls every year in every civilisation** (owner question 13). Holding it for the length of the
   spin-up does not help the check (England the same, Norse a little worse); over a long run the fall takes the wage
   and the price level with it. A long-run matter, behind the two above.
4. The single goods: steel, carts and draught animals (zigzags), the unsold co-product, and the data that makes
   raw leather clothe a household better than the shoes made from it (owner question 14).
5. Rome and Mexica have not been measured on this tree.

## 6c. Where it stands after Update 35 (history; section 6f replaces its order)

Update 35 followed the owner's direction of 2026-11-17 (section 1). Five fixes, each with a rule test: the settle
measure weighs each watched price by the year's spending on it; the opening's supply fit serves a maker's plant
upkeep before it cuts the other users; the opening never sizes plant on a working share under the one at
break-even (a price a tenth of cost had sized plant and coin larger by many orders of magnitude); a producer
that lost money no longer closes workplaces its expected sales still call for; and a price under what a unit costs
is pulled up to it in full, sold out or not. The fourth removed the Norse lands' tipping point: an input shortage
made the farms work by hand at a loss in a market short of grain, and the loss rule closed a quarter of them a
year (Update 35 traces the whole chain from the tar burners' wood to the farms).

Measured on the head (`ensemble_years.py`, then `ensemble_moves.py` and `member_gaps.py`):
- **England:** every total under the tolerance on average; five of eight members pass the whole check, the rest
  fail by a hair on one quantity or two.
- **Norse:** every checked quantity under the tolerance on average, no split into a collapsed branch, hired hours
  near the opening's; two of twenty-four members pass. A slow rise of output and hours remains, and about a fifth of
  the food need is unmet for good.
- **Han:** about as it was: hired hours and output a little over the tolerance, unmet need and inventory value two
  to three times it, no member passing, hired hours falling through the whole spin-up and a third of the food need
  unmet from the first year.
- Perturbed runs (`perturb_probe.py`) stay bounded in England and the Norse lands; the Norse ones land far apart.

What is in the way now, in the order to take it:
1. **Unmet demand does not draw supply across market areas** (Update 35, "Found and not fixed", first item; the
   Norse lands' hungry seventh). Three steps, each small: (a) a market with buyers and nothing on offer should not
   remember the national making cost, which is under the price where the good is grown; let its remembered price
   rise with the unserved bids at the pace a sold-out seller raises its ask (`goods_remember_kernel.signals`,
   `year_remember.remember_one`, `market_quote.no_trade_quote`, `goods_market_rows.bids_only_quote`), capped at the
   best unfilled bid; taking the bid itself is wrong, since a household's ceiling for a dear good is its whole need
   budget (`quote_probe.py` shows it); (b) the volume merchants learn for a market should count its unmet demand
   (`year_close.learned_prices`, `record.goods.unmet`), so `merchants_shares.room_left` is not nothing where nothing
   is sold; (c) the opening's merchants (`opening._open_merchants`) sized on what its placement needs moved between
   areas. Two more rules meet these on the way and need the same look: households bid only for what is on offer
   (`market_memory.offered_price`), so after the first year the only bids for grain in those areas are the mills',
   whose ceilings sit under the landed cost; and a market whose only ask stands above its best bid remembers the
   bid, which is not a price a household can see. Measure with `hunger_probe.py`, `hungry_area_probe.py`,
   `quote_probe.py` and `merchant_beliefs_probe.py`.
2. **A maker closed for want of buyers does not come back when they return** (the iron-ore miners in Update 35):
   closure at a sliver of past scale and regrowth by a share of what is left. Let a maker with no plant grow toward
   its buyers' call from any size (`capacity_growth.grown_capacity` takes a step of the capacity it has), and look
   at whether a maker with no plant needs a capacity at all.
3. **A price moves a few per cent a year and capacity a quarter** (`ask_adjust`, `producers.OUTPUT_CHANGE_SHARE_PER_YEAR`):
   a good opened at a wrong price loses its makers before the price finds its cost, which is why the perturbed
   Norse runs land low. A sold-out maker whose cost a unit rose (hand work, a dearer input) should pass it on.
4. Han's hunger (section 6b, items 1 and 2: the farms' tools and pro-rata rationing).
5. England's last hair: steel's slide and zigzag, bread's makers (their ask is capped under their cost).
6. The money stock (question 13), then Rome and Mexica, unmeasured on this tree.

## 6d. Where it stands after Update 36 (history; section 6f replaces its order)

Update 36 traced Han's first-year hunger to the opening contradicting its own first year, and fixed three things,
each with a rule test: a recipe bound to its own site (felling) takes no cropland; households open with the tools
their plots wear; each opening pass sizes its demand on the plots the solve's land markets have left. Update 35's
last fix (a price under cost is pulled up in full) took England from two to five of eight members passing.

Measured on the head (`ensemble_years.py`, `ensemble_moves.py`, `member_gaps.py`):
- **England:** five of eight members pass the whole check; the rest fail by a hair on one quantity or two.
- **Norse:** one of twenty-four passes. Hired hours and output move about a third over the tolerance on average
  (medians under it); about a fifth of the food need unmet late in the run, less in the first twenty years.
- **Han:** none passes. About a twentieth of the food need unmet for thirty years where over a third was; output
  and the wage move by several times the tolerance while hired hours fall to a third of the first year's.

What is in the way now, in the order to take it:
0. **Trade between food areas comes first after all** (section 6c, item 1). Update 36's last trace shows the Norse
   tool shortage, and so the farms' hand work behind item 1 below, starts in an unfed area: the ore tile's
   households stop selling hours when no food reaches them. Han's one area with no grain farm is the same gap. The
   whole of it: (a) the remembered price of a market with buyers and nothing on offer; (b) the volume merchants
   learn where nothing is delivered; (c) a household sees a seller's ask only when the market's remembered kind is
   an ask, and a market with a low bid and a higher ask remembers the bid (`goods_table_quotes.quote_of`,
   `market_memory.offered_price`); (d) one merchant dares a share of a market, and the Norse lands open with one
   (`merchants.MERCHANT_MARKET_SHARE`, `opening._open_merchants`); (e) a merchant sells a year after it buys, so
   the opening must also put a year's carried goods in the importing areas. Seeding the opening's merchants with
   the flows its placement implies (stock landed, prices and volumes expected) and fixing (a) to (c) is the build.
1. **The workforce trim and the tight labour market after it** (Norse; Update 36). The grain farms slump for three
   years after the trim and the farmers' wage then alternates year by year. Look at what
   `economy_api.trim_workforce_to_expected_hours` leaves a trade whose employers work part of their runs by hand
   (the hours hand work takes are not the hours the runs' recipe states), and at a labour market with no idle
   hands (`recipe_coin_probe.py norse_900ad 0 45 millet_kg` shows both).
2. **Land between plots and farms** (Han; Update 36). Strict priority by bid hands every contested hectare to one
   side: the farms at the opening (a plot's own return is nothing at the opening's prices), the plots later. A rule
   that shares contested land in proportion to the bids, or leases that last, would stop the forty-five-year slide.
   Then the opening and the years would agree on who works the land.
3. **Trade between food areas** (section 6c, item 1): the Norse lands' unfed seventh and Han's one area with no
   grain farm (`area_first_year_probe.py`). Still the largest gap between the opening and the first year.
4. Section 6c, items 2 and 3 (a maker closed for want of buyers does not come back; prices move slower than
   capacity).
5. Owner question 16 (pasture and forest recipes take cropland; Han's poppy), question 13 (the money stock).
6. Rome and Mexica, unmeasured on this tree.

## 6e. Where it stands after Update 37 (history; section 6f replaces its order)

**A measuring rule first: never set `NUMBA_CACHE_DIR`.** The pinned worktrees of this work did, to keep their
caches apart. numba checks only the file a kernel is defined in, so a kernel that calls one in another file kept
the old code after that file changed, and a whole round of ensembles ran stale market kernels (Update 37). The
engine keys its cache directory on the source (`sim/kernel_cache.py`): leave it to that. A sign of a stale run is
two trees that differ in a kernel giving the same figures to four digits.

The owner (2026-11-18): the opening's figures are guesses that should be replaced by the years' own steady state, and
prices should clear as in a real economy. The upward half was built (a sold-out seller's ask rises as far as its
buyers' money goes, no band above cost, every producer a price taker), reported as harmless on stale kernels, and
reverted when a clean run showed it sets England swinging by a quarter a year. The code under `sim/` is the tree of
section 6d again; the change is `tried/prices_clear_upward.patch`.

Not measured, whatever earlier notes in the scratch outputs say: the four patches of `tried/` that make output or
prices answer faster, and the placement patch. Each needs a clean run alone.

Clean baselines on this tree (Update 37): England five of eight, the Norse lands one of twenty-four, Han none of
twelve. The sold-out raise with no band is, alone, what sets England off; with a seller reading its buyers'
schedules at cost in place of the buyers the band turned away, the swing is under half as large and still many
times the band's.

Order from here:
1. **The opening places makers where the years cannot supply them** (Han; Update 37 lists them: kilns on two tiles,
   presses away from the olives, farms sized on tools the ore cannot give). `tried/placement_beside_inputs.patch`
   holds two rules with tests: a market area that holds a processor's fixed input makes its own share; a crop only
   some tiles grow pulls its processors as a mine does. Measure each alone on the Norse lands and Han. The first,
   alone, leaves England's quantities as they are and its weighted prices a hair over (clean). The one run of both
   together on the Norse lands was on the reverted change's tree, so it is not a reading; it showed more hunger,
   which would fit mills moved away from where flour is eaten, so the second rule may need the pooling
   `_where_it_crops` does.
2. **Prices that clear**, the owner's direction. Under the band a sold-out seller sees the buyers it turned away
   and expands; a clearing price turns nobody away, so the seller needs another steady answer to a high price.
   Measure the patches of `tried/` together with `prices_clear_upward.patch`, one at a time, with the engine's
   cache; none of them alone is the test.
3. **Trade between food areas** (section 6d, item 0); `tried/trade_rules.patch` holds the two rules written so far.
4. **The workforce trim** (Norse; section 6d, item 1).
5. Han's slide is not the money stock and not the land rule (Update 37). What is left to test: the first year not
   reproducing the opening (item 1), and employers wanting fewer hours every year while labour stands idle
   (`labour_totals_probe.py`).
6. Owner questions 13 and 16; Rome and Mexica, unmeasured on this tree.

## 6f. Where it stands after Update 38 (read this first; it replaces the order in every section 6 before it)

**Measuring rules that cost a round of work each to learn.**
- Never set `NUMBA_CACHE_DIR` (section 6e). Run probes and ensembles with the engine's own cache, from a worktree
  pinned to one commit, with `PYTHONPATH` set to that worktree.
- Compare a change with a baseline run on the same commit with the same cache. Two trees that differ in a kernel
  and give the same figures to four digits mean a stale run.
- England eight members, the Norse lands twelve to twenty-four, Han four to twelve (Han's members take minutes
  each). Run at most two ensembles at once on a 4-core, 15 GB machine; a third, or a kernel compile beside two,
  gets processes killed for memory.

**The tree.** The code under `sim/` is what Updates 30 to 36 built; prices that clear upward were reverted
(Update 37). Clean baselines, all with the engine's cache: England five of eight members pass `spin_up_settled`,
the Norse lands one of twenty-four, Han none of twelve (`ensemble_years.py`, `ensemble_moves.py`,
`member_gaps.py`, `series_means.py`).

**Tried and kept as patches** (`tried/`, each with its tests; "clean" means measured with the engine's cache):

| Patch | Applies to | What it does | Measured |
|---|---|---|---|
| `prices_clear_upward.patch` | this tree | sold-out ask rises as far as buyers' money goes, no band; every producer a price taker; yearly ask step with no ceiling | clean, England: violently unsteady (Update 37); its no-band raise alone is the cause |
| `wanted_at_makers_cost.patch` | on top of the one above | a market's wanted quantity read at its makers' cost, so a seller still sees demand beyond what it sold | clean, England, with the one above: less than half its swing, many times the baseline's |
| `demand_at_revenue_over_cost.patch`, `sell_out_holds_expected_sales.patch`, `unsold_floor_at_cost.patch` | on top of `prices_clear_upward.patch` | other answers of output or price to a price that clears | **not measured cleanly** |
| `placement_beside_inputs.patch` | this tree | (a) a market area holding a processor's fixed input makes its own share; (b) a crop only some tiles grow pulls its processors | (a) alone, clean: England's quantities as the baseline's with its weighted prices a hair over (two of eight pass), Han as the baseline, the Norse lands a little calmer (Update 38); (b) not measured cleanly |
| `resting_producer_purse.patch` | this tree | producers open with the cash the year's close keeps | clean: England calmer, the Norse lands worse, Han as the baseline (Update 38) |
| `trade_rules.patch` | written before Update 37 | what a market with buyers and nothing on offer remembers; the market size a merchant learns | not measured; not enough alone to carry grain |

**What the readings say** (Updates 37 and 38):
- Under the band a sold-out seller sees the buyers it turned away and grows; a price that clears turns nobody away,
  output that has fallen does not come back, and the price runs up. Prices that clear need a steady answer of
  supply to a high price first.
- The opening's figures are not the years' resting figures: incomes (the opening counts about twice the property
  income the first year pays), producers' coin, capacity, some prices (England's steel glides down all run),
  where makers stand. Each corrected alone moves another (the purse calms England and unsettles the Norse lands).
  This is the owner's point that the opening is a guess.
- Han's slide (hired hours and output to about a third) is not the money stock, not the land rule, not the kilns'
  placement and not the producers' opening coin. Read so far: a third of hours offered unhired from the first year,
  the hours employers want falling every year, households' coin rising, producers' falling, most of the vessels and
  shelter floors unmet.

**The owner's open decision.** Two directions pull against each other: prices that clear (the owner's ask) and a
settled economy (the goal). The recommendation given was to keep the band for now, make the opening the years'
resting state and fix trade between areas, and come back to clearing once supply answers a high price steadily.
No answer had come when this note was written; ask before building on either side of it.

## 6g. Where it stands after Update 39 (read this first)

**The owner's direction (2026-11-20).** Rebuild the two core loops as "find the clearing value inside the year, then
move what carries between years a fixed share toward it", swapped in beside the standing rules and not in place of
them; and the headline test, "an economy should settle close to the same thing, even with a 5% change". The first
pull request is done when the hand-built economy rests and England passes the unchanged settle check. Neither
direction of section 6f's open decision was waited for: prices that clear are what was built.

**The smallest economy is the place to work.** The three-tile economy (`sim/economy/fixture_setups.py`) has the
fault on the standing rules and runs ninety years in seconds without numba (`ROME_NO_JIT=1`):

```bash
python3 sim/simulator.py spin-up-trace --fixture stationary --rules search --twin --years 90     # never rests; the twin drifts off
python3 sim/simulator.py spin-up-trace --fixture stationary --rules clearing --twin --years 90   # rests; the twin stays close
python3 -m unittest sim.tests.test_economy_rest_smoke                                            # what the clearing set is held to
```

A change is judged there first, by three things: the yearly moves once it rests, the gap to the twin, and where it
rests from a start five per cent off. Only then on a civilisation. The earlier rounds worked on civilisations, where
one reading takes minutes to hours and differs from run to run.

**The tree.** `sim/economy/rule_sets.py` names the year's swappable rules; a setup names its set and each phase asks
for its rule. `search` is the rules of section 6f, untouched and the default; `clearing` is the new set
(`docs/architecture/ECONOMY_AGENTS.md`, "Rule sets"). A game opens on `search` unless its configuration names
`economy_rule_set`. To run a civilisation's spin-up on another set without a configuration, swap `rule_sets.of` in a
scratch runner before running `sim/simulator.py` (Update 39 says how it was done), with its own `ROME_CACHE_DIR`:
the spin-up's cache key does not know about the swap.

**What holds and what does not** (Update 39 has each with its command).
- On the three-tile economy the clearing set rests, keeps a twin close, and answers a better yield or fewer people
  the way an economy should.
- A start five per cent off rests somewhere else (three expected failures in the smoke test): a producer's capacity
  depends on the path, and one bankruptcy idles every workplace of a recipe on a tile for a year.
- England on the clearing set slumps from the seventh year and ends far from settled. Not traced.
- The clearing set's object-level parts are about ten times too slow for a civilisation's year.
- Three capacity rules were tried and taken out (by margin; both ways toward what sales call for; growth only).
  Each failed for the same reason: the coin a producer keeps follows its whole capacity.

## 6h. Where it stands after Update 40 (read this first; it replaces 6g's "what holds and what does not")

**The clearing set on the three-tile economy.** It rests, a twin stays close, a start five per cent off rests in the
same place, and a better yield or fewer people move it to a new rest. All nine checks of
`python3 -m unittest sim.tests.test_economy_rest_smoke` pass. Run it after every change to the set; it takes well
under a minute with `ROME_NO_JIT=1`.

**The clearing set on England.** It no longer blows up or slumps. Read it with

```bash
python3 sim/simulator.py spin-up-trace --civ england_1300 --rules clearing --stages          # the settle check's own gaps
python3 sim/simulator.py spin-up-trace --civ england_1300 --rules clearing --years 110 --csv out.csv   # a longer look
```

from a worktree pinned to one commit, with its own `ROME_CACHE_DIR`. Output, hours hired and unmet need end inside
the tolerance; the price level, the rate and several prices do not. Update 40 says what each fault was and which
function now carries the rule.

**The one thing to understand before going on.** The designed opening has about a fifth of the hours on offer unhired
at the opening wage. The search set leaves them unhired and lets the wage drift down slowly, which is why it never
quite settles. The clearing set hires them, at a much lower wage (farms take fixed hours a run and are held by their
land, so little else can take the hands). So on the clearing set England's rest state is far from the opening the
game was designed around, and the spin-up's years do not get all the way there. This is not a fault of step sizes
and no tuning of the set closes it. It is settled one of three ways, and the choice changes what a game opens on:

1. Let the spin-up run until the clearing set rests and open the game there (more hidden years, or the opening
   seeded from a late year of its own spin-up, as section 7's older item 2 already proposed). The game then opens
   with nearly everyone hired and a low wage against prices.
2. Change the designed opening so that it is a state where the labour market clears: fewer hours on offer (hands
   whose hours do not sell work their own plots and do not stand in the market), or more for them to do. This is a
   change to the opening's sizing and to data, and it keeps the wage the opening was built around.
3. Keep the wage from falling while hands are idle (a customary wage). It keeps the opening as designed, but then
   where the economy rests depends on where it started, which is what the owner's headline test forbids.

Until the owner chooses, 1 is what the rules as built lead to and 2 is the one recommended here: it is the only one
that both rests in one place and keeps the designed wage.

**Still wrong, in order of how much they move England** (each is in Update 40):
- merchants size a cargo to what the destination usually trades, so a market that is short stays short;
- a producer with plant gets no more plant where its good sells out;
- a recipe that must buy inputs answers only last year's wage when hiring more;
- interest on a borrowed wage bill is in no figure a producer plans against;
- a by-product nobody buys falls in price for ever.

## 6i. Where it stands after Update 41 (read this first; 6h's three ways are decided)

**Decided.** The owner chose to correct the opening (2026-11-20: the opening was a rough plan, to be updated until
it is stable). Sending unsold hours home was tried on the small economy and fails the headline test (where it rests
depends on where it started; Update 41), so the idle hours stay in the market, the wage clears them, and the opening is
to be corrected to the state the rules rest at: nearly everyone hired, food dear against the wage, rents high.

**Done on the clearing set** (Update 41 has each with its test): a run's cost counts the coin it ties up; plant follows
the runs worked and is built from spare coin as well as on loans; input orders follow the hours hired, with the
plant's coin set aside first; merchants learn delivered plus unmet volume. Both small economies rest
(`python3 -m unittest sim.tests.test_economy_rest_smoke sim.tests.test_economy_rest_plant_smoke`).

**How to read England now.** `python3 sim/simulator.py spin-up-trace --civ england_1300 --rules clearing --stages`
prints the settle gaps and then "what the years moved": the opening's figures in the first year against the last. On
the fixes above, output, hours and unmet need end inside the tolerance; the table shows what the opening still gets
wrong (the share of hours hired, the wage against prices, coin by holder, the merchants' coin).

**What the opening gets wrong, largest first** (each is in Update 41):
1. It leaves about a quarter of offered hours unhired; most are people it parks in the plot trade, who offer the
   hours their plots do not take.
2. Its wage against food is several times what the years end at once those hours are hired.
3. It counts about twice the rent and profit income the first year pays households.
4. Producers end holding more coin and households less than it gives them (the spare coin is paid out a share a year).
5. The money stock wears down for decades before the mint strikes again.

## 6j. Where it stands after Update 42 (read this first; it replaces 6i's list of what the opening gets wrong)

**What changed.** A run of England several times the spin-up's length found eight more faults of the clearing set, each
fixed behind the seam with a rule test (Update 42 has them): the mint was shut out at its own price; an untraded market
left no quote; the wage jumped to its floor; the plot got only the hours nobody hired; a joint product's price decayed
to nothing and made a need look free; the one merchant borrowed every saver's coin for wages; the rate was remembered
whole. England no longer slumps or starves, in the spin-up or in the long run.

**The opening is corrected by the years, not by a second solve.** Rebuilding `open_economy` from its own spin-up's end
wages and prices was tried and diverges (Update 42). A game opens on the end of the spin-up, so "the opening is stable"
means the spin-up reaches rest. It does not yet: the ensemble
(`python3 sim/simulator.py spin-up-trace --civ england_1300 --rules clearing --stages --ensemble 8`) passes on hours
and unmet need, nearly passes on output, and misses on the price level, the rate, stock and the watched prices; its
trend column shows England still growing through the measured years.

**How to find the next fault.** Run long (`--years 150 --csv out.csv`), look for the year something breaks or the
quantity that drifts, then probe that market or rule in that year. Compare single runs with care: members a rounding
error apart differ by a few points in every gap, so judge a change of that size on the ensemble.

## 6k. Where it stands after Update 43 (read this first)

**Done since 6j.** The merchant offers where it stands what it cannot carry and no longer buys cargo with the coin its
held stock needs for carriage; households count on the servants they were served, not the ones they planned. The
second was most of what the years did to the rough plan: hours hired now rise by under a tenth over the spin-up.

**The check.** The ensemble passes on hours, output and unmet need in nearly every member and is at the tolerance on
the rate; the price level, stock and the watched prices still miss by a few points.

**The largest thing left is the money stock.** The rough plan strikes more coin than the metal made at home keeps up
(nearly all of it is a by-product of lead, capped by the galena mined; the dear routes the plan counts on stop in the
first years). The stock shrinks for a century, prices drift down, and late in a long run households end holding more
coin than producers and a slump follows (Update 43 has the trace).

## 6l. Where it stands after Update 45 (read this first)

**Read the stages table before anything else.** `spin-up-trace --civ england_1300 --rules clearing --stages` now
ends with which goods each gap is made of and with the first year, the trough and the last year side by side; with
`--ensemble 8` it prints the medians and each member's price-level movers. It reordered the work once already: the
prices gap was one durable good, not bread and flour.

**Done since 6k.** Durables bought at the pace they wear (this also ended most of the first decade's slump); the
issuer opens with its mint's wages; no workforce trim on the clearing set; workers stay in their areas through the
hidden years (the cause of the late hunger: the spin-up dropped the labour market's request to move people).

**The check.** Unmet need is nothing in every member and every quantity but the price level is inside the
tolerance on the median; a quarter of the members pass outright.

**What is left, in the order the table gives.**
1. The price level. In most members that miss it, one market does it: the gaming table trades slivers at many
   times its opening price after the year no tallow candle was made (traced in Update 46). Do not make the
   memory of a rationed market move faster: both forms were tried and set the whole economy swinging (Update 46).
   What is open: the rough plan prices fat, a scarce by-product, at its cost share, so tallow and candles open far
   too cheap (look at how `opening_runs.unit_costs` values a co-product and at the first years of
   `civ_good_years`-style probes of fat, tallow and the candle); a recipe stops whole for want of a trifling input
   (the tables pay a crew they cannot use: `plan_kernel.plan_rows` anchors on the runs staffed); and the level
   counts the whole opening quantity of a good at the last price a sliver traded at
   (`year_close.remember_basket_price_level`), which is the owner's call, since the settle check reads it.
2. The members that miss by a hair on one or two quantities: look at their by-good tables, not at the medians.
3. Lard opens with no capacity; the merchants' coin runs down; the home metal is under the wear, and in a long run
   the shrinking coin brings a slump about a century in (Update 46): that one needs the households' wealth rule
   (owner questions 8 and 13), not an opening change.
4. Realism of the settled state: firewood and steel a head against the research note, the poppy, then the needs
   data and the ground forest recipes take (owner question 16).
5. The spin-up's own stop rule (the game's spin-up stops its first stage on one quiet year; the replay does not),
   then the Norse lands and Han, then the game's set.

## 6m. Where it stands after Update 49 (history; section 6n replaces its order)

**The near misses of 6l were a drift, not noise, and the long runs slumped for three findable reasons.** Before
trusting a member that "passes", look at the trend columns of the ensemble, at one run's years, and at a long run
(`--years 150 --csv`). Probes that found the causes are scratch scripts of a few lines each: wrap
`goods_clear_one_price.at_one_price` to sum bids against sales by good and to list who offers and sells by kind of
seller; wrap `households_orders_pack.kernel_orders` to read cash, income and planned spending by class; read
`record.labour.people_in_markets` and the year's wages by trade; price each tile's needs at the start of a year
(`households_basket.need_prices`) and print the ones that moved. When a household budget alternates from year to
year, print every good's household budget by year and look for the one that moves the other way. When hours go
unhired while wages rise, look at what the floors cost on each tile.

**Done since 6l.** The price level counts what is still bought; the first stage runs to its bound; the ensemble
names each member's misses (Update 47). Any trade can be learnt while the economy settles; an untraded market with
a seller holding units quotes the ask; the check reads output and stock at the earlier year's prices (Update 48).
A household keeps the durables it uses; what a worker must earn moves by a year's step; coin wears in a hidden year
only as far as the mint struck (Update 49). A 150-year run no longer slumps.

**Tried and reverted, do not repeat as they were.** A faster price memory for rationed markets (two forms, Update
46); households' land and durables counted toward the wealth target (Update 47); opening prices raised to clear
what the opening holds short (Update 48); households planning goods at a multiple learnt from what the markets
delivered (Update 49: measured before the three long-run rules; worth one more ensemble on top of them in a gentler
form).

**The check.** At the usual length three or four members in eight pass; with a first stage of 55 years four pass
and the other four miss on the watched prices alone, by a hair.

**What is left, in order.**
1. The length of the hidden years under `clearing` (with the coin level the rest is reached about year sixty):
   set the first stage's length for the rule set (`sim/markets/spin_up.py`, `spin_up_years`), re-time a fresh
   opening, rerun the ensemble.
2. Steel's price in the members that miss: the budget parked on bronze lands on steel in a year no seller holds a
   unit of bronze. Either a gentler planning rule (Update 49) or a market that does not drop out of sight for one
   year when its last unit sells (`MarketMemory.offered_price`, the quote of a market with bids and no seller).
3. The stone-wall market and the building trades behind it (Update 48, Update 49): floor bids with no price cap in
   a market nothing is made for.
4. The opening: its price table for wood, draught animals and by-products; the purse it gives households with
   plots; the property income it counts.
5. Step 6 of round five (a maker plans from the runs it made; lard opens with no capacity) and the realism table.
6. The Norse lands and Han on `clearing`, then the game's set.

## 6n. Where it stands after Update 51 (history; section 6o replaces its order)

**Read the ensemble by its medians.** The watched prices' median gap sits at the tolerance, so the count of members
passing moves between two and five on changes that alter nothing. `probes/ensemble_medians.py <saved ensemble
outputs>` prints each quantity's median and worst gap and the mean of the members' worst gaps: judge a rule on
those and on its worst member, with more members than eight where the difference is small.

**One good decides the check, and one agent paces it.** Steel is close to half of the watched spending, and the one
merchant's buying comes and goes from year to year. When a member misses on the watched prices, print a good's bids
and offers by kind of agent (`probes/good_orders_by_kind.py`) before anything else: a buyer that is there one year
and gone the next is the pacemaker, and the households' budgets only echo it. For the merchant,
`probes/merchant_years_probe.py` (coin, cargo, bids and offers by year), `probes/merchant_limits_probe.py` (coin
against room in the sizing), `probes/merchant_stuck_probe.py` (cargo sized against bids written, stock offered where
it stands, the share crewed) and `probes/merchant_crew_keys_probe.py` (the crew hours hired, free and wanted by crew
key) show which link fails. A rule that makes the merchant trade more makes some members much worse while its cargo
can still outrun its carriers.

**Done since 6m.** The first stage runs long enough to reach the rest (`spin_up_stop.long_enough_to_rest`). The
share of a stock a merchant's crew can carry is reckoned in hours against the stocks it holds
(`merchant_stuck_stock.by_the_hours_the_stocks_need`); the check does not tell it from the rule it replaced.

**Tried and reverted, do not repeat as they were** (patches in `tried/`, reasons in Updates 50 and 51). Households
planning goods at a multiple, the gentler form (shelved for good: a slump in the middle of the hidden years). The
mix within a need chosen on the usual price. The merchant's room without this year's cargo, and a year's cargo held
to half its share. New cargo within the merchant's capital over the two years a turn takes. The merchant bidding
only for what its hired crew can carry. The merchant's expectations at the producers' speed. A flatter supply
curve. An upper level on the implements need from iron a head (the economy collapses: Update 51).

**The check.** About half of eight members pass; the misses are within a point of the tolerance, mostly on the
watched prices.

**What is left, in order.**
1. The merchant's choice of routes. It lays all its coin on the routes that rank best at the prices it expects, so
   its buying jumps between source tiles each year, its carriers (hired before the goods markets, on last year's
   routes) stand on the wrong tiles, and the cargo they cannot move is sold back where it was bought. Each patch of
   `tried/` mends one link and none is enough alone; the three that hold the merchant back (cargo within the crew,
   slower expectations, the usual-price mix for the households' echo) each lowered the watched prices' median a
   little. Either spread the coin over the routes that pay, by what each pays, so that a small change in prices
   moves a small part of the cargo, or try those patches together; judge on the medians.
2. Steel a head (of the order of a hundred kilograms a year against a few of iron in any sourced year) and where
   the surplus goes. A ceiling on the implements need alone collapses the economy (Update 51). Find from sources
   someone opens what the surplus of such an economy was spent on and what a kilogram of iron cost in days of work,
   then change needs and recipes together. Start from `Complaints/reports/research-fuel-and-iron-per-head.md`.
3. The stone-wall market and the building trades behind it (Update 48, Update 49).
4. The opening: its price table for wood, draught animals and by-products; the purse it gives households with
   plots; the property income it counts; a land clearer's stock that rises for years and leaves in one.
5. Step 6 of round five (a maker plans from the runs it made; lard opens with no capacity) and the rest of the
   realism table.
6. The Norse lands and Han on `clearing`, then the game's set.

## 6o. Where it stands after Update 52 (history; section 6p replaces its order)

**What round seven did.** It stopped judging one rule at a time on a count of passing runs. It built a table that
says whether each yearly series still shrinks, changed eight rules as a set, hunted knife-edges with two replays a
rounding error apart, and traced one slump to its first cause. Update 52 has the findings; this section says how to
go on.

**The instruments, in the order they pay.**
- `python3 sim/simulator.py spin-up-trace --civ england_1300 --rules clearing --convergence [--stretch N] [--twin]`:
  the settle quantities' largest yearly change by stretch, the series still moving ranked by what is left, and two
  twins. One run with twins takes a few times a plain replay. A long run: `ROME_SPIN_UP_YEARS=<first>,<trimmed>`.
- `--stages --ensemble 8 --jobs 3`, then `probes/ensemble_medians.py <outputs>`: medians, worst member, the mean of
  the members' worst gaps, and each member's misses with the good behind each. Read the medians and look for a
  member whose hired hours trend down (the "trend" columns): that is a slump, and a count of passes hides it.
- `probes/twin_probe_rules.py <civ> <difference> <out.jsonl> [first years] [trimmed years]` (run with the tree on
  `PYTHONPATH`; `TWIN_RULES=clearing`, `TWIN_DETAIL_YEARS`): two economies stepped side by side,
  every leaf of the exported record compared each year, the leaves that differ written to a detail file per year.
  The first year whose largest difference leaves rounding names a rule that takes two sides; read that year's
  detail file and the one before it. `probes/civ_market_bids.py` (every bid and offer of one good in one year) and
  `probes/civ_market_fills.py` (its markets year by year; `MEMBER=1000` is the rounding twin) then show the bids.
- `probes/saved_rows_replay.py <tree> <civ> <rule set> <cash factor> <out>` keeps every year's row with its flows
  in a pickle, which answers most questions about a slump or a cycle without another run:
  output and stock by good (at opening prices, so they are quantities), every price, goods bought and sold by kind
  of agent, hours by trade, runs and capacity by recipe, what the price level was made of.

**What is settled and should not be redone.**
- The eight rules of the set are in the clearing entry, each behind its own field; a single one taken out alone
  has not been measured (the plan's last step for the set), and the three that round six reverted alone belong to
  it.
- A stock curve with no floor and runs held to expected sales do not end the cloth chain's cycle.
- Holding an untraded market's quote to a year's move brings slumps: the quote is what calls sellers back.
- A ceiling on implements alone collapses the economy (Update 51).

**The order from here.**
0. England's grain, before anything else in the data. England lives on Han millet (Update 52: the entry has no
   required node and outyields wheat several times an hour); with millet gated on the seed drill no grain is grown
   at all and a third of the food need goes unmet from the first year. Find why the wheat entries are not taken up
   in England: it holds both (`port_setup.allowed_entries`; it is granted `cap_power_muscle`) and their capacity
   stays at nothing with millet and without. What the trial's first year shows (the saved-rows replay, food goods
   made and bought): without millet the opening builds no wheat, flour, bread or cooked meals at all and feeds
   England on vegetables and fish, because a kilogram of vegetables at a tenth of wheat's food value is priced at
   under a tenth of wheat's price, so it is the cheapest food a unit, and the crop that pays best on a tile takes
   the tile (`port_crop_choice.py`: "the tile's crop is the one that pays best there"). Wheat itself comes out at
   two to three hours of the unskilled wage a kilogram, which is near what the sources' budgets imply, so the
   grain is not what is wrong: check the vegetable entry's yield and hours against a source, and make the opening
   share a tile's land between the crops that pay, as the merchant's routes now are, in place of one winner. The
   wheat entries have no climate envelope and count as suited everywhere. Then give England a
   grain it grew with sourced yields and hours (the wheat entry's basis is Columella's Italy; barley, oats and rye
   are not in the data), and only then set millet's `requires_node` (the Mexica and Norse baskets buy millet too:
   `simulator.py validate` lists them). Expect the whole economy to change: food becomes most of what a household
   works for, which is what the sources say.
1. Labour a unit, then the demand. Three data trials (Update 52) show that with implements and fuel at sourced
   levels every want fills and the economy has more hours than wants: it winds down, coin idle with households.
   Food is a small part of what households buy and iron costs a few hours a kilogram, where the sources have food
   at three quarters of a budget and iron at most of a day. So first audit what goods cost in hours against sourced
   prices in days of work (grain, cloth, iron, fuel: `research-fuel-and-iron-per-head.md` section 6 has one price,
   `research-household-spending-above-subsistence.md` the budget shares; Allen's baskets with a labourer's wage give
   more), and correct the recipes' hours with sources. Then set the needs: implements and warmth with upper levels
   (the tried patch and the five-thirds multiple), the freed spending to what the sources name. Two things the data
   cannot say yet and need a rule each: paying more for food without eating more (the food need tops out in
   wheat-equivalent kilograms), and offering fewer hours when every want is full (households offer every hour;
   Allen and Weisdorf's paper is about exactly that choice). Do the demand with the opening: the opening's own
   demand has to give the first year's spending. Check with `--convergence`, the ensemble's medians and trends, and
   households' buying by need from the saved-rows replay.
2. Inputs that run out. A recipe names one good for an input (a gaming hall its tallow candle), and when that good
   stops the recipe stops whole. Where a household has a need met by any of several goods, a maker has none. An
   input named by need, met by whichever good is cheapest for the service, is the general form; it is new data and
   a new path in the plan, to be designed before it is built.
3. Supply that answers late. With the demand mended, read the cloth chain and charcoal again with the saved-rows
   replay: which of capacity, trained hands, the joint flock and the price a maker expects carries the delay. The
   rule that goes with the contraction principle is that a maker plans its runs at the price its own curve would put
   on the stock they add to, in place of the expected price less a share of the surplus. It is not built, and
   holding runs to expected sales (the nearest rule that exists) did not change the cycle.
4. The knife-edges left: the next ones the twin probe shows are of rounding size in near-free goods' markets (a
   remembered price moved by a trade of half a kilogram) and loan requests that exist or not.
5. Then section 6n's remaining items: the stone-wall market, the opening's price table and purse, the Norse lands
   and Han on `clearing`, and making `clearing` the game's set.

## 6p. Where it stands after Update 53 (history; section 6q replaces its order)

**The work is the trial.** England with millet confined to the seed drill has to open, feed itself and run. The gate
is one line and is not committed: in `data/production/95_staple_grains.json` the `millet_kg` entry's own
`"requires_node": null` becomes `"fud_seed_drill"` (a key added higher in the entry is overridden by that one). Do it
in a pinned checkout, with a fresh `ROME_CACHE_DIR` whenever data change (a stale cached opening once hid a trial), and
read each trial with:
- `probes/opening_grain_probe.py <tree> <civ> <rule set>`: final demand for food, the ranking and runs of the grain
  chain, capacity by recipe after placement, after the fit to supply and after the fit to land, land asked and granted,
  what the first year's plots grew;
- `probes/household_year_probe.py <tree> <civ> <rule set> [years]`: by income class the plot land, plot hours, hours
  sold, food eaten against need, bought and grown;
- `probes/saved_rows_replay.py` then `probes/read_saved_rows.py <pickle> <repo> [step]`: the years, households' buying
  by need, steel and fuel a head, hours of the wage a unit; and a few lines of Python on the pickle for any one good
  (runs and capacity by recipe, prices, who bought it).

**Mended and committed** (Update 53): a good shared between its recipes by cost at the opening
(`recipe_shares_of_a_good`); a plot keeps its plough team (`plot_keeps_its_plant`).

**The three faults to look for in every link**: one option takes everything; an input stops a recipe whole; a price
of nothing or a bid with no ceiling. The next links, in order:
1. What a plot pays for its tools and plant (`tool_wear.tool_bids`): a floor quantity at last year's price and a
   margin, funded before food. Give the bid a top: what the means save, the hours by hand less the hours with them
   (`plot_means.hours_for_runs` with and without) at the wage, over the years they last. Past it the household works
   by hand, which `plot_means` already allows.
2. Herds' fodder. Straw and bran are inputs that stop a herd (`data/production/95_herds.json`, rations from
   `data/world/living_stock.json`, held equal by `sim/tests/test_byproduct_loops.py`; the bran rations have no
   source). Only farms sell straw, and a plot's own straw is not counted. Either the fodder a household grows feeds
   the animals it keeps, or a ration that is short costs yield and does not stop the herd; the second needs an input
   a run can go without, which the recipes do not have yet (tool wear is the only one: `Recipe.hard_inputs`).
3. The opening's price of a by-product whose supply binds its users (bran opens at nothing while the herds are sized
   on it): its price there is what makes its makers indifferent between the recipe that yields it and the one that
   does not. This is part of the opening's price table, the old pending item.
4. In the yearly rules the cheaper maker of a good drives out the dearer one that also makes a by-product others need.
   The opening now shares; the years do not. Read entry and exit (`entry.py`, `entry_margin.py`, the capacity rule)
   for the same fault.
5. Then: the trial for seventy years; Rome, the Norse lands, the Mexica and Han opened and fed; millet's gate
   committed with the `unsupplied_basket_goods` entries `simulator.py validate` asks for; the millet entry's own
   yield and hours for Han (the research note); and only then the needs (section 6o's item 1) and the rest of 6o.

## 6q. Where it stands after Update 54 (history; section 6r replaces its order)

**The trial tree.** Millet is still open in the committed data. To run England on wheat, pin a checkout and change
the `millet_kg` entry's own `"requires_node": null` to `"fud_seed_drill"` in `data/production/95_staple_grains.json`
(the key at the end of the entry; one added higher is overridden), with a fresh `ROME_CACHE_DIR`. A game holds
several gigabytes: run no more than three at once (`free -m`), or the kernel kills one and its log is simply empty.

**Noric steel** is now a drawn bar (Update 54): on the trial it reads a little better over eight runs, on the
committed data worse (more charcoal a tonne, where charcoal was already short).

**What holds now** (after the last commit of Update 54). On the trial tree England opens fed and is nearly fed for
seventy years; over eight runs two members pass the settle check and three more miss on prices by a hair, the median
member ending well under a hundredth short of its food. On the committed data five of eight pass and the medians are
the smallest so far. Update 54 lists the rules and the two data figures behind this, each with its field.

**What a result has to be read against.** A single replay is one draw: twins a rounding error apart still part within
a decade. One trial with a wider price step had the poor tiles a quarter short of food late on, another with the
narrow step had nobody short. Read a rule over eight runs (`--stages --ensemble 8`, `probes/ensemble_medians.py`),
on the trial tree for anything about food.

**Order of work.**
1. The trial over eight runs is read (Update 54): one member passes, the median member ends well under a hundredth
   short of its food and the worst about two hundredths, and most misses are prices moved by Noric steel. So the next
   gain on the trial is the steel chain of section 6o, as on millet. The food floor placed on lard
   (`probes/cohort_orders_probe.py`, `good_markets_probe.py lard_kg`) is known and small in that reading; the rule
   that would move it (`tried/households_plan_at_a_scarcity_multiple.patch`; re-applied on commit 05cb1de4 as
   `tried/households_plan_at_a_scarcity_multiple.reapplied_at_update_54.patch`) was read on the trial over eight runs
   and is far worse: do not apply it.
2. The Norse lands before millet can be gated: on wheat they are three quarters short from the first year
   (`probes/civ_first_years.py`), and by tile (`probes/tile_food_probe.py <trial tree> norse_900ad clearing 0`) most
   tiles have next to no fertility for a crop and the people of the one fertile tile work no plot. They need food
   from fish and herds sized by the opening (and a plot option that is not a crop), perhaps a hardy grain as well;
   Broadberry's Table 2 (opened; `research-grain-millet-and-gardens.md`) has English rye, barley and oats net of
   seed, and no source was found for Scandinavian yields or for hours.
3. Han on the clearing set: it opens (slowly) and stays about a tenth short of food through a dozen years while its
   unskilled wage falls by two thirds; not traced. Rome on the trial tree is short of nearly half its food from the
   first year (on the committed data its plots grow millet and it is a few hundredths short): not traced; an opening
   of Rome takes over twenty minutes, so trace on the Norse lands or England where the same question can be asked.
4. The plough-team swing on the trial tree, half mended. Its first cause is found and fixed (Update 54, "hired
   hands with nothing to work on": `room_for_hours`); herds now work in year one and the swing is about half as high.
   What is left (`probes/team_balance_probe.py`, `goods_by_year.py`): the plots want somewhat more team held than the
   opening seeds, the price still climbs for a dozen years and then falls under its opening level as herds over-build.
   Look next at how fast herds may grow against how long the price signal lasts, and at the mills (years of flour in
   store at the opening, running at a third).
5. Millet's gate itself: `validate` asks England, the Norse lands and the Mexica for `millet_kg` in
   `unsupplied_basket_goods`; the flour recipes on millet want the same gate. It cannot be committed while the game
   runs `search`, which has none of the opening rules that let England on wheat open (Update 53), so it goes in with
   `clearing` as the game's set (slow suite, openings rebuilt) or after those rules are given to both sets.
6. Then section 6o's list (the steel recipe and fuel against sources, the needs, an input named by need, late supply,
   the remaining knife-edges, the shrinking as a test).

**Read on the trial over eight runs and left shelved** (Update 54): the scarcity multiple (far worse), the upper
level on implements (no wind-down on wheat, but worse on every median), remembering the traded price whole (runaway).

**Known and left.** A dead labour market's remembered wage follows its floor without bound. The classical wage floor
still stands for a household with no plot. The work households do for themselves (hand grinding among it) takes nearly as many
hours as all hired work; how much is grinding was not measured. A market's remembered price weighs a trade against what buyers wanted, so a lasting shortage does not
price itself out (taking the weighing away is in `tried/`, and why it failed in Update 54).

## 6r. Where it stands after Update 55 (read this first)

**The twin test is the instrument now.** `spin-up-trace --civ england_1300 --rules clearing --convergence --twin`
shows twins a rounding error apart parting within a decade on both trees. To find the rule that does it:
```
TWIN_RULES=clearing TWIN_DETAIL_YEARS=24 PYTHONPATH=<pinned tree> python3 probes/twin_probe_rules.py england_1300 1e-9 <out.jsonl> 10 10
python3 probes/show_twin.py <out.jsonl> 6 10        # per year: how many leaves differ and by how much
```
then read `<out.jsonl>.detail<year>.json` for the first year whose largest difference leaves rounding size, and the
year before it. Filter out `credit/loan_requests` and `goods/curves` (lists compared by position: one rounding-size
entry shifts every later row). Two economies in one process hold as much as two games, so run it beside one other
game at most. The probes that then print one rule's inputs in both twins are named in Update 55.

**What every case had in common.** A tie the rules make themselves (two figures worked out alike, or an agent at the
margin priced at its own cost) read by a comparison that needs a winner. Look for: a group formed by exact equality
(`==` on a price, a cap, an ask), `if x > y` where x and y are equal by construction at the margin, and an early
return that skips a yearly step when a list is empty. Five are mended behind `RuleSet` fields (Update 55 lists them
with their tests); a sixth, the owners' stake, failed with its test dropped (the interest rate doubled in a year)
and works as a share. The share of a producer's workplaces that pay (`share_working`) is the device to reach for
wherever a rule asks "does this run pay": it is about half at the margin and has no jump.

**Order of work.**
1. The flips that keep arriving. The ties found are mended (the owners' stake as a share was the largest gain:
   Update 55 has the readings). Twins forked late (`probes/late_twin_probe.py england_1300 1e-9 <out.jsonl> 10 50 14`)
   now stay close for two years and then part by about half again a year, up to the size of the yearly wobble.
   Slowing the wage or moving prices half-way does not change that (Update 55), so it is not one slow rule: every
   year some small producer or tile market starts, stops or trades in one fork only. Look at entry and a newcomer's
   size, the loss-year count that idles a producer, the closing of a sliver of capacity, and the working-capital
   request; give each a size that grows from nothing with the margin (`share_working`). Read each on a late fork:
   the log's `largest` in the two years after the fork, then the growth of `outcome median`. The expansion request's
   share form (`K_EXPAND_BY_SHARE`) was read that way and made a jump of its own: left off, untraced.
   Twins forked late in the trimmed stage part too (`probes/late_twin_probe.py england_1300 1e-9 <out.jsonl> 10 50 14`,
   Update 55): the settled economy makes ties of its own. The first one after the fork is the expansion request
   (`close_kernel.py`, `REQUEST_EXPAND`): three coal producers at the margin build a plant's worth of runs in one fork
   and none in the other. Give it the share form the owners' stake has (`entry.full_cost_at_the_rate` with
   `share_working`, about half at the margin), then run the late probe again and read its first two detail files.
   Tracing from a late fork is quicker than from the opening, since nothing else is moving.
2. The opening's sales (Update 55, "what the purse had hidden"). Start from
   `probes/year0_earnings_probe.py <tree> england_1300 clearing 0`: it lists by recipe what the opening planned to
   sell against what year one sold. In the order of what is lost: mills that open holding flour (so wheat is not
   bought), the joint products of herds priced at a share of the herd's cost that nobody pays, plant and plot means
   (oxen, mules, carts, stone, brick) that have no buyer in the year the stock is seeded. The opening's property
   income is the margin of that plan, so household demand is sized on income that does not arrive. Mend the sizes
   first, then give producers the coin their close rests at (`producer_close_probe.py`).
3. Noric steel: every miss on both trees is now its price (over a third of the watched spending). Its spikes in
   household buying are still untraced (Update 54's last section). The failing `opening_wage_anchor` check belongs here.
   The interest rate no longer moves late in a run (Update 55, `rate_step.by_the_share_struck_anew`); what should move
   it when little is lent is the owners' own required return, which nothing feeds into the remembered rate yet.
4. Section 6q's list from its item 3 on (Rome, Han, the Norse lands, the plough-team swing, millet's gate, the switch).

**Left as found.** The opening still solves its orders with the larger purse (only the coin struck changed). A
household whose plot frees more than the drawdown limit of its income spends less than its income at the opening
(`OwnPlots.in_kind`) and its whole income in the year. Lenders' asks are set on a grid a hair wide; borrowers' ceilings
are not, since none was seen tied.

## 7. What to do first

After Update 51: the list in 6n above replaces the ones below, which are kept for the record.

After Update 43:

1. The money stock. Three places to look, in this order: the first year's price of the coin metal (the mint bids only
   for coin already worn, and the metal's opening price is under the mint price: `port_coin.priced_at_the_margin`,
   `api.backing_marginal_cost`, `mint.mint_orders`); whether the dear routes of the metal can run in the years (their
   ores, their capacity after the first years: probe the makers of the backing good by year); and the stock the rough
   plan strikes against the stock that output keeps up (`opening._strike_opening_cash`). Judge by coin struck against
   coin worn in the trace's columns and by the long run having no late slump.
2. Goods that cannot be kept: done (Update 44; makers plan to expected sales that follow their takings). What moves
   bread now is flour, and what moves flour is the rough plan's first year: about a quarter of the hours on offer
   have no taker at its wage (nearly all in the trade farms hire from), the wage halves in the first decade to clear
   them, households turn to grinding at home, the mills lose their capacity, and the next decades are the way back.
   So the next correction to the rough plan is its first-year wage and hours: the people it parks in the plot trade
   offer hours no farm wants. Look at `opening.py` where the workforce is placed (`_open`, the plot trade,
   `labour_state.plot_trade`) and at what those people's plots take against the hours they offer; judge by the first
   row of the stages table (hours hired over hours offered in the first year) and by the wage's fall in the first
   decade. A fixture with one unkept good is still owed to Update 44's rule.
3. The merchant's size (one for England, `opening._open_merchants`) once the two above are in.
4. The spin-up's length and stop rule for the clearing set (the plan's step 4): measured again after Update 44, a
   first stage more than twice as long does not pass the check either (Update 44's last paragraph), so do this only
   after items 1 and 2 have steadied the relative prices. Then the realism check, the Norse lands and Han, and the
   game's set.

After Update 42 (kept for the record; its items 2 and 3 are answered in 6k):

1. The length of the spin-up: England grows for decades from the rough plan. Try first-stage lengths with
   `ROME_SPIN_UP_YEARS=<first>,<trimmed>` on the ensemble command above; if a longer stage passes, raise
   `SPIN_UP_MAXIMUM_YEARS` (`sim/markets/spin_up.py`; the stage stops early on one quiet year, which may need to
   become a few) and re-time a fresh opening.
2. The merchant: its coin is gone in a few years and its stock is never offered (`merchants_plan.orders` skips stock on
   a tile one of its routes starts from; `opening._open_merchants` makes one merchant for England). Imports stop with
   it, and goods that need an input from abroad climb in price for decades.
3. Household work: why the hours done at home fall by more than half and then climb back over a century
   (`household_work_year.cohort_plan`, `household_grinding`, `household_servants`), and whether it has a rest state.
4. What the rough plan over-sizes (a first year's output many times what later years sell): list them from the
   stages rows, find the opening rule that sizes each.
5. The realism check, then the Norse lands and Han, then the game's set, as listed under Update 41 below (its items 4
   and 5).

After Update 41 (kept for the record; its items 1 and 3 are answered in 6j, its item 2 was tried another way and dropped):

1. Read whether England rests when simply given the years
   (`spin-up-trace --civ england_1300 --rules clearing --years 150 --csv out.csv`, then the last years' moves). If
   it does, the first stage's maximum years (`sim/markets/spin_up.py`; the stage stops early once settled) is the
   cheapest correction, and the items below shorten it.
2. The opening hires the hours on offer: beside `opening_income.settled_income_per_head` (the largest income at which
   households save nothing) a closure on hours, the income at which the hours the sized producers need are the hours
   households offer; `opening._settle_income` calls it; the purse rule gives every household the wealth it wants at
   that income; the hours the ask does not count (the mint's, carriage crews', seeded trades') are carried between the
   opening's passes. Land rent then rises through the existing covering-price passes (`opening_rent.covering_prices`),
   which is what makes food dear against the wage in the opening as the years make it. Judge by the table's first
   rows. The three-tile fixture `stationary_setup` sets its hours from the old closure and must keep working.
3. The merchants (one merchant, its stock never offered), then the thin markets that make the price level jump.
4. The realism check: the wage in grain, the share of spending on food and the money stock in years of income at
   the settled state, each against a source someone opens.
5. The Norse lands and Han on the clearing set; then make it the game's set (`sim/markets/port_setup.py`
   `GAME_RULE_SET`), run the fingerprint on `search` against main, the slow suite, and rebuild the openings.

After Update 40 (kept for the record; its item 1 is decided above and its item 3's faults are fixed):

1. Get the owner's choice among the three above, or go on with 2. For 2, find what sizes the hours on offer at the
   opening (`sim/economy/household_work_year.py` `expected_shares`, `labour_state.producers_hours_needed`,
   `households_work.expected_sold_share`) and why a fifth of them have no taker at the opening wage.
2. Read Update 40's two longer readings before anything else: England on the clearing set rests in its price level
   only after about a century, as the money stock wears down to what the mint will keep up, and with the money stock
   cut at the start the wage still slips for decades near full hiring. Trace the second: who spends rent and profit,
   and which producers cannot add capacity when their margin is wide.
3. The faults listed in 6h, merchants first, each reproduced on the smallest economy that shows it.
4. The Norse lands and Han on the clearing set (not measured).
5. Then make it the game's set (`sim/markets/port_setup.py` `GAME_RULE_SET`), run the fingerprint on `search`
   against main, the slow suite, and rebuild the openings.

After Update 39 (kept for the record; items 2 and 3 are done, 1 is what Update 40 did on England itself):

1. Build the smallest economy that slumps on the clearing set as England does (a recipe with plant, a chain of
   inputs, a floor wage that binds, hours idle) and make it rest. First suspect: production with no hold where
   labour does not bind.
2. Bankruptcy by share: a producer stands for many workplaces, so a share of them fails.
3. A capacity rule with one rest point, after the coin a producer keeps follows its working scale.
4. Kernels for the clearing set's object-level parts.
5. England on the clearing set again; then make it the game's set (`sim/markets/port_setup.py` `GAME_RULE_SET`),
   run the fingerprint on `search` against main, the slow suite, and rebuild the openings.

Before Update 39:

1. Reproduce the England baseline yourself: `PYTHONPATH=<checkout> python3 Complaints/reports/473-handoff/probes/ensemble_years.py england_1300 8 out.jsonl`,
   then `ensemble_moves.py base=out.jsonl` and `member_gaps.py out.jsonl`. Five of eight should pass.
2. **The opening as the years' resting state, England first** (the owner, 2026-11-18). Not designed yet. Work out
   which of the opening's figures the years move away from and where they rest (`series_means.py` over a long run;
   `price_cost_probe.py`, `stock_probe.py`, `opening_income_probe.py`), then whether the opening can take them from
   a late year of its own spin-up instead of solving them from guesses. Check first what `openings/` stores and how
   `sim/engine/opening_checks.py` reads it, so the change fits the shipped-opening machinery.
3. Han's slide: test the reading above. `first_year_limits_probe.py`, `first_year_takers_probe.py` and
   `hours_fall_probe.py` show which makers are short of what; `labour_totals_probe.py` and
   `household_accounts_probe.py` show the hours and the coin.
4. Only after the owner answers the decision above: prices that clear, starting from the table's patches, each
   measured cleanly on top of `prices_clear_upward.patch`.
5. Trade between food areas (section 6d, item 0), the workforce trim (section 6d, item 1), owner questions 13 and 16,
   Rome and Mexica (unmeasured on this tree).

Before any PR: `python3 -m sim.tests --slow`, then rebuild openings as the last commit
(`python3 sim/simulator.py openings --prune`) and check `python3 tools/check_openings_current.py` lists none stale.
