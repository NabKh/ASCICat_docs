# Prices and supply risk

The `ascicat.prices` subpackage holds the bundled data tables (element prices,
country production shares, critical-mineral flags) and the functions that
aggregate them from elements to materials. See
[Cost and supply risk](../concepts/cost-and-supply.md) for the rules and
sources.

```{eval-rst}
.. autosummary::

   ascicat.prices.prices.enrich_dataframe
   ascicat.prices.composition.parse_composition
   ascicat.prices.composition.composition_price
   ascicat.prices.composition.composition_hhi
   ascicat.prices.composition.composition_critical
   ascicat.prices.hhi.hhi
   ascicat.prices.hhi.hhi_from_shares
   ascicat.prices.prices.get_price
```

## Dataframe enrichment

```{eval-rst}
.. autofunction:: ascicat.prices.prices.enrich_dataframe
```

## Composition-level aggregation

```{eval-rst}
.. automodule:: ascicat.prices.composition
   :no-members:

.. autofunction:: ascicat.prices.composition.parse_composition
.. autofunction:: ascicat.prices.composition.composition_price
.. autofunction:: ascicat.prices.composition.composition_hhi
.. autofunction:: ascicat.prices.composition.composition_critical
.. autofunction:: ascicat.prices.composition.mass_fractions
.. autofunction:: ascicat.prices.composition.atomic_fractions
```

## Supply concentration (HHI)

```{eval-rst}
.. autofunction:: ascicat.prices.hhi.hhi
.. autofunction:: ascicat.prices.hhi.hhi_from_shares
.. autofunction:: ascicat.prices.hhi.hhi_table
```

## Table lookups

```{eval-rst}
.. autofunction:: ascicat.prices.prices.get_price
.. autofunction:: ascicat.prices.prices.get_price_table
.. autofunction:: ascicat.prices.prices.get_snapshot_year
.. autofunction:: ascicat.prices.prices.is_us_critical
.. autofunction:: ascicat.prices.prices.is_eu_crm
.. autofunction:: ascicat.prices.prices.get_critical_table
.. autofunction:: ascicat.prices.prices.known_elements
```
