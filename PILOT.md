# Pilot brief | Sylus desk puzzle versus acrylic stand

**Decision** — Does a compact display puzzle justify a small production run at a common selling price? This is a proposed experiment. No customer orders, supplier quotes or licensing arrangements are represented as observed.

## Before taking orders

1. **Refresh the shortlist.** Run the same five-term Japanese search comparison. Collect Caleb and Sylus marketplace listings on the same dates using matched filters, sort orders, page limits and aliases. Repeat the puzzle search and check licensed retail channels. Review a sample of matches and misses by hand. Reconsider the character if the evidence changes.
2. **Confirm feasibility.** Obtain permissions, prototype costs and supplier minimums for both formats. Confirm packaging, fulfilment, royalties, payment fees, acquisition costs, reserves for returns and the cancellation process. Resolve any uncertainty before listing either offer.
3. **Prepare the offers.** Use the same approved artwork, display footprint, price, shipping terms, delivery promise and traffic sources. The puzzle offers an assembly activity and a display piece. The stand offers immediate display. The proposed ¥2,200 price is close to the observed generic puzzle median of ¥2,199 and above the stand median of ¥1,650.
4. **Fix the design in advance.** Estimate baseline conversion and the smallest economically meaningful improvement from a pretest. Select a sample size for the planned decision rule and specify the enrollment dates, refund horizon, exclusion rules and guardrails before opening. The calculator's 1,000 visitors per version illustrates scale only. No power calculation is possible from the historical searches alone.

## Run one comparison

Assign eligible visitors at random in equal proportions, persist assignment across visits and cap each visitor at one unit. Track all assigned visitors, including non-buyers. Keep both versions available together. Predetermine how orders will be honoured or refunded if a minimum is missed. Do not stop early after a promising day.

After the refund window, count paid, uncancelled orders. Check assignment balance, cancellations, late deliveries and returns. Invalidate the comparison if assignment, availability or checkout differs across versions in an unintended way. Keep rights, safety and fulfilment checks separate from the economic rule.

## Estimate the minimum volume

For each product, express amounts in yen per retained unit unless marked as fixed.

```text
contribution = price × (1 − percentage costs / 100) − production and packing − fulfilment
break-even orders = ceiling(fixed costs / contribution)
required orders = max(break-even orders, supplier minimum)
required conversion = required orders / assigned visitors
net per visitor = (retained orders × contribution − fixed costs) / assigned visitors
```

Stop if contribution is zero or negative. A required conversion above 100% is infeasible under the one-unit rule. Include arm-specific acquisition or other incremental costs in the fixed total when known. Apply a consistent allocation for shared costs. If cost depends on quantity, rerun with the actual tier. The calculation assumes one unit produced per retained order with no leftover stock. Review any unavoidable overproduction separately.

The base puzzle scenario produces **¥510** per order. A minimum of 50 units and ¥30,000 in fixed costs require 59 orders. With 1,000 assigned visitors that is 5.9%. At ¥1,650, the same costs require 429 orders. The price sensitivity table holds cost constant and does not model how buyers respond.

## Evaluate a completed test

Copy [the blank aggregate template](templates/preorders.csv) into the ignored `private/` directory as `preorders.csv`. Fill both rows with observed integer counts and actual whole-yen cost assumptions for each product. Enter fees and royalties as a whole percentage, for example 20 for 20%. Use the assigned visitor count in each row. Keep individual identities and payment records outside the repository.

```bash
python -m analysis.pilot private/preorders.csv
```

[The evaluator](analysis/pilot.py) compares net yen per assigned visitor for the puzzle and stand. Each arm uses a two-sided 95% Wilson interval for retained order probability. Multiplying by the positive contribution and subtracting fixed cost per visitor gives corresponding bounds on net value. Subtract the stand's upper bound from the puzzle's lower bound for a conservative directional check. Each tail uses approximately 2.5%, giving a nominal one-sided 95% lower bound by the union bound.

This approximation assumes independent visitors, a fixed horizon, one order per visitor and fixed known costs. It omits cost uncertainty. Stress-test supplier quotes separately. A common price isolates the choice between these two offers at that price. It cannot determine the best price for either product.

| Outcome | Action |
| --- | --- |
| Non-positive contribution, unresolved permissions or unacceptable operational risk | Stop and redesign |
| Puzzle orders below required volume | Hold production |
| Volume reached but the lower bound is zero or negative | Treat the advantage as inconclusive and keep the existing option under review |
| Volume reached, positive lower bound and all checks cleared | Review a limited batch against confirmed orders |

A failed comparison can motivate a separate price experiment. A positive result applies only to the tested character, offers, audience and price.
