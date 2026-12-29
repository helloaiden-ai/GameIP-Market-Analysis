# Data and methods

The public build starts from the four files in this directory. The private preparation step is optional. No external API or marketplace login is required to reproduce the result tables.

## Search interest

[google_trends.csv](google_trends.csv) contains the observations from the [original joint export](https://github.com/helloaiden-ai/GameIP-Market-Analysis/blob/9384dd2c510cd6487a7f5bfa02a4a6fda8d0172a/data/google_trends.csv) in this repository. Only the header and export metadata changed. The region was Japan, the category was all categories and each query combined the Japanese title of Love and Deepspace with a character name.

| Query name in Japan, romanised | English label |
| --- | --- |
| Mahiru | Caleb |
| Seiya | Xavier |
| Rei | Zayne |
| Shin | Sylus |
| Homura | Rafayel |

The 117 Sunday labels run from 17 December 2023 to 8 March 2026. Compare the five series within this one export. The index ranges from 0 to 100. A zero is retained as recorded and may reflect low volume. Neither absolute searches nor buyer counts can be recovered here. Differences in spelling, character availability and release timing can affect the longer windows. The analysis makes no adjustment for campaign timing.

### Dates and sensitivity

- The latest creation date in both Mercari files is 4 July 2025. The precise collection time is unavailable. Use that date as the common reference.
- Treat a Sunday-labelled search observation as covering Sunday through Saturday. The last complete period before the reference ends on 28 June. The 13-week comparison begins on 30 March.
- The overlap check advances the cutoff by one row, holding window length fixed. The two later comparisons include or exclude the last export row, which may be partial. They are separate from the supply decision.
- [interest.csv](../results/interest.csv) covers four cutoffs, five window lengths and five names. Rank uses unrounded index totals and preserves ties. The omission count drops one week at a time and includes ties for the largest remaining total. This checks sensitivity to individual weeks.

### Model check

The original calculation centres each series and divides by its population standard deviation. For the standardised matrix, take the first two singular components and reconstruct the last row. [svd.csv](../results/svd.csv) gives this score, the reconstruction after restoring each series' mean and scale, and the actual last row. Squared singular values give the variance shares. Low rank alone imposes no time ordering and cannot establish substitution between characters.

[replay.csv](../results/replay.csv) starts with 52 training weeks. For each of 16 disjoint four-week outcomes, each rule uses only earlier rows. All transformations for SVD are refitted at the cutoff. The rules choose exactly two names. Alphabetical English name order breaks exact ties for a fixed number of slots. A hit means the next four-week mean leader was selected. The final exported week is excluded.

Training periods overlap. The original source is a single retrospectively normalised export, so this cannot recreate the precise index values available on each historical day. High scores are easier when the same names lead repeatedly. The replay evaluates the shortlist for search attention only.

## Marketplace supply

[sample.json](sample.json) gives the two selection funnels, date boundaries and overall status counts. [formats.csv](formats.csv) gives keyword-level aggregates for the strict Sylus subset. These are historical search results from Mercari Japan. The merchandise search used creation order and the puzzle search used a category filter and relevance ordering. Both can miss older, removed or differently described products.

| Selection | Merchandise search | Puzzle search |
| --- | ---: | ---: |
| Rows in workbook | 10,459 | 11,784 |
| Unique listing IDs | 10,141 | 11,771 |
| Game and Sylus in title / explicit puzzle term | 7,726 | 11,039 |
| Active among those matches | 3,772 | 9,348 |
| Sold among those matches | 3,868 | 1,307 |
| Trading among those matches | 86 | 384 |
| Created in the aligned quarter | 2,839 | 6,409 |
| Active and created in the aligned quarter | 2,022 | 5,152 |

The [preparation code](../analysis/prepare.py) reads ID, title, seller ID, status, asking price and creation timestamp. It collapses duplicate rows on those fields and rejects conflicting records for the same ID. It also checks for shared listing IDs across the two searches. Creation dates use the calendar values stored in the workbooks.

Titles undergo Unicode NFKC normalisation and case folding. The strict merchandise filter requires the Japanese game title and the Sylus token as substrings. The six keyword patterns include common abbreviations for stands and variants for badges and puzzles. The reverse search removes punctuation and checks game aliases in every unique puzzle-search title. Original-language terms appear only where the matching code needs them. These rules can miss synonyms or pick up unrelated substrings. There is no labelled holdout for title matching.

- The six independent flags allow bundles to appear in more than one row. Among strict matches, 3,541 have no tag and 182 have multiple tags. A single tag can still describe a bundle.
- `total` includes active, trading and sold. `created_in_window` counts visible listings created during the aligned quarter. `active_created_in_window` also requires active status at collection. The status at creation is unknown.
- `active_single_tag` restricts active listings to those with exactly one of the six tags. This leaves 2,154 listings. One tag does not imply one unit.
- Seller concentration is `top_ten_listings / active_known_seller` within a format. Blank and zero seller IDs are excluded only for this calculation and seller counts. Seller identities are omitted from public files.
- Price quartiles use all matched active listings in each row, with linear interpolation. They refer to the full listing in yen. Missing prices for the empty category stay blank.
- Status snapshots have no consistent exposure time or transaction dates. Dividing sold counts by total listings would confuse stocks of different ages with a sales rate. Combining index points and listing counts into a demand-to-supply ratio would also lack an interpretable unit.

### Optional private rebuild

If the original workbooks are available locally, place copies under the ignored `private/` directory and run

```bash
python -m pip install -r requirements-private.txt
python -m analysis.prepare private/merchandise.xlsx private/puzzles.xlsx --out private/rebuilt
```

To normalise the original Trends download in the same step, add `--trends private/original_trends.csv`. The current public CSV already has English labels. The extractor intentionally checks the original query order and date anchors. A new snapshot requires a new comparison window and a review of the keyword rules.

The private workbooks are excluded. Public readers can reproduce the analysis from the aggregates and inspect the matching rules. Independent reclassification of the listings requires the underlying exports.

## Product test

[pilot.json](pilot.json) contains proposed inputs only. [pricing.csv](../results/pricing.csv) varies price with the other inputs held constant. The required conversion is the order threshold divided by assigned visitors. No price elasticity or order volume is estimated. See the [experiment and decision rule](../PILOT.md).
