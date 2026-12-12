# Activity descriptors

The activity pillar quantifies how effectively a catalyst drives the target electrochemical reaction. ASCICat supports both DFT-computed (theoretical) and experimentally measured activity descriptors. The choice depends on the available data and the screening stage.

## Theoretical activity descriptors

### DFT adsorption energy ($\Delta E$)

The raw electronic adsorption energy from DFT, without thermodynamic corrections:

$$
\Delta E_H = E_{\text{slab+H}} - E_{\text{slab}} - \tfrac{1}{2} E_{H_2}
$$

This is the quantity directly available from any DFT slab calculation. The Sabatier volcano applies: catalysts with intermediate binding are most active.

**Scoring**: `volcano_linear` or `volcano_gaussian`.

```yaml
activity:
  name: activity
  descriptors:
    - name: DFT_ads_E
      scoring: volcano_linear
      params:
        x_star: -0.27   # apex on the Delta E_H scale (RPBE data of CS1)
        sigma: 0.15     # eV, design choice
```

:::{warning} ΔE vs ΔG: the apex shifts
The Sabatier apex depends on the energy convention:

- $\Delta G_H$: free-energy-corrected (see below). Apex at $x^* \approx 0.0$ eV (Nørskov et al. 2005).
- $\Delta E_H$: electronic energy only. With the standard correction $\Delta G_H \approx \Delta E_H + 0.24$ eV (Nørskov et al. 2005), $\Delta G_H = 0$ corresponds to $\Delta E_H \approx -0.24$ eV. Case study CS1 uses $x^* = -0.27$ eV on $\Delta E_H$ (VASP RPBE data of Oguz et al. 2025), i.e. $\Delta G_H \approx -0.03$ eV, as adopted by Tran and Ulissi (2018) and Oguz et al. (2025).

Always match `x_star` in your config to the convention used in your dataset. Using the wrong apex will systematically misrank candidates.
:::

### Gibbs free energy of adsorption ($\Delta G$)

The thermodynamically corrected adsorption energy, applying zero-point energy (ZPE) and entropy corrections to $\Delta E$:

$$
\Delta G_H = \Delta E_H + \Delta E_{\text{ZPE}} - T\Delta S_H
$$

For hydrogen on transition metal surfaces, $\Delta E_{\text{ZPE}} \approx +0.04$ eV and $T\Delta S_H \approx -0.20$ eV at 298 K (loss of the gas-phase entropy of $\frac{1}{2}$H$_2$), so $\Delta G_H \approx \Delta E_H + 0.24$ eV (Nørskov et al. 2005). The thermoneutral optimum $\Delta G_H = 0$ therefore sits at $\Delta E_H \approx -0.24$ eV.

The computational hydrogen electrode (CHE) framework (Nørskov et al. 2004) uses $\Delta G_H$ as the universal HER activity descriptor. A catalyst with $\Delta G_H = 0$ eV (thermoneutral) sits at the volcano apex.

**Scoring**: `volcano_linear` or `volcano_gaussian`.

```yaml
activity:
  name: activity
  descriptors:
    - name: dG_H
      scoring: volcano_linear
      params:
        x_star: 0.0    # thermoneutral Sabatier apex
        sigma: 0.15    # eV, design choice (half-width of the HER window of Oguz et al. 2025)
```

This is the descriptor used in the built-in HER config (`volcano_linear`, $x^* = 0$, $\sigma = 0.15$ eV).

### Multi-step free energies (OER, ORR, CO2RR)

For multi-electron reactions, the activity descriptor is derived from the free energies of multiple adsorbed intermediates. The universal scaling relations (Rossmeisl et al. 2005, Man et al. 2011) reduce these to one or two independent variables.

**OER**: The volcano descriptor is $\Delta G_O - \Delta G_{OH}$ with $x^* = 1.6$ eV and $\sigma = 0.4$ eV, combined with the theoretical overpotential $\eta_{\text{theo}}$ (below) by `geometric_mean` (weights 0.5/0.5) in both OER configs. The universal scaling between OER intermediates, $\Delta G_{OOH} \approx \Delta G_{OH} + 3.2$ eV, imposes a minimum theoretical overpotential of about 0.37 V (Man et al. 2011).

