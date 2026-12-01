"""Everything one economy carries from year to year, and its round trip to plain JSON for the save.

The book holds money and goods; the agents' records hold what they expect and plan; the memory
holds last year's market outcomes; and eight owned sub-records hold one domain each: credit, capital markets, land, goods,
labour, carriage, tax and unfree labour (`credit_record.py`, `capital_markets_record.py`, `land_record.py`, `goods_record.py`,
`labour_record.py`, `carriage_record.py`, `tax_record.py`, `unfree_record.py`). Nothing else survives a year.

`book` is the shared ledger and has no owner module: any module moves money and goods, but only through `Book`'s own
methods (`transfer`, `transfer_many`, `move_many`, ...), never by writing its tables. `tools/done_check.sh` counts the
calls to them outside the files that define them, and `tools/check_record_owners.py` flags a direct write to `book`.
"""
import dataclasses
from dataclasses import dataclass, field
from typing import Any, ClassVar, Dict, Tuple

from sim.book import Book
from sim.rekey import rekey
from .capital_markets_record import CapitalMarketsRecord
from .carriage_record import CarriageRecord
from .credit_record import CreditRecord
from .goods_record import GoodsRecord
from .labour_record import LabourRecord
from .land_record import LandRecord
from .households_cohort import Cohort
from .market_memory import KEY_SEPARATOR, MarketMemory
from .merchants import Merchant, bind_markets
from .merchants_transit import Shipment
from .cohort_store import CohortStore
from .producer_store import ProducerStore
from .producers import Producer
from .record_parts import OwnedRecord, sorted_store
from .record_plain import plain
from .state_budget import StateBudget
from .tax_record import TaxRecord
from .types import AgentId, CurrencySpec
from .unfree_record import UnfreeRecord


@dataclass
class EconomyRecord(OwnedRecord):
    """The shared ledger (book, memory, currency), the agent tables, and one owned part per domain."""
    book: Book
    memory: MarketMemory
    currency: CurrencySpec
    cohorts: Dict[AgentId, Cohort] = field(default_factory=CohortStore)    # a `CohortStore`: columns, read as a mapping of `Cohort`
    producers: Dict[AgentId, Producer] = field(default_factory=ProducerStore)    # a `ProducerStore`: columns, read as a mapping of `Producer`
    merchants: Dict[AgentId, Merchant] = field(default_factory=dict)
    credit: CreditRecord = field(default_factory=CreditRecord)                      # credit_record.py
    capital_markets: CapitalMarketsRecord = field(default_factory=CapitalMarketsRecord)   # capital_markets_record.py
    land: LandRecord = field(default_factory=LandRecord)                            # land_record.py
    unfree: UnfreeRecord = field(default_factory=UnfreeRecord)                      # unfree_record.py
    taxes: TaxRecord = field(default_factory=TaxRecord)                             # tax_record.py
    carriage: CarriageRecord = field(default_factory=CarriageRecord)                # carriage_record.py
    labour: LabourRecord = field(default_factory=LabourRecord)                      # labour_record.py
    goods: GoodsRecord = field(default_factory=GoodsRecord)                         # goods_record.py
    state_budget: StateBudget = field(default_factory=StateBudget)       # the state's revenue and this year's plan
    rule_set: str = ""                                                   # the rule set the economy opened on (rule_sets.py); empty: the setup's
    settling: bool = False                                               # in the hidden spin-up: households' spending rises as far as their wealth allows
    spin_up_result: Dict[str, Any] = field(default_factory=dict)         # how the hidden first stage ended: settled, years run, last gap (empty: no spin-up ran)

    def __setattr__(self, name: str, value: Any) -> None:
        if name == "cohorts" and not isinstance(value, CohortStore) and all(isinstance(each, Cohort) for each in value.values()):
            value = CohortStore(value)         # a plain mapping of records (a test's, a mod's) becomes the column store
        if name == "producers" and not isinstance(value, ProducerStore) and all(isinstance(each, Producer) for each in value.values()):
            value = ProducerStore(value)       # a plain mapping of records (a test's, a mod's) becomes the column store
        super().__setattr__(name, value)

    def __post_init__(self) -> None:
        for merchant in self.merchants.values():      # the merchants' expectations are columns of the memory's goods-market numbering
            if isinstance(merchant, Merchant):
                bind_markets(merchant, self.memory.tables)
        self.goods.bind_markets(self.memory.tables)

    AGENT_KEYED = ("cohorts", "producers", "merchants")
    SAVED_SORTED = ("cohorts", "producers", "merchants")
    TABLE_OWNERS: ClassVar[Dict[str, Tuple[str, ...]]] = {
        "cohorts": ("households_cohort", "cohort_close_write", "cohort_people"), "producers": ("producer_table", "producer_close_write"), "merchants": ("merchants", "merchants_dispatch")}   # modules that write each agent table
    TRANSIENT = ("settling",)   # true only inside the hidden spin-up, which finishes before any save
    ENCODERS = {
        "memory": MarketMemory.to_plain,
        "cohorts": lambda cohorts: cohorts.to_plain() if isinstance(cohorts, CohortStore) else plain(sorted_store(cohorts)),
        "producers": lambda producers: producers.to_plain() if isinstance(producers, ProducerStore) else plain(sorted_store(producers)),
        "merchants": lambda merchants: {key: _merchant_record(value) for key, value in sorted(merchants.items())},
    }
    DECODERS = {
        "book": Book.from_record,
        "memory": MarketMemory.from_plain,
        "currency": lambda value: CurrencySpec(**value),
        "cohorts": CohortStore.from_plain,
        "producers": ProducerStore.from_plain,
        "merchants": lambda value: {key: _merchant_from(each) for key, each in value.items()},
        "state_budget": lambda value: StateBudget(**value),
    }

    @classmethod
    def owners_by_part(cls) -> Dict[str, Tuple[str, ...]]:
        """{part name: the sim/economy modules allowed to write it}, for every owned part, the memory, the budget and the agent tables
        (tools/check_record_owners.py)."""
        owners = dict(cls.TABLE_OWNERS)
        for each in dataclasses.fields(cls):
            if hasattr(each.type, "OWNERS"):
                owners[each.name] = each.type.OWNERS
        return owners

    @classmethod
    def part_class_names(cls) -> Dict[str, str]:
        """{class name: part name} for the classes whose instances are a whole part or a row of an agent table."""
        names = {}
        for each in dataclasses.fields(cls):
            if hasattr(each.type, "OWNERS"):
                names[each.type.__name__] = each.name
            elif each.name in cls.TABLE_OWNERS:
                names[each.type.__args__[1].__name__] = each.name
        return names

    def rename_agent(self, old: AgentId, new: AgentId) -> None:
        """`old` becomes `new` in the book and in every store of the record and its parts keyed by an agent id; what each
        holds or owes is added to what `new` already has."""
        self.book.rename_agent(old, new)
        self.producers = ProducerStore(rekey(dict(self.producers), old, new))
        self.cohorts = CohortStore(rekey(dict(self.cohorts), old, new))
        super().rename_agent(old, new)

    def to_record(self, skip_currencies=()) -> Dict[str, Any]:
        """The record as plain data; money in `skip_currencies` (another owner's currency in the shared book) is left out."""
        return self.saved_fields({"book": lambda book: book.to_record(skip=skip_currencies)})

    @classmethod
    def from_record(cls, record: Dict[str, Any]) -> "EconomyRecord":
        return cls.from_saved_fields(record)


