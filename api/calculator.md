# Calculation

{py:class}`~ascicat.calculator.ASCICalculator` is the engine: given a
{py:class}`~ascicat.spec.ReactionConfig` and a DataFrame, it scores each
descriptor, aggregates the per-pillar scores with
{py:data}`~ascicat.aggregator.PillarAggregator`, applies guards, computes the
weighted ASCI composite, and returns a ranked DataFrame.

```{eval-rst}
.. autosummary::

   ascicat.calculator.ASCICalculator
   ascicat.aggregator.weighted_sum
   ascicat.aggregator.geometric_mean
   ascicat.aggregator.min_worst
   ascicat.aggregator.tchebycheff
```

## ASCICalculator

```{eval-rst}
.. autoclass:: ascicat.calculator.ASCICalculator
   :members:
```

## PillarAggregator

Combines several descriptor scores into one pillar score. `PillarAggregator`
is a module-level registry (an instance of the internal class below) that
resolves an aggregator by the name used in a config (`aggregator:
weighted_sum`). Four rules are registered: `weighted_sum`, `geometric_mean`,
`min_worst` and `tchebycheff`.

```{eval-rst}
.. py:data:: ascicat.aggregator.PillarAggregator
   :type: ascicat.aggregator._AggregatorRegistry

   Module-level registry of aggregator functions, also importable as
   ``from ascicat import PillarAggregator``. Use
   ``PillarAggregator.get("geometric_mean")`` to fetch a rule and
   ``PillarAggregator.names()`` to list them.

.. autoclass:: ascicat.aggregator._AggregatorRegistry
   :members: register, get, names
   :undoc-members:
   :no-show-inheritance:
```

### Aggregation rules

```{eval-rst}
.. autofunction:: ascicat.aggregator.weighted_sum
.. autofunction:: ascicat.aggregator.geometric_mean
.. autofunction:: ascicat.aggregator.min_worst
.. autofunction:: ascicat.aggregator.tchebycheff
```