**ORR**: The descriptor is $\Delta G_{OH}$ with $x^* = 0.92$ eV and $\sigma = 0.20$ eV (design choice). Pt(111) sits at $\Delta G_{OH} \approx 0.82$ eV and binds OH about 0.1 eV too strongly (Nørskov et al. 2004; Stamenkovic et al. 2007), so the apex is placed at the slightly weaker-binding value. Pt-Ni and Pt-Co alloys shift toward the apex.

**CO2RR**: Each product pathway has its own built-in config. All apexes and widths below are approximate starting values (design choices) guided by the trends in the cited work, not values taken from a table in those papers; match them to the energy convention of your data and check them with the sensitivity tools:

| Pathway | Activity descriptor(s) | Scoring | $x^*$ (eV) | $\sigma$ (eV) | Aggregation | References |
|---------|------------------------|---------|------------|----------------|-------------|------------|
| CO (2e$^-$) | $\Delta G_{\text{CO}}$ | `volcano_linear` | $-0.4$ | 0.3 | single | Peterson and Nørskov 2012; Hansen et al. 2013 |
| HCOOH (2e$^-$) | $\Delta G_{\text{OCHO}}$ | `volcano_linear` | $-0.4$ | 0.2 | single | Hansen et al. 2013; Peterson and Nørskov 2012 |
| CH4 (8e$^-$) | $\Delta G_{\text{CHO}}$; $\Delta G_{\text{CO}}$ | `volcano_linear` both | $-0.48$; $-0.6$ | 0.15; 0.3 | `geometric_mean` (0.6, 0.4) | Peterson et al. 2010; Peterson and Nørskov 2012 |
| C2 (12e$^-$) | $\Delta E_{\text{CO}}$; step density | `volcano_linear`; `higher_is_better_linear` on $[0, 0.5]$ | $-0.6$ | 0.25 | `geometric_mean` (0.6, 0.4) | Peterson and Nørskov 2012; Nitopi et al. 2019 |

The CO-product apex lies on the weaker-binding side of the CH4/C2 CO-binding optimum, because deeper reduction needs CO to stay bound.

Case study CS3 does not use these built-ins. It scores the electronic adsorption energy $\Delta E$ of \*CO, \*CHO and \*COCOH from OCx24 (VASP, RPBE) with its own apexes: $-0.67$ eV for \*CO (the CO-evolution optimum of Liu et al. 2017, as used by Tran and Ulissi 2018), and $-0.22$ eV for \*CHO and $-0.42$ eV for \*COCOH (the median over the facets of fcc Cu, mp-30, in OCx24, a design rule), all with $\sigma = 0.15$ eV. See [Case studies](../case-studies.md).

:::{note} CO2RR selectivity
The principal selectivity branch at low overpotential is CO vs HCOOH: catalysts that bind \*COOH (through carbon) preferentially produce CO; those that bind \*OCHO (through oxygen) preferentially produce HCOOH (Hansen et al. 2013; Feaster et al. 2017). Users with both columns can score the difference with `selectivity_descriptor` (below) or add a `binary_guard` on it as a selectivity filter.
:::

### Theoretical overpotential ($\eta_{\text{theo}}$)

The minimum voltage above the equilibrium potential at which all elementary steps become thermodynamically downhill:

$$
\eta_{\text{theo}} = \frac{\max_i(\Delta G_i)}{e} - E^0
$$

where $\Delta G_i$ are the free energy changes of each elementary step and $E^0$ is the equilibrium potential (1.23 V for OER). Lower $\eta_{\text{theo}}$ means higher intrinsic activity.

For OER, the scaling-relation floor is $\eta_{\text{theo}} \geq 0.37$ V (Man et al. 2011).

**Scoring**: `lower_is_better_linear` on $[0.37, 1.0]$ V (OER) or dataset-appropriate range.

The built-in OER acid and alkaline configs combine the volcano descriptor and $\eta_{\text{theo}}$ via `geometric_mean`, so a candidate must score well on both.

### Limiting potential ($U_L$)

The most negative (or least positive) potential at which all elementary steps are exergonic:

$$
U_L = -\frac{\max_i(\Delta G_i)}{e}
$$

