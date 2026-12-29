"""Reconcile public counts. Model a proposed test separately from observed prices."""
import csv
import json
from decimal import Decimal, ROUND_CEILING
from .settings import ROOT, START, END, REFERENCE


def check_row(r):
    if r["active"] + r["trading"] + r["sold"] != r["total"]:
        raise ValueError("Status counts do not reconcile")
    if not (0 <= r["active_created_in_window"] <= r["created_in_window"] <= r["total"]
            and r["active_created_in_window"] <= r["active"]
            and 0 <= r["sellers"] <= r["active_known_seller"] <= r["active"]
            and 0 <= r["top_ten_listings"] <= r["active_known_seller"]
            and (r["active_single_tag"] is None or 0 <= r["active_single_tag"] <= r["active"])):
        raise ValueError("Inconsistent seller, status or date denominators")
    prices = [r[k] for k in ("p25_jpy", "median_jpy", "p75_jpy")]
    if r["active"]:
        if any(v is None or v <= 0 for v in prices) or prices != sorted(prices):
            raise ValueError("Invalid active asking prices")
    elif any(v is not None for v in prices):
        raise ValueError("An empty category has no observed price")


def supply(directory=ROOT / "data"):
    audit = json.loads((directory / "sample.json").read_text(encoding="utf-8"))
    group, puzzle = audit["merchandise"], audit["puzzles"]
    if audit["creation_window"] != [str(START), str(END)]:
        raise ValueError("The dates in the private extract have changed")
    for sample, key in [(group, "strict"), (puzzle, "tagged")]:
        if (sample["latest_creation"] != str(REFERENCE)
                or not sample["raw"] >= sample["unique"] >= sample[key]["total"]):
            raise ValueError("Check source dates or deduplication")
        check_row(sample[key])
    with (directory / "formats.csv").open("r", encoding="utf-8", newline="") as stream:
        rows = []
        for record in csv.DictReader(stream):
            def convert(key, value):
                if key == "format":
                    return value
                if not value:
                    return None
                return float(value) if key.endswith("_jpy") else int(value)
            row = {k: convert(k, v) for k, v in record.items()}
            check_row(row)
            if row["total"] > group["strict"]["total"]:
                raise ValueError("Format matches exceed the search sample")
            rows.append(row)
    if len({r["format"] for r in rows}) != 6 or len(rows) != 6:
        raise ValueError("Expected the six distinct format rules")
    if sum(r["total"] for r in rows) < group["strict"]["total"] - group["untagged"] + group["multi_tagged"]:
        raise ValueError("Too few matches for the reported overlap")
    audit["formats"] = rows
    return audit


def economics(price_jpy, production_pack_jpy, fulfilment_jpy, variable_fee_pct,
              fixed_cost_jpy, minimum_units, visitors_per_arm):
    """All parameters are assumptions. One retained paid order buys one unit."""
    if (price_jpy <= 0 or visitors_per_arm <= 0 or not 0 <= variable_fee_pct <= 100
            or min(production_pack_jpy, fulfilment_jpy, fixed_cost_jpy, minimum_units) < 0):
        raise ValueError("Invalid pilot inputs")
    net = Decimal(price_jpy) * (100 - Decimal(str(variable_fee_pct))) / 100
    margin = net - production_pack_jpy - fulfilment_jpy
    if margin <= 0:
        return dict(contribution=float(margin), break_even=None, gate=None, rate=None)
    break_even = int((Decimal(fixed_cost_jpy) / margin).to_integral_value(rounding=ROUND_CEILING))
    gate = max(minimum_units, break_even)
    return dict(contribution=float(margin), break_even=break_even, gate=gate, rate=gate/visitors_per_arm)


def scenarios(directory=ROOT / "data"):
    base = json.loads((directory / "pilot.json").read_text(encoding="utf-8"))
    examples = []
    for price in (1650, 1800, 2000, 2200, 2400, 2600):
        params = dict(base, price_jpy=price)
        examples.append({"price_jpy": price, **economics(**params)})
    return {"inputs": base, "base": economics(**base), "prices": examples}
