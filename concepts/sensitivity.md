# Sensitivity analysis

A catalyst ranking is only as trustworthy as the assumptions behind it. ASCICat's `SensitivityAnalyzer` provides three bootstrap methods that quantify how sensitive the ranking is to parameter choices and data uncertainty.

## Weight bootstrap

Pillar weights ($w_A, w_S, w_C$) are inherently subjective. The weight bootstrap perturbs them by Gaussian noise, re-projects onto the simplex (non-negative, sum to 1), and re-ranks:

```python
from ascicat import SensitivityAnalyzer

sa = SensitivityAnalyzer(cfg)
result = sa.weight_bootstrap(ranked, n_samples=1000, sigma=0.10, seed=42)
```

**Output per catalyst**: median rank, 5th/95th percentile, mean, standard deviation.

A catalyst with median rank 1 and a narrow $[p5, p95]$ band (e.g. $[1, 3]$) is a reliable top candidate. A catalyst with median rank 2 but $[p5, p95] = [1, 15]$ is sensitive to weight choice and warrants caution.

**Interpretation**: $\sigma = 0.10$ means each weight is perturbed by $\pm 10\%$ of its baseline value. Larger $\sigma$ tests stability under more aggressive reweighting.

## Descriptor-uncertainty bootstrap

DFT-computed descriptors carry systematic and random errors. BEEF-vdW functionals provide ensemble standard deviations; ML surrogate models provide prediction uncertainties. The descriptor bootstrap uses these per-row $\sigma$ values to perturb each descriptor by Gaussian noise and re-rank:

```python
result = sa.descriptor_uncertainty_bootstrap(ranked, n_samples=500, seed=42)
```

This requires $\sigma$ columns in the input dataframe. For a descriptor named `dG_H`, ASCICat looks for a column named `dG_H_sigma` or `dG_H_std`.

**Interpretation**: reveals which catalysts hold their ranking under DFT error bars. A candidate at rank 1 under the mean prediction but rank 20 under $1\sigma$ perturbation is not a reliable recommendation.

## Scoring-range bootstrap

The normalisation boundaries ($x_{\min}$, $x_{\max}$) in scoring functions are often chosen by convention rather than derived from first principles. The scoring-range bootstrap perturbs these boundaries by log-normal noise and re-ranks:

```python
result = sa.scoring_range_bootstrap(ranked, n_samples=500, sigma=0.15, seed=42)
```

**Interpretation**: tests whether the ranking depends on the arbitrary choice of normalisation range. If widening the cost range from $[\$0.5, \$200k]$ to $[\$0.3, \$300k]$ reshuffles the top 10, the cost pillar's scoring boundaries need justification.

## Combining bootstrap results

All three methods return DataFrames with the same schema, making them directly comparable:

| Column | Meaning |
|--------|---------|
| `rank_median` | Median rank across bootstrap samples |
| `rank_p5` | 5th percentile (best case) |
| `rank_p95` | 95th percentile (worst case) |
| `rank_mean` | Mean rank |
| `rank_std` | Standard deviation of rank |

A catalyst that is stable across all three bootstraps (weight perturbation, descriptor noise, and scoring-range variation) is a strong candidate for experimental follow-up.

## Selection probability (top-k)

A median rank or a percentile band still reports a *rank*. When the question is operational — *should this candidate go into the next synthesis batch?* — the more direct quantity is the probability that it survives in the top k once the uncertainty is propagated. Pass `top_k` to any of the three bootstraps to add a `prob_topk` column for each threshold:

```python
result = sa.weight_bootstrap(ranked, n_samples=2000, seed=42, top_k=(5, 10))
result[["rank_median", "prob_top5", "prob_top10"]]
```

`prob_top5` is the fraction of bootstrap samples in which the catalyst ranked within the best five. A candidate with `prob_top5 = 0.95` is a top-five pick under almost any defensible weighting or data realisation; one with `prob_top5 = 0.40` is a genuine coin-flip and should not be prioritised on its point rank alone. The probability is monotone in `k` (a looser threshold can only raise it), and `top_k` values at or above the candidate count are trivially 1.

A self-driving lab or active-learning loop can use this output directly: a ranking becomes a shortlist with a probability attached to each choice.

## Reproducibility

All sampling uses `numpy.random.Generator` from `default_rng`. Pass `seed` to make any run bit-for-bit reproducible. Without a seed, each call uses fresh entropy.