For **NRR**, the built-in config scores activity via $|U_L - U_{eq}|$ where $U_{eq} = +0.092$ V vs RHE (N$_2$ + 6H$^+$ + 6e$^-$ $\to$ 2NH$_3$), read from a column `abs_U_L_minus_U_eq`. This is scored with `lower_is_better_linear` on $[0.0, 1.5]$ V: a catalyst with $U_L$ close to $U_{eq}$ requires the least overpotential. The activity pillar also carries a soft HER-suppression guard on `dG_H_minus_dG_N2H` (passes when $\Delta G_H - \Delta G_{N_2H} \geq 0$; a failing row keeps 0.2 of its activity score), because any practical NRR catalyst must suppress the competing hydrogen evolution (Skúlason et al. 2012; Suryanto et al. 2019).

### d-band centre ($\varepsilon_d$)

The first moment of the projected d-band density of states relative to the Fermi level (Hammer and Nørskov 1995). Correlates with adsorption strength across transition metals: higher (less negative) $\varepsilon_d$ means stronger binding.

**Scoring**: `volcano_gaussian` or `volcano_linear` when a Sabatier optimum for $\varepsilon_d$ is known for the specific reaction and surface.

### Generalised coordination number (GCN)

The GCN accounts for the local geometric environment of the active site by weighting each neighbour's conventional coordination (Calle-Vallejo et al. *Science* 2015). Its optimum depends on the reaction, the metal and the site.

**Scoring**: `volcano_gaussian` with the reaction-specific GCN optimum.

## Experimental activity descriptors

### Exchange current density ($j_0$)

The exchange current density in A/cm$^2$ quantifies the rate of the forward and reverse reactions at equilibrium. Extracted from Tafel analysis or impedance spectroscopy. Higher $j_0$ means faster kinetics.

Spans orders of magnitude: ~$10^{-3}$ A/cm$^2$ for Pt in HER down to ~$10^{-12}$ A/cm$^2$ for Au.

**Scoring**: `higher_is_better_log` on $[10^{-12}, 10^{-1}]$ A/cm$^2$.

```yaml
activity:
  name: activity
  descriptors:
    - name: j0_A_cm2
      scoring: higher_is_better_log
      params:
        x_min: 1.0e-12
        x_max: 0.1
```

### Turnover frequency (TOF)

Number of reaction events per active site per second, measured via rotating disk electrode (RDE) or scanning electrochemical cell microscopy (SECCM). Typical range: $10^{-3}$ to $10^3$ s$^{-1}$.

**Scoring**: `higher_is_better_log`.

### Overpotential at 10 mA/cm$^2$ ($\eta_{10}$)

Standard benchmarking metric for OER and HER electrocatalysts (McCrory et al. *JACS* 2015). The voltage above the equilibrium potential needed to reach a geometric current density of 10 mA/cm$^2$. Lower = more active.

**Scoring**: `lower_is_better_linear` on the dataset range.

### Tafel slope

The slope of the $\eta$ vs. $\log(j)$ plot, in mV/decade. Lower Tafel slope indicates faster electrode kinetics. For HER, mechanistic interpretation: 30 mV/dec (Volmer-Tafel mechanism), 40 mV/dec (Volmer-Heyrovsky), 120 mV/dec (Volmer-limited).

**Scoring**: `lower_is_better_linear` on $[25, 200]$ mV/dec.

### Mass activity and specific activity

- **Mass activity** (A/mg): current normalised by catalyst loading. Relevant for PGM catalysts where material cost dominates (e.g. Pt/C for ORR in fuel cells).
- **Specific activity** (mA/cm$^2_{\text{ECSA}}$): current normalised by electrochemically active surface area. Intrinsic measure independent of nanoparticle morphology.

**Scoring**: `higher_is_better_log` for both.

### Faradaic efficiency (FE)

The fraction of charge transferred that produces the desired product. Critical for CO2RR where competing HER reduces selectivity. FE = 1.0 means 100% selectivity.

**Scoring**: `higher_is_better_linear` on $[0, 1]$.

:::{warning} Multi-product reactions
For CO2RR, Faradaic efficiency is pathway-specific. A catalyst with 90% FE for CO may have 2% FE for CH4. Always score FE for the target product of your screening study.
:::

### Onset potential

The potential at which the current density exceeds a defined threshold (e.g. 0.5 mA/cm$^2$). Convention depends on the reaction: for HER, more negative onset = less active; for ORR, more positive onset = more active.

**Scoring**: `sigmoid` with direction matching the reaction convention. The sigmoid's soft threshold avoids a hard cut-off at the measurement noise floor.

## Selectivity

