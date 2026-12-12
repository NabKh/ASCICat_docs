# Getting started

## Installation

ASCICat requires Python 3.10 or newer. It is not yet published on PyPI; install it from the source repository:

```bash
git clone https://github.com/NabKh/ASCICat.git
cd ASCICat
pip install -e ".[dev,notebooks]"
```

Core dependencies: `numpy`, `pandas`, `pyyaml`, `scipy`, `matplotlib`. Optional extras:

| Extra | Installs | Use case |
|-------|----------|----------|
| `[dev]` | pytest, pytest-cov, hypothesis, ruff, mypy | Running tests and linting |
| `[notebooks]` | jupyter, matplotlib, plotly | Interactive tutorials with 3D figures |
| `[gui]` | PyQt5, matplotlib | Desktop GUI (`ascicat gui`) |
| `[prices-live]` | requests | Manual price-YAML refresh |

The code examples on this site assume the working directory is the root of the cloned repository, so that paths such as `case_studies/...` resolve.

## Five-step quickstart

### 1. Load a reaction config

```python
from ascicat import get_default_config, list_reactions

print(list_reactions())          # registered (reaction, pathway) keys
cfg = get_default_config("HER")  # HER acidic (default pathway)
```

`list_reactions()` returns 12 keys for 10 distinct configurations: `("HER", None)` is an alias of HER acid and `("CO2RR", None)` an alias of the CO pathway.

:::{note} Custom configs
You can also load from YAML for full control over descriptors, scoring parameters, and weights:

```python
from ascicat import ReactionConfig
import yaml

with open("case_studies/cs1_her_surface_energy/cs1_her_gamma.yaml") as f:
    cfg_cs1 = ReactionConfig.from_dict(yaml.safe_load(f))
```
:::

### 2. Prepare your data

ASCICat expects a pandas DataFrame with one row per catalyst and one column for every descriptor the config reads (`cfg.all_required_columns()`). The built-in HER config reads `dG_H`, `surface_energy`, `cost_USD_per_kg` and `HHI`. The price, supply-concentration and critical-mineral columns can be filled from the bundled tables with `enrich_dataframe`:

```python
import pandas as pd
from ascicat.prices import enrich_dataframe

print(cfg.all_required_columns())

# Illustrative activity and stability values, not a dataset.
df = pd.DataFrame({
    "name":           ["Pt", "Pd", "Ni", "Au", "Cu"],
    "dG_H":           [-0.09, -0.18, -0.28, 0.30, 0.10],   # eV
    "surface_energy": [ 2.49,  2.00,  2.45, 1.51, 1.79],   # J/m^2
})
df = enrich_dataframe(df, element_column="name")  # adds cost_USD_per_kg, HHI, is_us_critical_2025
```

`enrich_dataframe` accepts element symbols and formulas (`"Cu3Pt"`, `"IrO2"`); see [Cost and supply risk](concepts/cost-and-supply.md). A constituent missing from a bundled table gives NaN, never a silent default.

For a real screening study, load the data from a file. The column names must match the config; the case-study datasets ship with their own YAML configs (see [Case studies](case-studies.md)):

```python
df_cs1 = pd.read_csv("case_studies/cs1_her_surface_energy/data/her_dataset.csv")
```

### 3. Rank

```python
from ascicat import ASCICalculator

calc = ASCICalculator(cfg)
ranked = calc.rank(df)
print(ranked.sort_values("rank")[["name", "S_activity", "S_stability", "S_cost", "ASCI_score", "rank"]])
```

Custom pillar weights (non-negative, summing to 1):

```python
ranked_a = calc.rank(df, weights=(0.5, 0.3, 0.2))
```

### 4. Assess sensitivity

```python
from ascicat import SensitivityAnalyzer

sa = SensitivityAnalyzer(calc, df)

# Weight sensitivity: each weight gets absolute Gaussian noise N(0, 0.05),
# then the weights are clipped at zero and renormalised to sum to 1.
weight_sens = sa.weight_bootstrap(n_samples=1000, sigma=0.05, seed=42, top_k=(1, 3))

# Scoring-range sensitivity: x_min / x_max multiplied by a mean-one log-normal factor.
range_sens = sa.scoring_range_bootstrap(n_samples=500, sigma=0.10, seed=42)
print(weight_sens.assign(name=df["name"])[["name", "rank_median", "rank_p5", "rank_p95", "prob_top1"]])
```

