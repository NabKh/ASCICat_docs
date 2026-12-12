# Sensitivity analysis

A catalyst ranking is only as trustworthy as the assumptions behind it. ASCICat's `SensitivityAnalyzer` provides three bootstrap methods that quantify how sensitive the ranking is to parameter choices and data uncertainty. The analyzer takes the calculator and the candidate dataframe in its constructor; each bootstrap then takes the number of draws first:

```python
import pandas as pd
import yaml
from ascicat import ASCICalculator, ReactionConfig, SensitivityAnalyzer

with open("case_studies/cs1_her_surface_energy/cs1_her_gamma.yaml") as f:
    cfg = ReactionConfig.from_dict(yaml.safe_load(f))
df = pd.read_csv("case_studies/cs1_her_surface_energy/data/her_dataset.csv")

sa = SensitivityAnalyzer(ASCICalculator(cfg), df)
```

## Weight bootstrap

Pillar weights ($w_A, w_S, w_C$) are inherently subjective. The weight bootstrap adds absolute Gaussian noise $\mathcal{N}(0, \sigma)$ to each of the config's default weights, clips negative values to zero, renormalises the weights to sum to 1, and re-ranks:

```python
result = sa.weight_bootstrap(n_samples=1000, sigma=0.05, seed=42)
```

This is a clip-and-renormalise scheme, not a projection onto the simplex and not a Dirichlet draw. The noise is absolute, not relative: the default $\sigma = 0.05$ is about 15 % of an equal weight of 1/3. Renormalisation removes the common-mode part of the noise, so the realised spread of each weight is smaller than $\sigma$ (about 0.041 for three equal weights at $\sigma = 0.05$). Larger $\sigma$ tests stability under more aggressive reweighting.

**Output per catalyst**: rank and ASCI-score distributions (see the table below).

A catalyst with median rank 1 and a narrow $[p5, p95]$ band (e.g. $[1, 3]$) is a reliable top candidate. A catalyst with median rank 2 but $[p5, p95] = [1, 15]$ is sensitive to weight choice and warrants caution.

## Descriptor-uncertainty bootstrap

DFT-computed descriptors carry systematic and random errors. BEEF-vdW functionals provide ensemble standard deviations; ML surrogate models provide prediction uncertainties. The descriptor bootstrap uses these per-row $\sigma$ values to perturb each descriptor and re-rank. Descriptors scored on a log scale (`*_log` scorers, such as prices and rates) are perturbed log-normally with mean $x$ and standard deviation $\sigma$, so they stay positive; all others get Gaussian noise $\mathcal{N}(0, \sigma)$. Guard descriptors are not perturbed.

The $\sigma$ column of a descriptor is named explicitly by its `uncertainty_column` field; ASCICat does not guess column names. Here an uncertainty column is attached to the CS1 activity descriptor:

```python
from dataclasses import replace

act = cfg.activity
d_act = replace(act.descriptors[0], uncertainty_column="DFT_ads_E_sigma")
cfg_u = cfg.with_pillar("activity", replace(act, descriptors=(d_act,)))

df_u = df.assign(DFT_ads_E_sigma=0.1)   # an assumed uniform 0.1 eV error
result = SensitivityAnalyzer(ASCICalculator(cfg_u), df_u).descriptor_uncertainty_bootstrap(
    n_samples=500, seed=42)
```

The bootstrap raises an error if no descriptor has an `uncertainty_column`, if a named $\sigma$ column is missing from the dataframe, or if $\sigma$ is missing for a row whose value is defined (write 0 explicitly for a value known exactly). The built-in HER config names `dG_H_sigma` for its `dG_H` descriptor.

**Interpretation**: reveals which catalysts hold their ranking under DFT error bars. A candidate at rank 1 under the mean prediction but rank 20 under $1\sigma$ perturbation is not a reliable recommendation.

## Scoring-range bootstrap

The normalisation boundaries ($x_{\min}$, $x_{\max}$) in scoring functions are often chosen by convention rather than derived from first principles. The scoring-range bootstrap multiplies every non-zero target parameter by an independent log-normal factor $\exp(\mathcal{N}(-\sigma^2/2, \sigma))$, whose mean is 1 (no drift of the nominal range), and re-ranks:

```python
result = sa.scoring_range_bootstrap(n_samples=500, sigma=0.15, seed=42)
print(result.attrs["n_fallback"])
```

By default `params_to_perturb=("x_min", "x_max")`; `("sigma",)` perturbs volcano widths and `("tau",)` the Pourbaix soft step. Parameters equal to zero cannot be scaled: they are left unchanged and a warning names them. Guard descriptors are not perturbed. A draw that gives an invalid range (`x_max <= x_min`) is redrawn up to 16 times, after which the nominal configuration is used; the number of such fallbacks is stored in `result.attrs["n_fallback"]`.

**Interpretation**: tests whether the ranking depends on the arbitrary choice of normalisation range. If widening the cost range from $[\$0.5, \$200k]$ to $[\$0.3, \$300k]$ reshuffles the top 10, the cost pillar's scoring boundaries need justification.

## Combining bootstrap results

All three methods return DataFrames with the same schema, in the row order of the input dataframe, making them directly comparable:

| Column | Meaning |
|--------|---------|
| `rank_median` | Median rank across bootstrap samples |
| `rank_p5` | 5th percentile (best case) |
| `rank_p95` | 95th percentile (worst case) |
| `rank_mean` | Mean rank |
| `rank_std` | Standard deviation of rank |
| `ASCI_median`, `ASCI_p5`, `ASCI_p95` | Median and 5th/95th percentiles of the ASCI score |
| `frac_nan` | Fraction of draws in which the candidate's score was undefined |
| `prob_top{k}` | Selection probability for each `k` in `top_k` (see below) |

Within each draw, ranks are ordinal: exact ties are broken uniformly at random, and candidates with an undefined score are placed after all scored candidates. The rank and score bands are Monte Carlo propagation bands under the stated perturbation model, not resampling confidence intervals.

A catalyst that is stable across all three bootstraps (weight perturbation, descriptor noise, and scoring-range variation) is a strong candidate for experimental follow-up.

## Selection probability (top-k)

A median rank or a percentile band still reports a *rank*. When the question is operational (*should this candidate go into the next synthesis batch?*) the more direct quantity is the probability that it survives in the top k once the uncertainty is propagated. Pass `top_k` to any of the three bootstraps to add a `prob_top{k}` column for each threshold:

```python
result = sa.weight_bootstrap(n_samples=2000, seed=42, top_k=(5, 10))
result[["rank_median", "prob_top5", "prob_top10"]].sort_values("rank_median").head(10)
```

`prob_top5` is the fraction of bootstrap draws in which the catalyst had a defined score and an ordinal rank of at most five. Because ties are broken at random and undefined scores never count, the column sums to at most k over all candidates. A candidate with `prob_top5 = 0.95` is a top-five pick under almost any defensible weighting or data realisation; one with `prob_top5 = 0.40` is a genuine coin-flip and should not be prioritised on its point rank alone. The probability is monotone in `k` (a looser threshold can only raise it); for `k` at or above the number of candidates it equals `1 - frac_nan`.

A self-driving lab or active-learning loop can use this output directly: a ranking becomes a shortlist with a probability attached to each choice.

## Reproducibility

All sampling uses `numpy.random.Generator` from `default_rng`. Pass `seed` to make any run bit-for-bit reproducible. Without a seed, each call uses fresh entropy.
