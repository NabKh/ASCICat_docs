# Multi-objective analysis

The composite score collapses the three pillars to one number for ranking. The trade-off behind that number is itself worth inspecting, and `ResultsAnalyzer` (with a few module-level helpers) provides the standard multi-objective tools for doing so. The examples below use the CS1 case study:

```python
import pandas as pd
import yaml
from ascicat import ASCICalculator, ReactionConfig

with open("case_studies/cs1_her_surface_energy/cs1_her_gamma.yaml") as f:
    cfg = ReactionConfig.from_dict(yaml.safe_load(f))
df = pd.read_csv("case_studies/cs1_her_surface_energy/data/her_dataset.csv")
ranked = ASCICalculator(cfg).rank(df)
```

## Pareto front

A candidate is **Pareto-optimal** when no other candidate beats it on all three pillars at once. The Pareto front is the set of defensible compromises — every member is the best available somewhere in the activity–stability–cost trade-off.

```python
from ascicat import ResultsAnalyzer
front = ResultsAnalyzer(ranked, cfg).pareto_optimal()
```

## Hypervolume

The **hypervolume** indicator (Zitzler & Thiele 1999) is the size of the objective-space region dominated by the front, measured from a reference point (the origin, since pillar scores are normalised to $[0,1]$). It is the standard single-number summary of how well a front spans the trade-off: a larger hypervolume means the candidate set covers more of the achievable activity–stability–cost space.

```python
hv = ResultsAnalyzer(ranked, cfg).pareto_hypervolume()
```

The computation is exact for one, two, or three objectives — which covers the pillar case directly. It is useful for comparing candidate libraries, or for tracking how much of the trade-off space a closed-loop campaign has filled in over successive rounds.

## Crowding distance

The NSGA-II **crowding distance** (Deb et al. 2002) measures how isolated each front member is: the normalised gap to its nearest neighbours, with the extremes set to infinity. It is a per-point density score, useful when choosing a spread-out subset of the front for follow-up (and complementary to the diversity-aware [batch selection](batch-selection.md)).

```python
from ascicat import crowding_distance
d = crowding_distance(front[["S_activity", "S_stability", "S_cost"]].to_numpy())
```

## Data-driven weights

The pillar weights $(w_A, w_S, w_C)$ are a deliberate scientific choice. As a *cross-check*, ASCICat can also derive weights from the candidate set itself: entropy weighting (by each pillar's dispersion) and CRITIC (Diakoulaki et al. 1995; dispersion plus decorrelation from the other pillars). Both work on min-max normalised columns; for `entropy_weights` this is the default `normalize=True` (pass `normalize=False` for the ASCICat 1.0 behaviour on raw values):

```python
w = ResultsAnalyzer(ranked, cfg).data_driven_weights(method="entropy")  # or "critic"
ranked2 = ASCICalculator(cfg).rank(df, weights=w)
```

:::{warning} Objective weights are a cross-check, not a verdict
Data-driven weights reflect *spread in the data*, not scientific importance. A pillar can be highly dispersed yet secondary, or near-constant yet decisive. Use them to test whether a ranking is an artefact of a particular weighting — never as a substitute for choosing weights that reflect the deployment context. The [sensitivity analysis](sensitivity.md) is the companion tool for that question.
:::
