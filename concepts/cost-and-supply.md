# Cost and supply-chain risk

The cost pillar in ASCICat goes beyond raw element price. Practical catalyst deployment depends on material cost, supply-chain concentration, and geopolitical risk. ASCICat bundles three data layers (prices, supply shares, and critical-mineral flags), aggregates them from elements to materials, and provides scoring functions for each.

## Material price

Element prices are bundled as `ascicat/prices/element_prices_2026.yaml`, covering 54 elements relevant to electrocatalysis. Prices are in USD per kg of refined metal and follow the USGS Mineral Commodity Summaries 2025 (2024 estimates); the file records `snapshot_year: 2024`. Elements for which the Mineral Commodity Summaries give no metal price (for example Fe) carry indicative values, marked as such in the file.

Representative values:

| Element | Price ($/kg) | Context |
|---------|-------------|---------|
| Fe | 0.5 | Earth-abundant base metal (indicative value) |
| Cu | 9.5 | Industrial workhorse |
| Ni | 17 | Battery/electrolyser cathode |
| Co | 33 | Supply-constrained, DRC-dominated |
| Ag | 891 | Precious metal |
| Pt | 30,540 | PGM, dominant HER/ORR catalyst |
| Ir | 154,320 | PGM, OER bottleneck |

The spread of more than five orders of magnitude (Fe at $0.5 to Ir at about $154k) motivates log-normalisation:

$$
S_{\text{cost}} = \frac{\log_{10}(x_{\max}) - \log_{10}(x)}{\log_{10}(x_{\max}) - \log_{10}(x_{\min})}
$$

The default window of the cost builder is $x_{\min} = 0.5$, $x_{\max} = 200{,}000$ $/kg (a design choice). Some built-in configs use other windows: $[1, 200\,000]$ for CO2RR and NRR, $[10, 200\,000]$ for ORR, and $[100, 300\,000]$ for acidic OER, whose candidates are dominated by PGMs.

### From elements to materials

Most catalysts are not single elements. `ascicat.prices.composition` parses a composition string (ordinary formulas such as `Cu3Pt`, `Co(BiO3)2` or `Pt0.5Au0.5`, and the `Pt-0.5-Au-0.5` notation of the Open Catalyst datasets) and aggregates the element data to the material:

- **Price** (USD per kg of material) is the mass-fraction-weighted mean of the element prices, $p = \sum_i w_i p_i$ with $w_i = x_i M_i / \sum_j x_j M_j$ ($x$ atom amounts, $M$ standard atomic weights). A price per kilogram must be weighted by mass; atomic-fraction weighting under-weights heavy elements such as Ir, Pt, Sn and Sb. `basis="atomic"` is available only to reproduce older analyses.
- Elements in `zero_cost_elements` (default H, N, O) carry mass but no price, so an oxide is priced per kilogram of oxide from its metal content, and they are ignored for HHI and criticality.
- A constituent missing from a table makes the result NaN, never a silent zero or "not critical".

```python
from ascicat.prices import composition_price, get_price_table, parse_composition

print(parse_composition("Cu3Pt"))                         # {'Cu': 3.0, 'Pt': 1.0}
print(composition_price("Cu3Pt", get_price_table()))      # mass-weighted, USD/kg
print(composition_price("Cu3Pt", get_price_table(), basis="atomic"))
```

## Supply-chain concentration (HHI)

The Herfindahl-Hirschman Index measures how concentrated global production is among countries. ASCICat bundles country-level production shares for 29 elements (`country_shares_2026.yaml`) and computes HHI as:

$$
\text{HHI} = \sum_i s_i^2
$$

where $s_i$ is country $i$'s production share in percent. HHI ranges from near 0 (perfectly distributed) to 10,000 (single-country monopoly). The "Other" share of a production table is split over 30 equal virtual producers (`n_other_countries=30` in `hhi_from_shares`), so that it does not count as one large producer. Shares for Os, Rh, Ir, Ru, Ge, Nd, Dy and Tb, which have no country table in the Mineral Commodity Summaries 2025, are flagged as estimates in the file.

The cost builders score HHI with the tier thresholds of the 2010 U.S. DOJ/FTC Horizontal Merger Guidelines, applied to element supply as in Gaultois et al. (2013); the tier scores are a design choice:

| HHI range | Interpretation | ASCICat score |
|-----------|---------------|---------------|
| $\leq 1500$ | Unconcentrated supply | 1.0 |
| $1500$ to $2500$ | Moderate concentration | 0.5 |
| $> 2500$ | High concentration risk | 0.0 |

This is the `binned` scoring function with `bins: [[1500, 1.0], [2500, 0.5]]` and `default: 0.0`. With the bundled shares, Pt (5251), Ir (7315) and Ni (2851) score 0, Pd (2960) scores 0, and Cu (1013) and Au (553) score 1.

For a multi-element material, `composition_hhi` uses by default the highest HHI among its constituents (`rule="max"`: supply risk is set by the most concentrated input); `rule="mass_weighted"` gives the mass-fraction-weighted mean instead.

## Critical-mineral flags

ASCICat bundles two critical-mineral lists as flags for 50 elements (`critical_minerals.yaml`):

