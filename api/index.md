# API reference

The public API is what `from ascicat import ...` exposes. It falls into six
groups, summarised below; each links to a page with full signatures and
parameter descriptions.

```{toctree}
:hidden:

spec
scoring
calculator
sensitivity
analyze
batch
helpers
```

## Configuration schema

How a reaction, its three pillars, and their descriptors are declared. Every
config round-trips losslessly through YAML. → [Details](spec.md)

```{eval-rst}
.. autosummary::

   ascicat.spec.DescriptorSpec
   ascicat.spec.PillarSpec
   ascicat.spec.ReactionConfig
   ascicat.reactions.get_default_config
   ascicat.reactions.list_reactions
```

## Scoring

Functions that map a raw descriptor value to a score in $[0, 1]$, and the
registry that resolves them by name. → [Details](scoring.md)

```{eval-rst}
.. autosummary::

   ascicat.scoring_registry.ScoringRegistry
```

## Calculation

The engine that scores descriptors, aggregates pillars, applies guards, and
returns a ranked table. → [Details](calculator.md)

```{eval-rst}
.. autosummary::

   ascicat.calculator.ASCICalculator
   ascicat.aggregator.PillarAggregator
```

## Uncertainty

Bootstrap a ranking under weight, descriptor, and scoring-range uncertainty to
report rank-confidence bands and top-$k$ probabilities. → [Details](sensitivity.md)

```{eval-rst}
.. autosummary::

   ascicat.sensitivity.SensitivityAnalyzer
```

## Analysis

Post-ranking diagnostics: Pareto fronts, hypervolume, and data-driven weight
schemes. → [Details](analyze.md)

```{eval-rst}
.. autosummary::

   ascicat.analyze.ResultsAnalyzer
   ascicat.analyze.pareto_optimal_mask
   ascicat.analyze.hypervolume
   ascicat.analyze.crowding_distance
   ascicat.analyze.entropy_weights
   ascicat.analyze.critic_weights
```

## Batch & selection

Run many jobs from one specification, and select a diverse top-$k$ for a
synthesis queue. → [Details](batch.md)

```{eval-rst}
.. autosummary::

   ascicat.batch.BatchRunner
   ascicat.batch.BatchConfig
   ascicat.batch.run_batch
   ascicat.select.select_batch
```

## Helpers

Thermodynamic corrections, optional descriptors, and the legacy-config adapter.
→ [Details](helpers.md)

```{eval-rst}
.. autosummary::

   ascicat.corrections.che_free_energy
   ascicat.descriptors.selectivity_descriptor
   ascicat.legacy.upgrade_legacy_config
```
