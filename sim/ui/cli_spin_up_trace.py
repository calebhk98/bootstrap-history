"""`spin-up-trace`: run a civilisation's hidden spin-up for many years and print the price level, the money
stock and the mint's strikes by year (sim/markets/port_trace.py). With `--fixture`, step the hand-built economy
instead (sim/ui/spin_up_fixture_trace.py). With `--stages`, replay the spin-up as the run does, stage by stage, and print
the settle gaps it ends with (sim/markets/spin_up_stages.py)."""
import csv
import random

from sim.markets import api as markets_api
from sim.engine.ui_port import Sim, default_civilisation_id, load, load_civ
from sim.markets.port_trace_holders import HOLDER_COLUMNS
from sim.ui.spin_up_moved import format_moved, moved
from sim.ui.spin_up_stages_report import format_end_gaps, header_line, row_line, write_stage_csv
from sim.ui.spin_up_convergence_report import format_series, format_settle, format_twin
from sim.ui.spin_up_by_good_report import (format_by_good, format_ensemble_by_good, format_level_parts, format_member_level_parts,
                                           format_member_misses, format_mix, format_parts)
from sim.ui.spin_up_ensemble_report import format_ensemble, write_ensemble_csv
from sim.ui.spin_up_ensemble_run import run_ensemble
from sim.ui.spin_up_fixture_trace import columns_of, fixture_trace, format_fixture_trace

PARTS_SHOWN = 12       # goods listed in each table of what a gap is made of
SERIES_SHOWN = 40      # series listed in the convergence table
TWINS = (("coin a rounding error more", 1.0 + 1e-9), ("coin a twentieth more", 1.05))    # the twin replays of --convergence --twin
MIX_ROWS_SHOWN = 24    # trades, goods and goods with several recipes listed in the mix tables
MACRO_COLUMNS = ("year", "price_level", "wage", "unsold_hours_share", "people_unemployment", "real_output",
                 "chained_price_level")


def format_trace(rows):
    """The trace as text: a header, then one line per year."""
    lines = ["%5s %12s %16s %8s %16s %16s %16s %10s %10s %12s %14s %12s %12s" % (
        "year", "price level", "money supply", "rate", "coin worn", "coin struck net", "metal at mint", "wage",
        "hired", "unsold hrs", "people unemp", "real output", "chained level")]
    for row in rows:
        lines.append("%5d %12.4g %16.6g %8.4f %16.6g %16.6g %16.6g %10s %10.3g %12s %14s %12.6g %12.6g" % (
            row["year"], row["price_level"], row["money_supply"], row["rate"], row["wear"], row["struck"],
            row["metal_held"], _short(row["wage"], "%.4f"), row["hired_hours"],
            _short(row["unsold_hours_share"], "%.3f"), _short(row["people_unemployment"], "%.3f"),
            row["real_output"], row["chained_price_level"]))
    return "\n".join(lines)


def _short(value, pattern):
    return "-" if value is None else pattern % value


def write_csv(rows, path, columns=MACRO_COLUMNS + HOLDER_COLUMNS):
    """One row per year of `columns` (by default the macro columns, then the money each kind of holder keeps); empty
    where none."""
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(columns)
        for row in rows:
            writer.writerow(["" if row[name] is None else row[name] for name in columns])


def cmd_spin_up_trace(args):
    if args.fixture:
        rows = fixture_trace(args.fixture, args.years, args.rules or None, args.twin)
        print(format_fixture_trace(rows))
        if args.csv:
            write_csv(rows, args.csv, columns_of(rows))
        return 0
    if args.stages and args.ensemble:
        return _print_ensemble(args)
    _tree, _prices, nodes, _wages, _goods = load()
    game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(args.civ or default_civilisation_id()),
               cfg=markets_api.rule_set_configuration(args.rules))
    if args.convergence:
        return _print_convergence(game, args)
    if args.stages:
        return _print_stages(game, args.csv)
    rows = markets_api.spin_up_trace(game, args.years)
    print(format_trace(rows))
    if args.csv:
        write_csv(rows, args.csv)
    return 0


def _print_ensemble(args):
    """Replay the opening --ensemble times with rounding-level perturbations and print the distribution of the end gaps."""
    civilisation_id = args.civ or default_civilisation_id()
    results = run_ensemble(civilisation_id, args.ensemble, args.jobs, args.rules or None)
    print(format_ensemble(civilisation_id, results))
    print(format_ensemble_by_good(markets_api.spin_up_median_by_good([result["by_good"] for result in results])))
    print(format_member_level_parts(results))
    print(format_member_misses(results))
    if args.csv:
        write_ensemble_csv(results, args.csv)
    return 0


def _print_convergence(game, args):
    """Replay the spin-up's stages keeping each year's flows (--convergence), printing each year as it is stepped, then
    whether the settle quantities' yearly changes shrink stretch over stretch and which series are still moving; with
    --twin, two more replays whose households open with a little more coin, and how far each stands from the first."""
    watched, replayed = markets_api.spin_up_stages(game, with_flows=True)
    print(header_line(watched), flush=True)
    rows = []
    for row in replayed:
        rows.append(row)
        print(row_line(row, watched), flush=True)
    print(format_end_gaps(markets_api.spin_up_end_gaps(rows)))
    convergence = markets_api.spin_up_convergence(rows, args.stretch, SERIES_SHOWN)
    print(format_settle(convergence, args.stretch))
    print(format_series(convergence, args.stretch), flush=True)
    if args.twin:
        for label, factor in TWINS:
            _watched, other = markets_api.spin_up_stages(game, factor)
            print(format_twin(label, markets_api.spin_up_twin(rows, list(other), args.stretch), args.stretch), flush=True)
    if args.csv:
        write_stage_csv(rows, watched, args.csv)
    return 0


def _print_stages(game, csv_path):
    """Replay the spin-up's stages (--stages), printing each year as it is stepped, then the gaps it ends with and what
    the years moved the opening away from."""
    watched, replayed = markets_api.spin_up_stages(game)
    print(header_line(watched), flush=True)
    rows = []
    for row in replayed:
        rows.append(row)
        print(row_line(row, watched), flush=True)
    print(format_end_gaps(markets_api.spin_up_end_gaps(rows)))
    print(format_moved(moved(rows)))
    print(format_by_good(markets_api.spin_up_by_good(rows)))
    print(format_level_parts(markets_api.spin_up_price_level_parts(rows), PARTS_SHOWN))
    print(format_parts("stock by good, change in the pair of measured years where stock moved most, as a share of a year's output:",
                       markets_api.spin_up_mix_parts(rows, "inventory_value", "stock_by_good"), PARTS_SHOWN))
    print(format_parts("output by good, change in the pair of measured years where output moved most, as a share of a year's output:",
                       markets_api.spin_up_mix_parts(rows, "real_output", "output_by_good"), PARTS_SHOWN))
    print(format_mix(*markets_api.spin_up_mix_tables(rows, MIX_ROWS_SHOWN)))
    if csv_path:
        write_stage_csv(rows, watched, csv_path)
    return 0
