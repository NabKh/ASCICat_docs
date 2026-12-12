# Batch selection

Ranking answers *which candidate is best*. Closed-loop discovery asks a different question: *which candidates should the next synthesis round actually contain?* Taking the top $n$ rows of a ranking is rarely the right answer, because the top of a ranking is usually crowded with near-duplicates — small compositional or facet variants of one motif. Synthesising ten variants of the same material spends an autonomous laboratory's limited cycles to learn almost nothing.

`select_batch` returns a batch that is simultaneously high-scoring and *diverse*, so each experiment in the round is informative.

## Method

The selection is greedy farthest-point sampling (Gonzalez, *Theor. Comput. Sci.* **38**, 293, 1985) blended with the composite score:

1. **Quality gate.** Only the top `pool_size` candidates by score are eligible (default `max(5·n, n)`), so diversity is never bought at the price of admitting poor candidates.
2. **Seed.** The first pick is the highest-scoring candidate in the pool.
3. **Greedy diversity.** Each subsequent pick maximises

    $$
    (1-\lambda)\, \tilde{s}_i \;+\; \lambda\, \frac{\min_{j \in \text{selected}} d(i, j)}{d_{\max}},
    $$

    where $\tilde{s}_i$ is the min–max-normalised composite score, $d$ is Euclidean distance in the (optionally standardised) feature space, and $d_{\max}$ rescales the distance term onto $[0,1]$.

The single knob $\lambda$ (`diversity_weight`) sets the balance: $\lambda = 0$ reproduces a pure top-$n$ by score; $\lambda = 1$ is pure farthest-point diversity within the high-scoring pool. The default feature space is the three pillar scores, so "diverse" means spread across the activity–stability–cost trade-off rather than clustered in one corner of it.

## Usage

```python
import pandas as pd
import yaml
from ascicat import ASCICalculator, ReactionConfig, select_batch

with open("case_studies/cs1_her_surface_energy/cs1_her_gamma.yaml") as f:
    cfg = ReactionConfig.from_dict(yaml.safe_load(f))
df = pd.read_csv("case_studies/cs1_her_surface_energy/data/her_dataset.csv")

ranked = ASCICalculator(cfg).rank(df)
batch = select_batch(ranked, n_select=5, diversity_weight=0.5)
batch[["symbol", "slab_millers", "ASCI_score", "batch_order"]]
```

The returned frame is the selected rows in pick order, with a `batch_order` column (1..k) and all original columns preserved.

:::{tip} Diversity in a chosen space
Pass `feature_cols` to measure diversity in a space other than the pillar scores, for example raw descriptors (`feature_cols=("DFT_ads_E", "surface_energy")` for CS1) when the goal is descriptor rather than trade-off diversity. Features are z-scored over the pool by default (`standardize=True`).
:::

:::{note} Pairs naturally with selection probability
Rank robustness and batch diversity answer complementary questions. A practical recipe is to gate on the [top-k selection probability](sensitivity.md#selection-probability-top-k) first (keep only candidates likely to be genuine top-$k$ picks), then call `select_batch` on the survivors to spread the round across the trade-off.
:::
