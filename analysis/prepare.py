"""Optional private extraction. Write aggregate tables only, never listing-level rows."""
from argparse import ArgumentParser
import csv
import json
from pathlib import Path
import re
import unicodedata

import pandas as pd

from .settings import END, NAMES, REFERENCE, ROOT, START

# Source literals are preserved only where required for matching the private files.
SOURCE_COLUMNS = {
    "ID": "listing", "名称": "title", "卖家ID": "seller",
    "当前状态": "status", "价格": "price", "创建时间戳": "created",
}
QUERIES = ("マヒル", "セイヤ", "レイ", "シン", "ホムラ")
FORMATS = {
    "Can badge": r"缶バッジ|缶バッチ",
    "Plush": r"ぬいぐるみ",
    "Acrylic stand": r"アクリルスタンド|アクスタ",
    "Postcard": r"ポストカード",
    "Art board": r"色紙",
    "Jigsaw puzzle": r"パズル|ジグソー|拼图|拼圖|puzzle|jigsaw",
}
BROAD_GAME = r"恋と深空|恋与深空|戀與深空|loveanddeepspace|lads|恋深|恋空|恋と深|ラブアンドディープスペース"
STATES = {"ITEM_STATUS_ON_SALE": "active", "ITEM_STATUS_SOLD_OUT": "sold",
          "ITEM_STATUS_TRADING": "trading"}


def normalize(text):
    return unicodedata.normalize("NFKC", text).casefold()


def normalize_trends(raw, output):
    """Align the original joint export to English labels without rescaling its data."""
    with raw.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream))
    expected = ["Week"] + [f"恋と深空{query}: (Japan)" for query in QUERIES]
    if rows[2] != expected or any(len(row) != 6 for row in rows[3:]):
        raise ValueError("Check original query order and country")
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["week", *NAMES])
        writer.writerows(rows[3:])


def validate(frame):
    if frame.listing.eq("").any() or frame.title.eq("").any():
        raise ValueError("Missing ID or title")
    unique = frame.drop_duplicates().copy()
    if unique.listing.duplicated().any():
        raise ValueError("Conflicting records under a single listing ID")
    unique.price = pd.to_numeric(unique.price, errors="raise")
    unique.created = pd.to_datetime(unique.created, errors="raise")
    if (not unique.price.gt(0).all() or not unique.status.isin(STATES).all()
            or unique.created.isna().any()):
        raise ValueError("Unexpected price, timestamp or listing status")
    return unique


def read(path):
    frame = pd.read_excel(path, dtype=str, keep_default_na=False,
                          usecols=list(SOURCE_COLUMNS)).rename(columns=SOURCE_COLUMNS)
    return len(frame), validate(frame)


def summarize(label, frame, hits, single):
    part = frame.loc[hits]
    active = part.loc[part.status.eq("ITEM_STATUS_ON_SALE")]
    matched = part.created.dt.date.between(START, END)
    known = active.loc[~active.seller.isin(["", "0"])]
    frequency = known.groupby("seller").size()
    result = dict(format=label, total=len(part))
    result.update({name: int(part.status.eq(raw).sum()) for raw, name in STATES.items()})
    result.update(created_in_window=int(matched.sum()),
                  active_created_in_window=int((matched & part.status.eq("ITEM_STATUS_ON_SALE")).sum()),
                  active_single_tag=int(single.loc[active.index].sum()) if single is not None else None,
                  active_known_seller=len(known), sellers=len(frequency),
                  top_ten_listings=int(frequency.nlargest(10).sum()))
    for key, q in [("p25", 0.25), ("median", 0.5), ("p75", 0.75)]:
        result[key + "_jpy"] = float(active.price.quantile(q)) if len(active) else None
    return result


def extract(merchandise, puzzles, destination):
    n1, merch = read(merchandise)
    n2, general = read(puzzles)
    if set(merch.listing) & set(general.listing):
        raise ValueError("An ID occurs in both searches")
    for frame in (merch, general):
        if frame.created.max().date() != REFERENCE:
            raise ValueError("Different snapshot. Revisit the date alignment before rebuilding.")
    title = merch.title.map(normalize)
    strict = title.str.contains("恋と深空", regex=False) & title.str.contains("シン", regex=False)
    masks = {key: title.str.contains(pattern) for key, pattern in FORMATS.items()}
    tags = sum(mask.astype(int) for mask in masks.values())
    formats = [summarize(name, merch, strict & mask, tags.eq(1)) for name, mask in masks.items()]
    other = general.title.map(normalize)
    puzzle_hits = other.str.contains(FORMATS["Jigsaw puzzle"])
    game_hits = other.str.replace(r"\W", "", regex=True).str.contains(BROAD_GAME)
    audit = {
        "merchandise": {
            "raw": n1, "unique": len(merch),
            "latest_creation": str(merch.created.max().date()),
            "strict": summarize("All strict matches", merch, strict, None),
            "untagged": int((strict & tags.eq(0)).sum()),
            "multi_tagged": int((strict & tags.gt(1)).sum()),
            "puzzle_mentions_any_title": int(masks["Jigsaw puzzle"].sum()),
        },
        "puzzles": {
            "raw": n2, "unique": len(general),
            "latest_creation": str(general.created.max().date()),
            "tagged": summarize("Puzzle titles", general, puzzle_hits, None),
            "game_mentions_any_title": int(game_hits.sum()),
            "game_and_puzzle": int((puzzle_hits & game_hits).sum()),
        },
        "creation_window": [str(START), str(END)],
    }
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "sample.json").write_text(json.dumps(audit, indent=2, allow_nan=False) + "\n",
                                              encoding="utf-8", newline="\n")
    with (destination / "formats.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(formats[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(formats)


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("merchandise", type=Path)
    cli.add_argument("puzzles", type=Path)
    cli.add_argument("--trends", type=Path)
    cli.add_argument("--out", type=Path, default=ROOT / "private/rebuilt")
    args = cli.parse_args()
    extract(args.merchandise, args.puzzles, args.out)
    if args.trends:
        normalize_trends(args.trends, args.out / "google_trends.csv")
