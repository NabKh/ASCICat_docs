# Batch & selection

Run many screens from one specification, and pick a diverse shortlist for a
synthesis queue. {py:class}`~ascicat.batch.BatchRunner` executes a list of jobs
described by {py:class}`~ascicat.batch.BatchConfig`;
{py:func}`~ascicat.select.select_batch` chooses a top-$k$ that balances score
against diversity, measured by default in the space of the three pillar scores
(any feature columns can be passed instead).

```{eval-rst}
.. autosummary::

   ascicat.batch.BatchRunner
   ascicat.batch.BatchConfig
   ascicat.batch.run_batch
   ascicat.select.select_batch
```

## BatchRunner

```{eval-rst}
.. autoclass:: ascicat.batch.BatchRunner
   :members:
```

## BatchConfig

```{eval-rst}
.. autoclass:: ascicat.batch.BatchConfig
   :members:
```

## run_batch

```{eval-rst}
.. autofunction:: ascicat.batch.run_batch
```

## select_batch

```{eval-rst}
.. autofunction:: ascicat.select.select_batch
```
