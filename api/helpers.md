# Helpers

Supporting functions used when building configs or migrating from older
versions.

## Thermodynamic corrections

Turn raw DFT electronic energies into free energies under the computational
hydrogen electrode convention.

```{eval-rst}
.. autofunction:: ascicat.corrections.che_free_energy
.. autofunction:: ascicat.corrections.oxygen_chemical_potential_from_water
```

## Optional descriptors

Ready-made descriptors for selectivity, Faradaic efficiency, and
synthesizability.

```{eval-rst}
.. autofunction:: ascicat.descriptors.selectivity_descriptor
.. autofunction:: ascicat.descriptors.selectivity_margin
.. autofunction:: ascicat.descriptors.faradaic_efficiency_descriptor
.. autofunction:: ascicat.descriptors.synthesizability_descriptor
```

## Legacy config adapter

Wrap a legacy single-descriptor config object (read through its attributes,
so any object with the expected attribute names works; a plain dictionary does
not) into a current `ReactionConfig`.

```{eval-rst}
.. autofunction:: ascicat.legacy.upgrade_legacy_config
```
