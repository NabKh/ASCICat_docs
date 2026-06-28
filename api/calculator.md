# Calculation

{py:class}`~ascicat.calculator.ASCICalculator` is the engine: given a
{py:class}`~ascicat.spec.ReactionConfig` and a DataFrame, it scores each
descriptor, aggregates the per-pillar scores with
{py:class}`~ascicat.aggregator.PillarAggregator`, applies guards, computes the
weighted ASCI composite, and returns a ranked DataFrame.

```{eval-rst}
.. autosummary::

   ascicat.calculator.ASCICalculator
   ascicat.aggregator.PillarAggregator
```

## ASCICalculator

```{eval-rst}
.. autoclass:: ascicat.calculator.ASCICalculator
   :members:
```

## PillarAggregator

Combines several descriptor scores into one pillar score (weighted sum,
minimum, product, or harmonic mean).

```{eval-rst}
.. autoclass:: ascicat.aggregator.PillarAggregator
   :members:
```
