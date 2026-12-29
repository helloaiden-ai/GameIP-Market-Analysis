"""Rebuild all public outputs with python -m analysis.build."""
from argparse import ArgumentParser
import csv
import json
from pathlib import Path

from . import figures, interest, market
from .settings import ROOT


def compute():
    return dict(interest=interest.analyze(*interest.load()),
                supply=market.supply(), pilot=market.scenarios())


def write_csv(path, rows):
    iterator = iter(rows)
    first = next(iterator)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(first), lineterminator="\n")
        writer.writeheader()
        writer.writerow(first)
        writer.writerows(iterator)


def build(out=ROOT):
    data = compute()
    search = data["interest"]
    for name in ("results", "images", "docs"):
        (out / name).mkdir(exist_ok=True, parents=True)
    write_csv(out / "results/interest.csv",
              (dict(period=p, weeks=w, start=run["start"], last_week_start=run["last"], **r)
               for p, runs in search["windows"].items() for w, run in runs.items() for r in run["rows"]))
    write_csv(out / "results/replay.csv", search["trials"])
    write_csv(out / "results/pricing.csv", data["pilot"]["prices"])
    diag = search["diagnostic"]
    write_csv(out / "results/svd.csv",
              (dict(character=name, observed=diag["raw"][i], standardised_score=round(diag["score"][i], 6),
                    reconstructed_index=round(diag["inverse"][i], 6))
               for i, name in enumerate(search["names"])))
    for name in ["decision", "validation"]:
        graphic = getattr(figures, name)(data)
        (out / f"images/{name}.svg").write_text(graphic, encoding="utf-8", newline="\n")

    # Only aggregate results go into the offline report.
    del search["trials"]
    del search["diagnostic"]
    panel = ROOT / "templates"
    html = (panel / "report.html").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=True, allow_nan=False, separators=(",", ":"))
    for label, code in [("STYLE", "styles.css"), ("SCRIPT", "app.js")]:
        html = html.replace("{{" + label + "}}", (panel / code).read_text(encoding="utf-8"))
    html = html.replace("{{DATA}}", payload.replace("<", "\\u003c"))
    (out / "docs/index.html").write_text(html, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=ROOT)
    build(cli.parse_args().out)
