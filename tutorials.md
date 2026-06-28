# Tutorials

Three Jupyter notebooks walk through ASCICat's core functionality with real data.

## Tutorial 1: Quickstart

**Notebook**: [`tutorials/tutorial_01_quickstart.ipynb`](https://github.com/NabKh/ASCICat/blob/main/tutorials/tutorial_01_quickstart.ipynb)

Covers the end-to-end workflow: load a built-in HER config, rank a small dataset, interpret per-pillar scores, and run weight-sensitivity analysis to assess ranking stability.

## Tutorial 2: Descriptor flexibility

**Notebook**: [`tutorials/tutorial_02_descriptor_flexibility.ipynb`](https://github.com/NabKh/ASCICat/blob/main/tutorials/tutorial_02_descriptor_flexibility.ipynb)

Demonstrates how swapping the stability descriptor (surface energy $\gamma$ vs. bulk-Pourbaix $\Delta G_{\text{pbx}}$) on the same dataset reshuffles the ranking. Illustrates the pluggable-descriptor architecture and the scientific consequences of descriptor choice.

## Tutorial 3: Multi-reaction screening

**Notebook**: [`tutorials/tutorial_03_multi_reaction_screening.ipynb`](https://github.com/NabKh/ASCICat/blob/main/tutorials/tutorial_03_multi_reaction_screening.ipynb)

Applies ASCICat to three CO2RR pathways (CO, CH4, C2H4) and OER on metal oxides. Shows how the same framework handles different reactions by changing only the YAML config.
