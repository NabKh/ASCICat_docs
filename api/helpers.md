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

Upgrade a pre-1.0 config dictionary to the current schema.

```{eval-rst}
.. autofunction:: ascicat.legacy.upgrade_legacy_config
```