For multi-product reactions the most active catalyst is not useful if it makes the wrong product. ASCICat provides two ready-made builders for scoring selectivity, one theoretical and one experimental.

The theoretical route scores a *selectivity margin* — the energetic preference for the target branch over a competitor (for CO$_2$RR, COOH\* binding favours CO while OCHO\* favours HCOOH, Hansen et al. 2013). `selectivity_margin` computes the margin column; `selectivity_descriptor` scores it with a logistic soft threshold so a positive margin scores toward 1 without a hard cliff at the DFT-uncertain zero crossing:

```python
import pandas as pd
from ascicat import selectivity_margin, selectivity_descriptor

df = pd.DataFrame({"dG_OCHO": [-0.2, 0.3], "dG_COOH": [0.1, -0.1]})   # illustrative values, eV
df = selectivity_margin(df, target_col="dG_OCHO", competitor_col="dG_COOH")
# selectivity_margin = dG_COOH - dG_OCHO; positive favours the target (HCOOH)
d = selectivity_descriptor(midpoint=0.0, width=0.2)   # scores 'selectivity_margin' with a sigmoid
```

The experimental route scores measured Faradaic efficiency for the target product directly:

```python
from ascicat import faradaic_efficiency_descriptor

d = faradaic_efficiency_descriptor(column="FE_CH4")   # higher is better, [0, 1]
```

Add either as an extra activity descriptor (combine with the volcano via `geometric_mean`, so a candidate must be both active and selective), or as a `binary_guard` for a hard selectivity cut.

## Combining theoretical and experimental descriptors

When both theoretical and experimental data are available, ASCICat can combine them in the activity pillar:

```yaml
activity:
  name: activity
  descriptors:
    - name: dG_H
      scoring: volcano_linear
      params: {x_star: 0.0, sigma: 0.15}
    - name: j0_exp
      scoring: higher_is_better_log
      params: {x_min: 1.0e-12, x_max: 0.1}
  aggregator: geometric_mean
  aggregator_weights: [0.5, 0.5]
```

The `geometric_mean` aggregator ensures that a catalyst must perform well on both descriptors: a zero score on either drives the pillar to zero.

## Summary table

| Descriptor | Type | Scoring | Typical $x^*$ or range | Key reference |
|-----------|------|---------|----------------------|--------------|
| $\Delta E_H$ (electronic) | Theoretical | `volcano_linear` | $x^* = -0.27$ eV (RPBE data, CS1) | Nørskov et al. 2005; Tran and Ulissi 2018; Oguz et al. 2025 |
| $\Delta G_H$ (free energy) | Theoretical | `volcano_linear` | $x^* = 0.0$ eV | Nørskov et al. 2005 |
| $\Delta G_O - \Delta G_{OH}$ | Theoretical | `volcano_linear` | $x^* = 1.6$ eV, $\sigma = 0.4$ | Man et al. 2011 |
| $\Delta G_{OH}$ (ORR) | Theoretical | `volcano_linear` | $x^* = 0.92$ eV | Nørskov et al. 2004 |
| $\eta_{\text{theo}}$ | Theoretical | `lower_is_better_linear` | $[0.37, 1.0]$ V (OER) | Man et al. 2011 |
| $\lvert U_L - U_{eq}\rvert$ (NRR) | Theoretical | `lower_is_better_linear` | $[0.0, 1.5]$ V | Skúlason et al. 2012 |
| $\varepsilon_d$ | Theoretical | `volcano_gaussian` | reaction-specific | Hammer and Nørskov 1995 |
| GCN | Theoretical | `volcano_gaussian` | site-specific | Calle-Vallejo et al. 2015 |
| $j_0$ | Experimental | `higher_is_better_log` | $[10^{-12}, 10^{-1}]$ A/cm$^2$ | - |
| TOF | Experimental | `higher_is_better_log` | $[10^{-3}, 10^{3}]$ s$^{-1}$ | - |
| $\eta_{10}$ | Experimental | `lower_is_better_linear` | dataset-specific | McCrory et al. 2015 |
| Tafel slope | Experimental | `lower_is_better_linear` | $[25, 200]$ mV/dec | - |
| Mass activity | Experimental | `higher_is_better_log` | $[10^{-3}, 10^{2}]$ A/mg | - |
| FE | Experimental | `higher_is_better_linear` | $[0, 1]$ | - |
