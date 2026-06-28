# Analysis

Post-ranking diagnostics. {py:class}`~ascicat.analyze.ResultsAnalyzer` wraps a
ranked DataFrame and exposes Pareto fronts, multi-objective indicators, and
data-driven weighting schemes; the same operations are also available as
standalone functions.

```{eval-rst}
.. autosummary::

   ascicat.analyze.ResultsAnalyzer
   ascicat.analyze.pareto_optimal_mask
   ascicat.analyze.hypervolume
   ascicat.analyze.crowding_distance
   ascicat.analyze.entropy_weights
   ascicat.analyze.critic_weights
```

## ResultsAnalyzer

```{eval-rst}
.. autoclass:: ascicat.analyze.ResultsAnalyzer
   :members:
```

## Pareto and indicator functions

```{eval-rst}
.. autofunction:: ascicat.analyze.pareto_optimal_mask
.. autofunction:: ascicat.analyze.hypervolume
.. autofunction:: ascicat.analyze.crowding_distance
```

## Data-driven weights

```{eval-rst}
.. autofunction:: ascicat.analyze.entropy_weights
.. autofunction:: ascicat.analyze.critic_weights
```