def _pair_keys(mapping: Dict[Tuple[str, str], Any]) -> Dict[str, Any]:
    return {first + KEY_SEPARATOR + second: value for (first, second), value in sorted(mapping.items())}


def _split_keys(mapping: Dict[str, Any]) -> Dict[Tuple[str, str], Any]:
    splitter = str.split
    return {tuple(splitter(key, KEY_SEPARATOR, 1)): value for key, value in mapping.items()}


def _merchant_record(merchant: Merchant) -> Dict[str, Any]:
    return {"agent_id": merchant.agent_id, "home_tile": merchant.home_tile, "owner": merchant.owner,
            "capital_base": merchant.capital_base,
            "expected_prices": merchant.expected_prices.sorted_named(),
            "expected_volumes": merchant.expected_volumes.sorted_named(),
            "routes": {key: [list(leg) for leg in legs] for key, legs in _pair_keys(merchant.routes).items()},
            "carriage_hours_wanted": merchant.carriage_hours_wanted,
            "carriage_money_wanted": merchant.carriage_money_wanted,
            "crew_hours_unbid": merchant.crew_hours_unbid,
            "crew_money_unbid": merchant.crew_money_unbid,
            "carrier_wear": merchant.carrier_wear,
            "carrier_fleet_wanted": merchant.carrier_fleet_wanted,
            "in_transit": [plain(each) for each in merchant.in_transit],
            "price_history": _pair_keys(merchant.price_history),
            "traded_tiles": merchant.traded_tiles}


def _merchant_from(record: Dict[str, Any]) -> Merchant:
    merchant = _merchant_without_figures(record)
    for name in ("expected_prices", "expected_volumes"):
        getattr(merchant, name).hold_named(list(record[name]), list(record[name].values()))
    return merchant


def _merchant_without_figures(record: Dict[str, Any]) -> Merchant:
    return Merchant(agent_id=record["agent_id"], home_tile=record["home_tile"], owner=record["owner"],
                    capital_base=record["capital_base"],
                    routes={key: tuple(tuple(leg) for leg in legs) for key, legs in _split_keys(record["routes"]).items()},
                    carriage_hours_wanted=record["carriage_hours_wanted"],
                    carriage_money_wanted=record["carriage_money_wanted"],
                    crew_hours_unbid=record["crew_hours_unbid"],
                    crew_money_unbid=record["crew_money_unbid"],
                    carrier_wear=record["carrier_wear"],
                    carrier_fleet_wanted=record["carrier_fleet_wanted"],
                    in_transit=[Shipment(**each) for each in record["in_transit"]],
                    price_history=_split_keys(record["price_history"]),
                    traded_tiles=record["traded_tiles"])