Each bootstrap returns a DataFrame in the row order of `df` with `rank_median`, `rank_p5`, `rank_p95`, `rank_mean`, `rank_std`, `ASCI_median`, `ASCI_p5`, `ASCI_p95` and `frac_nan` (the fraction of draws in which the score was undefined). With `top_k=(1, 3)` it also reports `prob_top1` and `prob_top3`, the probability that a catalyst stays within the top k once the uncertainty is propagated (see [Sensitivity](concepts/sensitivity.md#selection-probability-top-k)). The descriptor-uncertainty bootstrap needs per-row σ columns and is described on the same page.

### 5. Visualise

```python
from ascicat import ResultsVisualizer

viz = ResultsVisualizer(ranked, cfg)
paths = viz.generate_publication_figures(output_dir="figures/", formats=("png", "pdf"), dpi=600)
```

This writes four panels (3D Pareto score space, volcano, ASCI landscape with iso-contours, top performers) and a combined four-panel figure, each in every requested format. A panel that cannot be drawn for a given config or dataset is skipped with a logged note.

---

## YAML config reference

Every ASCICat run is controlled by a `ReactionConfig`, which can be written to and read from YAML. Export a built-in config, edit it, reload:

```bash
ascicat dump-config HER -o my_her.yaml
```

A minimal config. Each pillar needs a `name` and a list of `descriptors`; the three default weights must sum to 1 (within 1e-6):

```yaml
name: HER
pathway: acid
equilibrium_potential: 0.0
operating_conditions: {U_op_V_RHE: 0.0, pH_op: 0.0, T_K: 298.15}

pillars:
  activity:
    name: activity
    descriptors:
      - name: dG_H
        units: eV
        scoring: volcano_linear
        params: {x_star: 0.0, sigma: 0.15}
    aggregator: weighted_sum
    aggregator_weights: [1.0]
    guards: []

  stability:
    name: stability
    descriptors:
      - name: surface_energy
        units: J/m^2
        scoring: inverse_linear
        params: {x_min: 0.1, x_max: 5.0}
    aggregator: weighted_sum
    aggregator_weights: [1.0]
    guards: []

  cost:
    name: cost
    descriptors:
      - name: cost_USD_per_kg
        units: USD/kg
        scoring: lower_is_better_log
        params: {x_min: 0.5, x_max: 200000}
    aggregator: weighted_sum
    aggregator_weights: [1.0]
    guards: []

default_weights: [0.3333333333333333, 0.3333333333333333, 0.3333333333333333]
```

Load it with `ReactionConfig.from_yaml(text)` or `ReactionConfig.from_dict(yaml.safe_load(f))`.

:::{tip} Reproducibility
`ReactionConfig.from_yaml(cfg.to_yaml())` gives back a config with the same `to_dict()` content, and so the same scores. Ship the YAML alongside any figure so that results can be reproduced exactly.
:::

---

## CLI reference

```bash
ascicat list-reactions                               # show all built-in reactions
ascicat info OER --pathway acid                      # inspect a config's descriptors
ascicat dump-config HER -o her.yaml                  # export YAML for editing
ascicat rank --reaction HER -i data.csv -o ranked.csv
ascicat sensitivity --reaction HER -i data.csv -o sens.csv -n 1000
ascicat enrich-prices -i raw.csv -o priced.csv       # needs an 'element' column (symbol or formula)
ascicat figures --reaction OER --pathway acid -i oer.csv -o figs/
ascicat analyze --reaction HER -i her.csv -o results/
ascicat batch batch.json                             # multi-job execution
ascicat examples --reaction HER -o demo/             # generate a quick example
ascicat cite                                         # print BibTeX
ascicat gui                                          # launch desktop GUI
```

`ascicat sensitivity` offers the weight (`--mode weights`, default) and descriptor-uncertainty (`--mode descriptor`) bootstraps; the scoring-range bootstrap and `top_k` selection probabilities are available from Python.

---

## Desktop GUI

```bash
pip install -e ".[gui]"
ascicat gui
```

The GUI has five tabs: data and setup (load a table, enrich it with prices, pick a built-in reaction or load a YAML, edit descriptor parameters, set weights), calculation, results (top-N table, exports, diverse batch selection), visualisation (ten plot types: 3D score space, volcano, ASCI iso-contours, top-N pillar bars, pillar score distributions, ternary projection, Pareto front, rank shift across weight presets, correlation matrix, sensitivity rank bands) and sensitivity (weight, descriptor-σ and scoring-range bootstraps). The weight sliders start from the weights of the loaded configuration, and the same weights are used for ranking, plots and sensitivity. Every number is computed by the library classes, so results match the Python API and the CLI.
