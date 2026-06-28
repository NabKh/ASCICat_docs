# Configuration schema

A screen is fully described by three immutable dataclasses. A
{py:class}`~ascicat.spec.ReactionConfig` holds three
{py:class}`~ascicat.spec.PillarSpec` objects (activity, stability, cost), and
each pillar holds one or more {py:class}`~ascicat.spec.DescriptorSpec` entries.
All three serialise to and from YAML without loss.

```{eval-rst}
.. autosummary::

   ascicat.spec.DescriptorSpec
   ascicat.spec.PillarSpec
   ascicat.spec.ReactionConfig
   ascicat.reactions.get_default_config
   ascicat.reactions.list_reactions
```

## DescriptorSpec

One scored column — its name, units, scoring function, and parameters.

```{eval-rst}
.. autoclass:: ascicat.spec.DescriptorSpec
   :members:
```

## PillarSpec

One pillar — its descriptors, how they aggregate, and any guards.

```{eval-rst}
.. autoclass:: ascicat.spec.PillarSpec
   :members:
```

## ReactionConfig

A complete screen: the three pillars plus default weights and metadata.

```{eval-rst}
.. autoclass:: ascicat.spec.ReactionConfig
   :members:
```

## Loading built-in defaults

```{eval-rst}
.. autofunction:: ascicat.reactions.get_default_config

.. autofunction:: ascicat.reactions.list_reactions
```
