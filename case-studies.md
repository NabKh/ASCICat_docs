# Case studies

Four case studies demonstrate ASCICat on real published datasets across different reactions, material classes, and stability descriptors. Each case study includes data (CSV), configuration (YAML), and a Python builder script for reproducibility.

## CS1: HER with surface-energy stability

**Reaction**: HER acidic | **Candidates**: 361 bimetallic surfaces | **Source**: Oguz et al. (2025)

Baseline three-pillar ranking on DFT bimetallics. Activity scored via ΔE_H volcano ($x^* = -0.27$ eV, $\sigma = 0.15$ eV), stability via surface energy $\gamma$ (inverse linear on $[0.1, 5.0]$ J/m²), cost via composition-weighted USGS price (log-normalised).

**Top-1**: Fe2Sb4 (ASCI = 0.866), a non-obvious, PGM-free candidate. Pt scores only 0.58 due to cost penalty.

## CS2: HER with Pourbaix stability (descriptor flexibility)

**Reaction**: HER acidic | **Candidates**: 361 (same as CS1) | **Source**: Oguz et al. (2025) for activity and cost; Pourbaix decomposition energies computed for this work using Materials Project data (Persson et al. 2012)

Same base dataset as CS1 (activity and cost descriptors from Oguz et al. 2025), but stability swapped from $\gamma$ to bulk-Pourbaix decomposition energy. The Pourbaix values were computed separately for this study and are not part of the Oguz et al. dataset. Worst-case across $U \in [-0.5, 0]$ V via `min_worst` aggregation. The ranking shifts: Sb-rich PGM-free phases demote (aqueous-unstable), while Cu3Pt rises to top-1 (ASCI = 0.751).

This demonstrates that the ranking is genuinely responsive to descriptor choice, not a trivial rescaling.

## CS3: CO2RR three pathways (reaction tunability)

**Reaction**: CO2RR (CO, CH4, C2H4) | **Candidates**: ~55k per pathway | **Source**: OCx24 (Shuaibi et al. 2024)

Three CO2RR pathways ranked with pathway-specific Sabatier optima:

| Pathway | Descriptor | Volcano apex ($x^*$) | Top-1 | ASCI |
|---------|-----------|---------------------|-------|------|
| CO (2e-) | $\Delta G_{\text{CO}}$ | $-0.60$ eV | CdCu | 0.904 |
| CH4 (8e-) | $\Delta G_{\text{CHO}}$ | $-0.48$ eV | CdCu | 0.902 |
| C2H4 (12e-) | $\Delta E_{\text{CO}}$ | $+0.65$ eV | CuZn | 0.910 |

The same framework, different configs: only the volcano apex and equilibrium potential change.

## CS4: OER on metal oxides (new reaction + material class)

**Reaction**: OER acidic | **Candidates**: 190 metal oxides | **Source**: Tran et al. *Nanoscale* 16, 17090 (2024)

Demonstrates ASCICat on a different reaction (OER) and material class (oxides instead of metallic alloys). Activity scored via OER overpotential η (lower is better), stability via bulk Pourbaix $E_{\text{PBX}}$, cost via composition-weighted price.

**Top-1**: PbO2 (ASCI = 0.879), a known industrial OER anode material, validating the framework against established electrochemistry.

## Running case studies

### GUI

```bash
ascicat gui
# Tab 1: load CSV and load YAML config
# Tab 2: Calculate ASCI
# Tabs 3-5: table, plots, sensitivity
```

### Python

```python
from ascicat import ASCICalculator, ReactionConfig
import pandas as pd, yaml

with open("case_studies/cs1_her_surface_energy/cs1_her_gamma.yaml") as f:
    cfg = ReactionConfig.from_dict(yaml.safe_load(f))

df = pd.read_csv("case_studies/cs1_her_surface_energy/data/her_dataset.csv")
ranked = ASCICalculator(cfg).rank(df)
```

## Data availability

| CS | Source | Notes |
|----|--------|-------|
| CS1 | Oguz et al. (2025) | Published dataset used as-is |
| CS2 | Oguz et al. (2025) + Materials Project | Activity and cost from Oguz et al.; Pourbaix decomposition energies computed for this work |
| CS3 | OCx24, Shuaibi et al. (2024), arXiv:2411.11783 | CC-BY-4.0 |
| CS4 | Tran et al. *Nanoscale* 16, 17090 (2024) + University of Houston Dataverse | CC-BY-4.0 |
