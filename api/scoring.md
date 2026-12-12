# Scoring functions

Each scoring function takes a NumPy array of raw descriptor values and a
parameter dict, and returns scores in $[0, 1]$. The
{py:data}`~ascicat.scoring_registry.ScoringRegistry` resolves a function from
the string name used in a config (e.g. `scoring: volcano_linear`). Functions
fall into four families:

| Family | Functions | Shape |
|--------|-----------|-------|
| Volcano (Sabatier) | `volcano_linear`, `volcano_gaussian`, `volcano_log` | peak at an optimum |
| Monotone | `lower_is_better_linear`, `lower_is_better_log`, `higher_is_better_linear`, `higher_is_better_log`, `inverse_linear` | rises or falls |
| Threshold | `pourbaix_step`, `sigmoid`, `binned` | soft or stepped cut-off |
| Guard | `binary_guard` | pass/fail with configurable `passes_score` / `fails_score` (hard 0/1 by default) |

## ScoringRegistry

`ScoringRegistry` is a module-level registry (an instance of the internal
class below) that maps the 12 scorer names to their functions.

```{eval-rst}
.. py:data:: ascicat.scoring_registry.ScoringRegistry
   :type: ascicat.scoring_registry._Registry

   Module-level registry of scoring functions, also importable as
   ``from ascicat import ScoringRegistry``. Use
   ``ScoringRegistry.get("volcano_linear")`` to fetch a scorer,
   ``ScoringRegistry.names()`` to list them, and the
   ``@ScoringRegistry.register("name")`` decorator to add one.

.. autoclass:: ascicat.scoring_registry._Registry
   :members: register, get, names
   :undoc-members:
   :no-show-inheritance:
```

## Volcano functions

```{eval-rst}
.. autofunction:: ascicat.scoring_registry.volcano_linear
.. autofunction:: ascicat.scoring_registry.volcano_gaussian
.. autofunction:: ascicat.scoring_registry.volcano_log
```

## Monotone functions

```{eval-rst}
.. autofunction:: ascicat.scoring_registry.lower_is_better_linear
.. autofunction:: ascicat.scoring_registry.lower_is_better_log
.. autofunction:: ascicat.scoring_registry.higher_is_better_linear
.. autofunction:: ascicat.scoring_registry.higher_is_better_log
.. autofunction:: ascicat.scoring_registry.inverse_linear
```

## Threshold functions

```{eval-rst}
.. autofunction:: ascicat.scoring_registry.pourbaix_step
.. autofunction:: ascicat.scoring_registry.sigmoid
.. autofunction:: ascicat.scoring_registry.binned
```

## Guard functions

```{eval-rst}
.. autofunction:: ascicat.scoring_registry.binary_guard
```
