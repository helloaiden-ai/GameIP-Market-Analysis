"""Compare interest within one joint search export. Never pool search and sales units."""
import csv
from datetime import date, timedelta
import numpy as np

from .settings import END, NAMES, REFERENCE, ROOT, START, WINDOWS


def load(file=ROOT / "data/google_trends.csv"):
    with file.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        if next(reader) != ["week", *NAMES]:
            raise ValueError("Check date column and character order")
        rows = list(reader)
    days = [date.fromisoformat(r[0]) for r in rows]
    x = np.asarray([r[1:] for r in rows], dtype=float)
    if (x.shape != (len(days), len(NAMES)) or not np.all((0 <= x) & (x <= 100))
            or not np.all(x == np.floor(x))):
        raise ValueError("Expected five complete indices from 0 to 100")
    if days[0].weekday() != 6 or any(b-a != timedelta(days=7) for a, b in zip(days, days[1:])):
        raise ValueError("Rows must be consecutive Sundays")
    return days, x


def diagnostic(x):
    """Replicate the historical two-component score as a diagnostic only."""
    spread = x.std(axis=0)
    if np.any(spread == 0):
        raise ValueError("A constant series cannot be standardised")
    center = x.mean(axis=0)
    z = (x - center) / spread
    u, s, vt = np.linalg.svd(z, full_matrices=False)
    score = (u[-1, :2] * s[:2]) @ vt[:2]
    return {
        "variance": (s**2 / (s**2).sum()).tolist(),
        "score": score.tolist(),
        "inverse": (score * spread + center).tolist(),
        "raw": x[-1].tolist(),
    }


def order(scores):
    """Fixed English name order breaks exact ties only when two slots are required."""
    return sorted(range(len(scores)), key=lambda j: (-scores[j], NAMES[j]))


def summarize(x, weeks):
    if not 1 < weeks <= len(x):
        raise ValueError("Insufficient weekly history")
    a = x[-weeks:]
    totals = a.sum(axis=0)
    without = totals - a
    ranks = 1 + (totals[None, :] > totals[:, None]).sum(axis=1)
    return [dict(name=NAMES[j], rank=int(ranks[j]), mean=float(totals[j] / weeks),
                 median=float(np.median(a[:, j])), zeros=int((a[:, j] == 0).sum()),
                 peak=int(a[:, j].max()),
                 leave_one_out_leads=int((without[:, j] == without.max(axis=1)).sum()))
            for j in order(totals)]


def scores_for_prefix(train):
    """No future rows are available to these rules."""
    return {
        **{f"{n}-week mean": train[-n:].mean(axis=0) for n in WINDOWS},
        "Expanding mean": train.mean(axis=0),
        "Two-component SVD": diagnostic(train)["score"],
    }


def replay(days, x):
    """After one year, test fixed two-character shortlists every four weeks."""
    rows = []
    # The final exported week could be partial. It is never a replay outcome.
    for cut in range(52, len(days) - 4, 4):
        actual = x[cut:cut+4].mean(axis=0)
        leader = order(actual)[0]
        for rule, scores in scores_for_prefix(x[:cut]).items():
            first, second = order(scores)[:2]
            rows.append(dict(rule=rule, train_through=str(days[cut-1]),
                             outcome_start=str(days[cut]), outcome_last_week=str(days[cut+3]),
                             first=NAMES[first], second=NAMES[second], leader=NAMES[leader],
                             hit=int(leader in (first, second))))
    return rows


def analyze(days, x):
    # A Sunday-labelled Google Trends week is considered complete after Saturday.
    cut = sum(day + timedelta(days=6) < REFERENCE for day in days)
    if days[cut-13] != START or days[cut-1] + timedelta(days=6) != END:
        raise ValueError("Check the fixed merchandise comparison window")
    periods = {"Aligned quarter": cut, "With overlap week": cut+1,
               "Later update": len(days), "Update without last week": len(days)-1}
    windows = {}
    for label, stop in periods.items():
        windows[label] = {str(n): dict(start=str(days[stop-n]), last=str(days[stop-1]),
                                       rows=summarize(x[:stop], n)) for n in WINDOWS}
    trials = replay(days, x)
    rates = {}
    for row in trials:
        entry = rates.setdefault(row["rule"], {"hits": 0, "rounds": 0})
        entry["hits"] += row["hit"]
        entry["rounds"] += 1
    return dict(names=list(NAMES), dates=list(map(str, days)), values=x.astype(int).tolist(),
                windows=windows, diagnostic=diagnostic(x), replay=rates, trials=trials)
