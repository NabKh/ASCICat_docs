# Getting started

## Installation

ASCICat requires Python 3.10 or newer.

From PyPI:

```bash
pip install ascicat
```

From source:

```bash
git clone https://github.com/NabKh/ASCICat.git
cd ASCICat
pip install -e ".[dev,notebooks]"
```

Core dependencies: `numpy`, `pandas`, `pyyaml`, `scipy`, `matplotlib`. Optional extras:

| Extra | Installs | Use case |
|-------|----------|----------|
| `[dev]` | pytest, hypothesis, ruff, mypy | Running tests and linting |
| `[notebooks]` | jupyter, plotly | Interactive tutorials with 3D figures |
| `[gui]` | PyQt5, matplotlib | Desktop GUI (`ascicat gui`) |
| `[prices-live]` | requests | Manual price-YAML refresh |

## Five-step quickstart

### 1. Load a reaction config

```python
from ascicat import get_default_config, list_reactions

print(list_reactions())          # registered reaction/pathway configs
cfg = get_default_config("HER")  # HER acidic (default)
```

:::{note} Custom configs
You can also load from YAML for full control over descriptors, scoring parameters, and weights:

```python
from ascicat import ReactionConfig
import yaml

with open("my_config.yaml") as f:
    cfg = ReactionConfig.from_dict(yaml.safe_load(f))
```
:::

### 2. Prepare your data

ASCICat expects a pandas DataFrame with one row per catalyst and columns matching the descriptor names in the config.

```python
import pandas as pd

df = pd.DataFrame({
    "name":            ["Pt", "Pd", "Ni", "MoS2", "Au", "Cu"],
    "dG_H":            [-0.09, -0.18, -0.28, 0.06, 0.30, 0.10],
    "surface_energy":  [ 2.49,  2.00,  2.45, 0.50, 1.51, 1.79],
    "cost_USD_per_kg": [32000, 30000,    18,  200, 60000,    9],
})
```

For a real screening study, load from CSV:

```python
df = pd.read_csv("case_studies/cs1_her_surface_energy/data/her_dataset.csv")
```

### 3. Rank

```python
from ascicat import ASCICalculator

calc = ASCICalculator(cfg)
ranked = calc.rank(df)
print(ranked[["name", "S_activity", "S_stability", "S_cost", "ASCI_score", "rank"]])
```

Custom pillar weights (must sum to 1):

```python
ranked = calc.rank(df, weights=(0.5, 0.3, 0.2))
```

### 4. Assess sensitivity

```python
from ascicat import SensitivityAnalyzer

sa = SensitivityAnalyzer(cfg)

# Weight sensitivity: how stable is the ranking under +/- 10% weight perturbation?
weight_sens = sa.weight_bootstrap(ranked, n_samples=1000, sigma=0.10, seed=42)

# Descriptor uncertainty: how stable under DFT error bars?
desc_sens = sa.descriptor_uncertainty_bootstrap(ranked, n_samples=500, seed=42)
```

Each bootstrap returns a DataFrame with `rank_median`, `rank_p5`, `rank_p95`, `rank_mean`, and `rank_std` per catalyst. Pass `top_k=(5, 10)` to also report `prob_top5` / `prob_top10` — the probability each catalyst stays within the top k once the uncertainty is propagated (see [Sensitivity](concepts/sensitivity.md#selection-probability-top-k)).

### 5. Visualise

```python
from ascicat import ResultsVisualizer

viz = ResultsVisualizer(ranked, cfg)
viz.generate_publication_figures(output_dir="figures/", formats=("png", "pdf"), dpi=600)
```

This produces: ranked bar chart, pillar-score heatmap, activity-cost contour, and 3D Pareto surface.

---

## YAML config reference

Every ASCICat run is controlled by a YAML config. Export a built-in config, edit it, reload:

```bash
ascicat dump-config HER -o my_her.yaml
```

A minimal config structure:

```yaml
name: HER
pathway: acid
equilibrium_potential: 0.0

pillars:
  activity:
    descriptors:
      - name: dG_H
        scoring: volcano_gaussian
        params: {x_star: 0.0, sigma: 0.15}
    aggregator: weighted_sum
    aggregator_weights: [1.0]
    guards: []

  stability:
    descriptors:
      - name: surface_energy
        scoring: inverse_linear
        params: {x_min: 0.1, x_max: 5.0}
    aggregator: weighted_sum
    aggregator_weights: [1.0]
    guards: []

  cost:
    descriptors:
      - name: cost_USD_per_kg
        scoring: lower_is_better_log
        params: {x_min: 0.5, x_max: 200000}
    aggregator: weighted_sum
    aggregator_weights: [1.0]
    guards: []

default_weights: [0.333, 0.333, 0.333]
```

:::{tip} Reproducibility
Every `ReactionConfig` round-trips losslessly through YAML. Ship the YAML alongside any figure so that results can be exactly reproduced.
:::

---

## CLI reference

```bash
ascicat list-reactions                    # show all built-in reactions
ascicat info OER --pathway acid           # inspect a config's descriptors
ascicat dump-config HER -o her.yaml       # export YAML for editing
ascicat rank --reaction HER -i data.csv   # rank from the command line
ascicat sensitivity --reaction HER -i data.csv -n 1000
ascicat enrich-prices -i raw.csv -o priced.csv
ascicat figures --reaction OER --pathway acid -i oer.csv -o figs/
ascicat analyze --reaction HER -i her.csv -o results/
ascicat batch batch.json                  # multi-job execution
ascicat examples --reaction HER -o demo/  # generate a quick example
ascicat cite                              # print BibTeX
ascicat gui                               # launch desktop GUI
```

---

## Desktop GUI

```bash
pip install -e ".[gui]"
ascicat gui
```

The GUI provides a tab-based workflow: load data, load config, calculate ASCI, view ranked table, browse all plot panels, and run sensitivity analysis. No coding required.
