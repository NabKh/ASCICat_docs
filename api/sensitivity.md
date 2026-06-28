# Uncertainty

{py:class}`~ascicat.sensitivity.SensitivityAnalyzer` reports *how robust* a
ranking is, rather than asserting it. It bootstraps the ranking under three
independent sources of uncertainty — pillar weights, per-descriptor error bars,
and scoring-range choices — and returns rank-confidence bands and the
probability that each candidate stays within the top $k$.

```{eval-rst}
.. autosummary::

   ascicat.sensitivity.SensitivityAnalyzer
```

## SensitivityAnalyzer

```{eval-rst}
.. autoclass:: ascicat.sensitivity.SensitivityAnalyzer
   :members:
```