- `us_critical_2025`: the U.S. 2025 Final List of Critical Minerals (90 FR 50494, 7 November 2025; methodology in USGS Open-File Report 2025-1047). Osmium is not on this list (it names Ir, Pd, Pt, Rh and Ru among the PGMs). Graphite (C), phosphate (P) and potash (K) are on it; flagging the element K for potash is a modelling choice.
- `eu_crm_2023`: the critical raw materials of Regulation (EU) 2024/1252 (Critical Raw Materials Act), Annex II.

Elements absent from the file are unknown, not "non-critical": the composition-level helpers return NaN for them. A material is flagged if any constituent is on the list.

These flags are used as `binary_guard` constraints. The flag column holds 1 for a critical material and 0 otherwise, so the guard passes when the value equals 0:

```yaml
guards:
  - name: is_us_critical_2025
    units: binary
    scoring: binary_guard
    params:
      predicate: "=="
      threshold: 0
      passes_score: 1.0
      fails_score: 0.0
```

The guard multiplies the pillar score: with `fails_score: 0.0` a catalyst containing a critical mineral receives a cost score of 0 (hard exclusion); a value between 0 and 1 gives a soft penalty. The built-in OER-acid and ORR configs use soft guards (`fails_score` 0.7 and 0.8).

## Combining cost descriptors

A typical cost pillar combines price and supply risk. This is the cost pillar of the built-in HER, OER-alkaline, CO2RR and NRR configs (with their own price windows), with a critical-mineral guard added as in OER acid:

```yaml
cost:
  name: cost
  descriptors:
    - name: cost_USD_per_kg
      units: USD/kg
      scoring: lower_is_better_log
      params: {x_min: 0.5, x_max: 200000}
    - name: HHI
      units: HHI index
      scoring: binned
      params:
        bins: [[1500, 1.0], [2500, 0.5]]
        default: 0.0
  aggregator: weighted_sum
  aggregator_weights: [0.7, 0.3]
  guards:
    - name: is_us_critical_2025
      units: binary
      scoring: binary_guard
      params: {predicate: "==", threshold: 0, passes_score: 1.0, fails_score: 0.7}
```

## Propagating price uncertainty

Element prices are volatile, and a ranking that depends on a single snapshot can mislead. Attach a per-candidate price standard deviation (same $/kg units) and ASCICat will propagate it into the ranking through the descriptor-uncertainty bootstrap. Because the price is scored on a log scale, it is perturbed log-normally (mean equal to the price, standard deviation σ), so it stays positive:

```python
from dataclasses import replace

import pandas as pd
from ascicat import ASCICalculator, SensitivityAnalyzer, get_default_config
from ascicat.prices import enrich_dataframe
from ascicat.reactions._common import cost_descriptor

cfg = get_default_config("HER")
cost = replace(cfg.cost, descriptors=(cost_descriptor(uncertainty_column="cost_sigma"),)
               + cfg.cost.descriptors[1:])
cfg = cfg.with_pillar("cost", cost)

df = pd.DataFrame({"name": ["Pt", "Ni", "Cu"],
                   "dG_H": [-0.09, -0.28, 0.10],              # illustrative values
                   "surface_energy": [2.49, 2.45, 1.79]})
df = enrich_dataframe(df, element_column="name")
df["cost_sigma"] = 0.2 * df["cost_USD_per_kg"]   # an assumed 20 % price uncertainty
df["dG_H_sigma"] = 0.0                            # the built-in dG_H names this σ column; 0 = exact

sens = SensitivityAnalyzer(ASCICalculator(cfg), df).descriptor_uncertainty_bootstrap(n_samples=1000, seed=0)
```

Every σ column a config names must be present, and a missing σ for a row whose value is defined raises an error rather than being read as zero. Candidates whose rank is robust to plausible price swings are safer commitments than those that depend on a favourable snapshot. See [Sensitivity analysis](sensitivity.md).

## Price snapshot versioning

The price YAML records a `snapshot_year` field (2024 for the bundled MCS 2025 values; read it with `ascicat.prices.get_snapshot_year()`). When reporting results, record this field so readers know which market conditions underlie the cost scoring. The `MAINTAINING.md` file in the package repository documents the procedure for updating prices from USGS sources.

## Enriching a dataframe with cost data

```python
import pandas as pd
from ascicat.prices import enrich_dataframe

df = pd.DataFrame({"formula": ["Cu3Pt", "IrO2", "Fe2Sb4"]})
df = enrich_dataframe(df, composition_column="formula")
# Adds: cost_USD_per_kg, HHI, is_us_critical_2025
# (add_eu_crm=True also adds is_eu_crm_2023)
```

`enrich_dataframe(df, composition_column=None, element_column="element", price_basis="mass", hhi_rule="max", zero_cost_elements=("H", "N", "O"), on_missing="nan", ...)` reads each row's composition from `composition_column` (or, if not given, from `element_column`, which may also hold formulas), and writes the mass-weighted price, the HHI and the critical-mineral flags. Flag columns are floats (1.0, 0.0 or NaN). With `on_missing="raise"` an unparseable composition or a constituent missing from a table raises an error instead of giving NaN.
