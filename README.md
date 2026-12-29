# Love and Deepspace | Merchandise opportunities in Japan

**Should a product team prototype a Sylus desk puzzle?** Shortlist Sylus and Caleb, refresh the marketplace evidence for both, then test the puzzle against an acrylic stand before buying stock. Only Sylus has a dedicated Mercari sample. That makes him the first character we can investigate in depth.

[Read the executed notebook](notebooks/merchandise_decision.ipynb) · [Explore the data](data/README.md) · [Review the pilot design](PILOT.md)

**Interactive report** — [Download the project ZIP](https://github.com/helloaiden-ai/GameIP-Market-Analysis/archive/refs/heads/main.zip), extract it and open [docs/index.html](docs/index.html) in a browser. Change the search window, filter listing counts and recalculate the minimum order quantity. The report runs offline.

![Caleb and Sylus tied at 14.62 in Japan. The Mercari sample contained 798 active plush listings, 791 badges and no puzzle title matches.](images/decision.svg)

## 1. Which characters merit a closer look?

The joint Japanese Google Trends export covers **117 weeks and five characters**. Both Mercari extracts have a latest listing creation date of 4 July 2025. Using the 13 full weeks before that date keeps later search data out of the historical decision.

| Search window | Caleb | Sylus | What changes |
| --- | ---: | ---: | --- |
| 8 weeks through 28 June 2025 | 13.50 | 12.38 | Caleb leads over a shorter period |
| **13 weeks through 28 June 2025** | **14.62** | **14.62** | Each totals 190 index points |
| 13 weeks through 5 July 2025 | 13.46 | 14.38 | Including the overlapping week puts Sylus ahead |
| 52 weeks through 28 June 2025 | 14.21 | 21.19 | Sylus leads over a longer period |
| 13 weeks ending with the 8 March 2026 row | 16.92 | 15.00 | Later attention favours Caleb |

The top two names hold across all five aligned lookbacks. In the aligned quarter Sylus has a higher weekly median (15 versus 13). With one week omitted at a time, each character leads or ties in seven of 13 runs. The evidence supports a shortlist. The later export calls for a fresh supply comparison before acting.

### Why the ranking changed

The earlier two-component SVD standardised each character separately. Its last-row score captures departures from each character's own history. That removes the average levels the team needs to compare. For the last exported week, **Rafayel** leads the standardised score, **Sylus** leads the reconstruction in original units and **Zayne** leads the observed index. The two components explain 73.47% of standardised variation. That percentage says little about who will lead next.

I use the mean on the shared index scale for the quarterly decision and retain SVD as a diagnostic. At 16 historical cutoffs, each rule selected two names from past observations. A hit means the next four-week search leader was among them.

![Four- and eight-week means each scored 15 of 16. The quarterly rule scored 14 and two-component SVD scored 9.](images/validation.svg)

Caleb or Sylus led **15 of the 16** periods. This concentrated outcome makes high hit counts possible with simple rules. The quarter matches the planning horizon. The replay offers no sales validation. [Inspect every cutoff](results/replay.csv) or [compare all windows](results/interest.csv).

## 2. What does Mercari tell us about the product?

The Sylus search returned 10,459 rows. Deduplication left 10,141 listing IDs. Requiring both the game and Sylus in the title left **7,726 listings**, including **3,772 active** at collection.

| Format | All statuses | Active | Active and created in the aligned quarter | Median active ask |
| --- | ---: | ---: | ---: | ---: |
| Plush | 1,046 | 798 | 315 | ¥2,658 |
| Can badge | 1,749 | 791 | 442 | ¥1,180 |
| Acrylic stand | 718 | 312 | 198 | ¥1,650 |
| Postcard | 642 | 198 | 115 | ¥790 |
| Art board | 216 | 172 | 121 | ¥1,500 |
| Jigsaw puzzle | 0 | 0 | 0 | — |

**Counts depend on what we count.** Plush leads badges by seven active listings. Among active listings created during the quarter, badges lead by 127. Ten sellers account for 81.3% of active plush listings with known sellers, compared with 48.7% for badges. Inventory concentration can look like broad popularity.

**The puzzle hypothesis survives a reverse check.** No title in the broader 10,141-listing merchandise sample matched the puzzle terms. In the separately ranked puzzle search, no title among 11,771 distinct listings matched the game aliases. The 9,348 active titles explicitly mentioning puzzles had a median ask of ¥2,199.

These searches cover different slices of Mercari. Missing keywords, bundles, other channels and weak buyer interest could all explain the zero. Format tags overlap and 3,541 strict titles matched none of them. Prices are listing-level asks. Sales velocity, willingness to pay and an unmet market need remain unknown.

## 3. What is worth testing?

A compact puzzle gives buyers something to assemble and display. An acrylic stand serves the same display use and appears in 312 active Sylus listings. Compare them with the same artwork, price and traffic source after checking licensing, supplier quotes and fresh search results.

**A proposed ¥2,200 price is 33% above the stand median.** The experiment measures which offer works at that price. A weak stand result could reflect the premium. A separate price test would be needed to generalise.

| Illustrative puzzle price | Contribution per retained order | Break-even orders | Orders required including 50-unit minimum |
| ---: | ---: | ---: | ---: |
| ¥1,650 | ¥70 | 429 | 429 |
| ¥2,000 | ¥350 | 86 | 86 |
| **¥2,200** | **¥510** | **59** | **59** |
| ¥2,400 | ¥670 | 45 | 50 |

The [planning assumptions](data/pilot.json) allow ¥850 for production and packing, ¥400 for fulfilment, 20% for fees and royalties, and ¥30,000 in fixed costs. At ¥2,200, **58 retained orders lose ¥420 and 59 leave just ¥90**. Even a small omitted cost matters. These are scenarios. No pilot has run.

Advance only if retained orders cover the quoted minimum and fixed costs, and net contribution per assigned visitor shows a credible advantage over the stand. The [pilot protocol](PILOT.md) includes a blank aggregate input file and a comparison script.

## Reproduce the analysis

From the repository root with Python 3.12, run

```bash
python -m pip install -r requirements.txt
python -m analysis.build
python -m unittest discover -s tests -v
```

The build produces the [offline report](docs/index.html), [two charts](images) and [four result tables](results). The tests also rerun the notebook cells and check their saved output. The public workflow uses NumPy and aggregate inputs. Listing-level workbooks, seller identifiers and titles stay private.

[Source notes and definitions](data/README.md) · [Search model](analysis/interest.py) · [Private extraction logic](analysis/prepare.py) · [Unit economics](analysis/market.py) · [Pilot evaluation](analysis/pilot.py)

Independent historical case study. No affiliation with the publisher or marketplace is implied.
