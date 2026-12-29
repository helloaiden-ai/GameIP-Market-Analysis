"""Evaluate two completed, fixed-horizon preorder arms using aggregate inputs only."""
import csv
from argparse import ArgumentParser
from math import sqrt
from pathlib import Path
from statistics import NormalDist

from .market import economics


def wilson(orders, visitors):
    """Approximate two-sided 95% Wilson bounds for a visitor-level order probability."""
    z = NormalDist().inv_cdf(0.975)
    p = orders / visitors
    center = p + z*z / (2*visitors)
    distance = z * sqrt((p*(1-p) + z*z/(4*visitors)) / visitors)
    scale = 1 + z*z / visitors
    return max(0, (center-distance)/scale), min(1, (center+distance)/scale)


def arm(retained_orders, **inputs):
    n = inputs["visitors_per_arm"]
    if not isinstance(retained_orders, int) or not 0 <= retained_orders <= n:
        raise ValueError("Expected at most one retained order per assigned visitor")
    result = economics(**inputs)
    if result["gate"] is None:
        raise ValueError("Pause and reprice. Both products require positive contribution.")
    low, high = wilson(retained_orders, n)
    margin = result["contribution"]
    fixed = inputs["fixed_cost_jpy"] / n
    return dict(passes_volume=retained_orders >= result["gate"],
                net_per_visitor=margin*retained_orders/n - fixed,
                lower=margin*low - fixed, upper=margin*high - fixed)


def compare(puzzle, stand):
    """A conservative directional screen conditional on fixed costs and margins."""
    if puzzle["price_jpy"] != stand["price_jpy"]:
        raise ValueError("This protocol requires a common selling price")
    a, b = arm(**puzzle), arm(**stand)
    difference = a["net_per_visitor"] - b["net_per_visitor"]
    lower = a["lower"] - b["upper"]
    if not a["passes_volume"]:
        decision = "Hold. The puzzle misses its order threshold."
    elif lower <= 0:
        decision = "Hold. The evidence for a puzzle advantage is insufficient."
    else:
        decision = "Review a limited batch, subject to costs, permissions and operational checks."
    return dict(puzzle=a, stand=b, difference=difference, lower_bound=lower, decision=decision)


def read_arms(file):
    with file.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 2 or {r["product"] for r in rows} != {"puzzle", "stand"}:
        raise ValueError("Supply exactly two rows named puzzle and stand")
    return {r["product"]: {k: int(v) for k, v in r.items() if k != "product"} for r in rows}


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    result = compare(**read_arms(cli.parse_args().file))
    for label in ("puzzle", "stand"):
        print(f"{label.title()} net per visitor in JPY = {result[label]['net_per_visitor']:.2f}")
    print(f"Puzzle advantage per visitor in JPY = {result['difference']:.2f}")
    print(f"Approximate lower bound in JPY = {result['lower_bound']:.2f}")
    print(result["decision"])
