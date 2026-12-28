---
sd_hide_title: true
---

<p align="center">
<img src="_static/logo.png" alt="ASCICat" width="180">
</p>

<h1 align="center" style="margin-top:0.2em">ASCICat</h1>
<p align="center" style="font-size:1.15em; color:#555">
<strong>A</strong>ctivity · <strong>S</strong>tability · <strong>C</strong>ost <strong>I</strong>ntegrated <strong>Cat</strong>alyst discovery
</p>

<p align="center">
<img src="https://img.shields.io/badge/version-1.0.0-3949ab" alt="version">
<img src="https://img.shields.io/badge/python-3.10%20|%203.11%20|%203.12%20|%203.13-blue" alt="python">
<img src="https://img.shields.io/badge/license-MIT-green" alt="license">
<a href="https://github.com/NabKh/ASCICat"><img src="https://img.shields.io/badge/GitHub-NabKh%2FASCICat-181717?logo=github" alt="github"></a>
</p>

---

ASCICat ranks electrocatalyst candidates by combining three pillars — **Activity**, **Stability**, and **Cost** — into a single, weight-explicit composite score. It is **descriptor-agnostic**: the same framework handles DFT adsorption energies, measured exchange-current densities, Pourbaix decomposition energies, and element prices, and it reports *how robust* a ranking is rather than asserting it.

```python
import pandas as pd
from ascicat import ASCICalculator, get_default_config
from ascicat.prices import enrich_dataframe

cfg = get_default_config("HER")
df = pd.DataFrame({"name": ["Pt", "Ni", "Cu"],
                   "dG_H": [-0.09, -0.28, 0.10],          # illustrative values
                   "surface_energy": [2.49, 2.45, 1.79]})
df = enrich_dataframe(df, element_column="name")          # price, HHI, critical flag
ranked = ASCICalculator(cfg).rank(df).sort_values("rank")
```

::::{grid} 1 2 2 3
:gutter: 3
:margin: 4 0 0 0

:::{grid-item-card} {octicon}`rocket` Getting started
:link: getting-started
:link-type: doc
Installation, quickstart, YAML config, CLI, and GUI.
:::

:::{grid-item-card} {octicon}`stack` Three-pillar scoring
:link: concepts/three-pillar-scoring
:link-type: doc
The ASCI formula, four aggregators, guards, and weight selection.
:::

:::{grid-item-card} {octicon}`pulse` Activity descriptors
:link: concepts/activity
:link-type: doc
Adsorption energies, overpotentials, exchange currents, TOF, Tafel.
:::

:::{grid-item-card} {octicon}`shield-check` Stability descriptors
:link: concepts/stability
:link-type: doc
Surface energy, Pourbaix, E_hull, S-number, AST, ECSA, ICP-MS.
:::

:::{grid-item-card} {octicon}`tag` Cost & supply risk
:link: concepts/cost-and-supply
:link-type: doc
Element prices, HHI index, US-2025 and EU-CRM-2023 critical flags.
:::

:::{grid-item-card} {octicon}`graph` Sensitivity analysis
:link: concepts/sensitivity
:link-type: doc
Weight, descriptor-uncertainty, and scoring-range bootstraps.
:::

:::{grid-item-card} {octicon}`beaker` Case studies
:link: case-studies
:link-type: doc
Four reproducible studies on published data: HER, Pourbaix, CO₂RR, OER oxides.
:::

:::{grid-item-card} {octicon}`book` Tutorials
:link: tutorials
:link-type: doc
Three Jupyter notebooks with real datasets.
:::

:::{grid-item-card} {octicon}`code` API reference
:link: api/index
:link-type: doc
Spec, calculator, scoring functions, sensitivity analyzer.
:::

::::

---

## Default reaction configurations

ASCICat ships a default configuration for five reactions across ten pathways, so a screen runs without hand-tuning. The **default** activity descriptor for each is listed below, with the literature cited by its descriptors. Several scoring parameters are ASCICat design choices guided by that literature; each descriptor's `description` and `references` fields say which (inspect them with `ascicat info` or `cfg.activity.descriptors[0].references`).

| Reaction | Pathways | Default activity descriptor | References |
|----------|----------|------------------------------|------------|
| HER   | acid, alkaline       | $\Delta G_{\mathrm{H}}$                         | Nørskov 2004; Nørskov 2005 |
| OER   | acid, alkaline       | $\Delta G_{\mathrm{O}}-\Delta G_{\mathrm{OH}}$ and $\eta_{\mathrm{theo}}$ | Rossmeisl 2005; Man 2011 |
| ORR   | single               | $\Delta G_{\mathrm{OH}}$                        | Nørskov 2004; Stamenkovic 2007; Hansen 2008 |
| CO₂RR | CO, HCOOH, CH₄, C₂   | $\Delta G_{\mathrm{CO}}$ (CO), $\Delta G_{\mathrm{OCHO}}$ (HCOOH), $\Delta G_{\mathrm{CHO}}$ and $\Delta G_{\mathrm{CO}}$ (CH₄), $\Delta E_{\mathrm{CO}}$ and step density (C₂) | design choices (see [Activity descriptors](concepts/activity.md)); $U_{eq}$ from Nitopi 2019 |
| NRR   | single               | $\lvert U_{\mathrm{L}}-U_{\mathrm{eq}}\rvert$   | Skúlason 2012 |

:::{note} The descriptor is your choice, not a fixed quantity
The column above lists what each reaction *defaults* to: adsorption energies mapped through a Sabatier volcano (`volcano_linear`), combined with a second descriptor by `geometric_mean` for OER, CO₂RR-CH₄ and CO₂RR-C₂; NRR instead penalises the limiting-potential distance (`lower_is_better_linear`). The activity pillar accepts any quantity you name in the config: a computed energy ($\Delta E_{\mathrm{ads}}$, $\Delta G$, theoretical overpotential $\eta$) or a measured one (exchange current density $j_0$, turnover frequency, Tafel slope, $\eta_{10}$). Swap the descriptor and its scoring function; the defaults only set a documented starting point. See [Activity descriptors](concepts/activity.md).
:::

---

## How to cite

```{code-block} bibtex
@software{Khossossi_ASCICat,
  author  = {Khossossi, Nabil},
  title   = {{ASCICat: Activity-Stability-Cost Integrated Catalyst Discovery}},
  year    = {2026},
  url     = {https://github.com/NabKh/ASCICat},
  version = {1.0.0}
}
```

```{toctree}
:hidden:
:caption: Guide

getting-started
case-studies
tutorials
```

```{toctree}
:hidden:
:caption: Concepts

concepts/three-pillar-scoring
concepts/activity
concepts/stability
concepts/cost-and-supply
concepts/scoring-functions
concepts/corrections
concepts/sensitivity
concepts/multi-objective-analysis
concepts/batch-selection
```

```{toctree}
:hidden:
:caption: API reference

api/index
```

```{toctree}
:hidden:
:caption: Project

glossary
changelog
contributing
```
