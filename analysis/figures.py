"""Static figures for GitHub Markdown. No browser, external font or plotting service required."""
from html import escape

INK, DIM, PAPER, LINE = "#142842", "#485d74", "#f7f9fc", "#dce3ed"
BLUE, RUST, TEAL = "#3654b5", "#b94c35", "#087264"


def text(x, y, value, size=19, fill=INK, bold=False, anchor="start"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{700 if bold else 400}" fill="{fill}">{escape(str(value))}</text>')


def rect(x, y, w, h, color, radius=0):
    return f'<rect x="{x}" y="{y}" width="{w:.3f}" height="{h}" rx="{radius}" fill="{color}"/>'


def svg(title, items, height):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="{height}" viewBox="0 0 1120 {height}" '
        'role="img" font-family="Segoe UI, Arial, sans-serif">',
        f'<title>{escape(title)}</title>', rect(0, 0, 1120, height, PAPER, 16), *items, "</svg>\n"])


def decision(results):
    left = results["interest"]["windows"]["Aligned quarter"]["13"]["rows"]
    right = sorted(results["supply"]["formats"], key=lambda r: -r["active"])
    title = "Two characters tied. One has a direct supply check."
    a = [rect(0, 0, 1120, 101, INK),
         text(38, 42, "LOVE AND DEEPSPACE     /     JAPAN", 16, "#bdcbff", True),
         text(38, 81, title, 31, "#ffffff", True),
         text(38, 148, "Search interest", 25, INK, True),
         text(38, 179, "13-week mean  ·  30 March to 28 June 2025", 18, DIM),
         text(579, 148, "Active Sylus listings", 25, INK, True),
         text(579, 179, "Title matches  ·  July 2025 Mercari sample", 18, DIM),
         rect(549, 132, 1, 330, LINE)]
    for j, r in enumerate(left):
        y = 228 + j*48
        colour = {"Caleb": BLUE, "Sylus": RUST}.get(r["name"], "#8698b4")
        a += [text(38, y, r["name"], 20), rect(160, y-15, 257, 15, LINE, 3),
              rect(160, y-15, r["mean"]/left[0]["mean"]*257, 15, colour, 3),
              text(504, y, f"{r['mean']:.2f}", 20, INK, True, "end")]
    for j, r in enumerate(right):
        y = 224 + j*41
        col = RUST if r["format"] == "Jigsaw puzzle" else INK
        a += [text(579, y, r["format"], 19, col), rect(759, y-14, 244, 14, LINE, 3),
              rect(759, y-14, r["active"]/right[0]["active"]*244, 14, TEAL, 3),
              text(1076, y, r["active"], 20, col, True, "end")]
    a += [rect(38, 481, 1040, 1, LINE),
          text(38, 519, "Of 7,726 listings matching the game and Sylus, 3,772 were active. Title keywords can overlap.", 19, DIM)]
    return svg(title, a, 548)


def validation(results):
    data = results["interest"]
    title = "Did the shortlist include the next search leader?"
    a = [text(36, 54, title, 31, INK, True),
         text(36, 91, "Two picks per rule. Each column covers the next four weeks, from December 2024 to March 2026.", 19, DIM)]
    entries = list(data["replay"])
    for i, method in enumerate(entries):
        y = 160 + i*48
        a += [text(36, y, method, 20, INK, method == "13-week mean")]
        trials = [r for r in data["trials"] if r["rule"] == method]
        for j, r in enumerate(trials):
            a += [rect(290+44*j, y-25, 34, 30, TEAL if r["hit"] else LINE, 4)]
        a += [text(1080, y, f"{sum(r['hit'] for r in trials)} / {len(trials)}", 21, INK, True, "end")]
    a += [rect(36, 498, 18, 18, TEAL, 3), text(65, 513, "Included", 18),
          rect(182, 498, 18, 18, LINE, 3), text(211, 513, "Missed", 18),
          text(1080, 513, "Outcomes measure relative search interest only.", 18, DIM, False, "end")]
    return svg(title, a, 547)
