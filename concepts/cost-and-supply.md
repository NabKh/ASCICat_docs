# Cost and supply-chain risk

The cost pillar in ASCICat goes beyond raw element price. Practical catalyst deployment depends on material cost, supply-chain concentration, and geopolitical risk. ASCICat bundles three data layers (prices, supply shares, and critical-mineral flags) and provides scoring functions for each.

## Material price

Element prices are bundled as `ascicat/prices/element_prices_2026.yaml`, covering 52 elements relevant to electrocatalysis. Prices are in USD/kg of refined metal, sourced from USGS Mineral Commodity Summaries and Johnson Matthey PGM Market Reports.

Representative values:

| Element | Price ($/kg) | Context |
|---------|-------------|---------|
| Fe | 0.5 | Earth-abundant base metal |
| Cu | 9 | Industrial workhorse |
| Ni | 18 | Battery/electrolyser cathode |
| Co | 33 | Supply-constrained, DRC-dominated |
| Ag | 900 | Precious metal |
| Pt | 32,000 | PGM, dominant HER/ORR catalyst |
| Ir | 160,000 | PGM, OER bottleneck |

The six-order-of-magnitude spread (Fe at $0.5 to Ir at $160k) motivates log-normalisation:

$$
S_{\text{cost}} = \frac{\log_{10}(x_{\max}) - \log_{10}(x)}{\log_{10}(x_{\max}) - \log_{10}(x_{\min})}
$$

Default range: $x_{\min} = 0.5$, $x_{\max} = 200{,}000$ $/kg.

For multi-element catalysts (alloys, oxides), the composition-weighted price is computed from atomic fractions. The `enrich_dataframe()` function automates this from a composition column.

## Supply-chain concentration (HHI)

The Herfindahl-Hirschman Index measures how concentrated global production is among countries. ASCICat bundles country-level production shares for 29 elements (`country_shares_2026.yaml`) and computes HHI as:

$$
\text{HHI} = \sum_i s_i^2
$$

where $s_i$ is country $i$'s production share (in %). HHI ranges from near 0 (perfectly distributed) to 10,000 (single-country monopoly).

Standard DOJ/USGS tier thresholds:

| HHI range | Interpretation | ASCICat score |
|-----------|---------------|---------------|
| $\leq 1500$ | Unconcentrated supply | 1.0 |
| $1500$ to $2500$ | Moderate concentration | 0.5 |
| $> 2500$ | High concentration risk | 0.0 |

Scored via the `binned` function. For multi-element catalysts, the element with the highest HHI determines the supply risk (conservative approach).

## Critical-mineral flags

ASCICat bundles the **US 2025 Critical Minerals Final List** (USGS OFR2025-1047) and the **EU Critical Raw Materials Act 2023** list as binary flags for 48 elements (`critical_minerals.yaml`).

These are used as `binary_guard` constraints:

```yaml
guards:
  - name: is_us_critical_2025
    scoring: binary_guard
    params:
      column: is_us_critical_2025
      operator: "=="
      threshold: false
      passes_score: 1.0
      fails_score: 0.0
```

A catalyst containing a critical mineral receives a pillar score of 0 (hard exclusion) or a user-defined penalty (soft constraint via `fails_score`).

## Combining cost descriptors

A typical cost pillar combines price and supply risk:

```yaml
cost:
  descriptors:
    - name: cost_USD_per_kg
      scoring: lower_is_better_log
      params: {x_min: 0.5, x_max: 200000}
    - name: HHI
      scoring: binned
      params:
        bins: [[1500, 1.0], [2500, 0.5], [10000, 0.0]]
  aggregator: weighted_sum
  aggregator_weights: [0.7, 0.3]
  guards:
    - name: is_us_critical_2025
      scoring: binary_guard
      params: {column: is_us_critical_2025, operator: "==", threshold: false}
```

## Propagating price uncertainty

Element prices are volatile, and a ranking that depends on a single snapshot can mislead. Attach a per-candidate price standard deviation (same $/kg units) and ASCICat will propagate it into the ranking through the descriptor-uncertainty bootstrap:

```python
from ascicat.reactions._common import cost_descriptor

cost = cost_descriptor(uncertainty_column="cost_sigma")
# ... build the config with this cost descriptor, then:
sens = SensitivityAnalyzer(calc, df).descriptor_uncertainty_bootstrap(n_samples=1000)
```

Candidates whose rank is robust to plausible price swings are safer commitments than those that depend on a favourable snapshot. See [Sensitivity analysis](sensitivity.md).

## Price snapshot versioning

All price YAMLs record a `snapshot_year` field. When reporting results, record this field so readers know which market conditions underlie the cost scoring. The `MAINTAINING.md` file documents the procedure for updating prices from USGS sources.

## Enriching a dataframe with cost data

```python
from ascicat.prices import enrich_dataframe

df = enrich_dataframe(df, composition_column="formula")
# Adds: cost_USD_per_kg, HHI, is_us_critical_2025, is_eu_crm_2023
```

This parses the composition string, looks up per-element data from the bundled YAMLs, and computes composition-weighted values.
