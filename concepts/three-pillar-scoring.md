# Three-pillar scoring

## The ASCI composite score

ASCICat computes a composite score for each catalyst candidate by evaluating three pillars independently and combining them with user-specified weights:

$$
\varphi_{\text{ASCI}} = w_A \cdot S_A + w_S \cdot S_S + w_C \cdot S_C
$$

Each pillar score $S \in [0, 1]$ is derived from one or more descriptors. A score of 1 means ideal; 0 means worst. The weights $w_A, w_S, w_C \geq 0$ must sum to 1 and reflect the user's priorities for a given screening study.

## From descriptor to pillar score

The pipeline for each pillar follows four steps:

```
raw descriptor value --> scoring function --> [0,1] score --> aggregation --> pillar score
```

**Step 1: Scoring.** Each descriptor column is mapped to $[0, 1]$ by a scoring function (volcano, monotone, step, sigmoid, or binned). See [Scoring functions](scoring-functions.md) for all 12 functions with their mathematical definitions.

**Step 2: Aggregation.** When a pillar has multiple descriptors, their scores are combined by one of four aggregators:

| Aggregator | Formula | When to use |
|------------|---------|-------------|
| `weighted_sum` | $S = \sum_i w_i \cdot s_i$ | Default. Compensatory: weakness in one descriptor can be offset by strength in another |
| `geometric_mean` | $S = \exp\!\bigl(\sum_i w_i \ln s_i\bigr)$ | When a zero in any descriptor should disqualify the candidate |
| `min_worst` | $S = \min_i s_i$ | Conservative: the pillar score equals the weakest descriptor |
| `tchebycheff` | $S = 1 - \max_i\bigl[w_i(1 - s_i)\bigr]$ | Pareto-aware: minimises the worst weighted gap from the ideal point |

:::{note} Choosing an aggregator
For most screening studies, `weighted_sum` is appropriate. Use `geometric_mean` when a candidate must perform adequately on **all** descriptors (e.g. Pourbaix stability + S-number). Use `min_worst` when the weakest link determines failure (e.g. multi-condition Pourbaix across a voltage window).
:::

**Step 3: Guards.** Binary constraints (e.g. "must not contain a US critical mineral") multiply the pillar score. A catalyst that fails a guard receives a penalised score (default 0). Guards are evaluated after aggregation.

**Step 4: Composite.** The three pillar scores are combined into the final ASCI score via the weighted sum above.

## Ranking

Candidates are ranked by ASCI score in descending order (rank 1 = highest score). Ties receive the same rank (minimum-rank convention). Candidates with missing descriptor values propagate `NaN` through the pipeline and are ranked last.

## Choosing weights

The default equal weighting ($w = 1/3, 1/3, 1/3$) is appropriate for exploratory screening where no pillar dominates. For reactions with known constraints, the built-in configs adjust weights:

| Reaction | Weights $(w_A, w_S, w_C)$ | Rationale |
|----------|--------------------------|-----------|
| Default | $(0.33, 0.33, 0.33)$ | Balanced exploration |
| OER acidic | $(0.30, 0.45, 0.25)$ | Stability weighted higher: Ir/Ru dissolution is the primary failure mode in PEM electrolysers |
| NRR | $(0.50, 0.25, 0.25)$ | Activity weighted higher: achieving meaningful Faradaic efficiency for N2 reduction remains the central challenge |

:::{tip} Validating weight sensitivity
The `SensitivityAnalyzer` provides weight-bootstrap analysis to quantify how sensitive the ranking is to weight choices. A candidate whose rank is stable across $\pm 10\%$ perturbations is a reliable recommendation. See [Sensitivity analysis](sensitivity.md).
:::

## Descriptor-agnostic design

ASCICat does not prescribe which descriptors to use. The same framework handles:

| Data source | Example descriptors |
|-------------|-------------------|
| **DFT-computed** | Adsorption energies ($\Delta G_H$, $\Delta G_{OH}$), formation energies, Pourbaix $\Delta G_{\text{pbx}}$, surface energy $\gamma$ |
| **Experimentally measured** | Exchange current density $j_0$, overpotential $\eta_{10}$, S-number, ECSA retention, Tafel slope, Faradaic efficiency |
| **ML-predicted** | GNN adsorption energies (e.g. OCx24), ML stability scores |
| **Techno-economic** | Element prices, HHI supply-concentration, critical-mineral flags |

The user selects descriptors that match their data and the reaction's mechanism, writes a YAML config (or uses a built-in one), and ASCICat handles the scoring, aggregation, and ranking.

See [Activity descriptors](activity.md), [Stability descriptors](stability.md), and [Cost and supply risk](cost-and-supply.md) for detailed documentation of supported descriptors with their mathematical formulations.
