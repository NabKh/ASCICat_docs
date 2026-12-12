# Tutorials

Three Jupyter notebooks in the `tutorials/` folder of the package repository walk through ASCICat's core functionality. Tutorials 2 and 3 use the case-study data; run them from the `tutorials/` folder of a clone so that the relative paths resolve.

## Tutorial 1: Quickstart

**Notebook**: [`tutorials/tutorial_01_quickstart.ipynb`](https://github.com/NabKh/ASCICat/blob/master/tutorials/tutorial_01_quickstart.ipynb)

Covers the end-to-end workflow: load the built-in HER config, fill price, HHI and critical-mineral columns with `enrich_dataframe`, rank a small illustrative dataset, interpret per-pillar scores, compare weight scenarios, run the weight bootstrap with a top-k selection probability, and round-trip the config through YAML.

## Tutorial 2: Descriptor flexibility

**Notebook**: [`tutorials/tutorial_02_descriptor_flexibility.ipynb`](https://github.com/NabKh/ASCICat/blob/master/tutorials/tutorial_02_descriptor_flexibility.ipynb)

Ranks the 361 HER surfaces of case studies CS1 and CS2 twice, with surface energy $\gamma$ and with worst-case bulk-Pourbaix $\Delta G_{\text{pbx}}$ as the stability descriptor, and shows how the shortlist changes. Ends by building a custom configuration from Python objects.

## Tutorial 3: Multi-reaction screening

**Notebook**: [`tutorials/tutorial_03_multi_reaction_screening.ipynb`](https://github.com/NabKh/ASCICat/blob/master/tutorials/tutorial_03_multi_reaction_screening.ipynb)

Applies ASCICat to two reactions: CO2RR on about 56,000 OCx24 surfaces with three intermediates (\*CO, \*CHO, \*COCOH; case study CS3), and OER on 190 oxide catalysts (case study CS4), including a weight bootstrap on the OER ranking. Shows how the same framework handles different reactions by changing only the YAML config.
