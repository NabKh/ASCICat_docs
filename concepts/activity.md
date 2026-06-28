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
  descriptors:
    - name: DFT_ads_E
      scoring: volcano_linear
      params:
        x_star: -0.27   # Sabatier apex for Delta E convention (BEEF-vdW)
        sigma: 0.15      # eV
```

:::{warning} ΔE vs ΔG: the apex shifts
The Sabatier apex depends on the energy convention:

- $\Delta E_H$: electronic energy only. Apex at $x^* \approx -0.27$ eV (BEEF-vdW, Oguz et al. 2025).
- $\Delta G_H$: free-energy-corrected (see below). Apex at $x^* \approx 0.0$ eV (Norskov et al. 2005).

Always match `x_star` in your config to the convention used in your dataset. Using the wrong apex will systematically misrank candidates.
:::

### Gibbs free energy of adsorption ($\Delta G$)

The thermodynamically corrected adsorption energy, applying zero-point energy (ZPE) and entropy corrections to $\Delta E$:

$$
\Delta G_H = \Delta E_H + \Delta E_{\text{ZPE}} - T\Delta S_H
$$

For hydrogen on transition metal surfaces, $\Delta E_{\text{ZPE}} \approx +0.04$ eV (dominated by frustrated H-surface vibrations) and $T\Delta S_H \approx -0.20$ eV at 298 K (loss of gas-phase translational entropy of $\frac{1}{2}$H$_2$). These corrections shift the Sabatier optimum from $\Delta E_H \approx -0.27$ eV to $\Delta G_H \approx 0$ eV.

The computational hydrogen electrode (CHE) framework (Norskov et al. 2004) uses $\Delta G_H$ as the universal HER activity descriptor. A catalyst with $\Delta G_H = 0$ eV (thermoneutral) sits at the volcano apex.

**Scoring**: `volcano_linear` or `volcano_gaussian`.

```yaml
activity:
  descriptors:
    - name: dG_H
      scoring: volcano_gaussian
      params:
        x_star: 0.0    # thermoneutral Sabatier apex
        sigma: 0.15     # eV, per Norskov 2005
```

This is the descriptor used in the built-in HER config.

### Multi-step free energies (OER, ORR, CO2RR)

For multi-electron reactions, the activity descriptor is derived from the free energies of multiple adsorbed intermediates. The universal scaling relations (Man et al. 2011, Rossmeisl et al. 2007) reduce these to one or two independent variables.

**OER**: The descriptor is $\Delta G_O - \Delta G_{OH}$ with $x^* = 1.6$ eV and $\sigma = 0.4$ eV. This reflects the universal scaling between OER intermediates: $\Delta G_{OOH} = \Delta G_{OH} + 3.2 \pm 0.2$ eV, which imposes a minimum theoretical overpotential of ~0.37 V.

**ORR**: The descriptor is $\Delta G_{OH}$ with $x^* = 0.92$ eV and $\sigma = 0.20$ eV. Pt(111) sits at $\Delta G_{OH} \approx 0.82$ eV, i.e. ~0.10 eV too strong (Stamenkovic et al. 2007). Pt-Ni and Pt-Co alloys shift toward the apex.

**CO2RR**: Each product pathway has a distinct Sabatier optimum, determined by the rate-limiting elementary step:

| Pathway | Rate-limiting step | Descriptor | $x^*$ (eV) | $\sigma$ (eV) | Reference |
|---------|-------------------|-----------|------------|--------------|-----------|
| CO (2e$^-$) | CO desorption | $\Delta G_{\text{CO}}$ | $-0.60$ | 0.30 | Peterson and Norskov 2012 |
| CH4 (8e$^-$) | CHO* formation | $\Delta G_{\text{CHO}}$ | $-0.48$ | 0.15 | Peterson and Norskov 2012 |
| C2H4 (12e$^-$) | C-C coupling | $\Delta E_{\text{CO}}$ | $+0.65$ | 0.25 | Peterson and Norskov 2012, Nitopi et al. 2019 |

:::{note} CO2RR selectivity
The principal selectivity branch at low overpotential is CO vs HCOOH: catalysts that bind COOH* preferentially produce CO; those that bind OCHO* preferentially produce HCOOH (Hansen et al. 2013). Users with both columns can add a `binary_guard` on the binding energy difference as a selectivity filter.
:::

### Theoretical overpotential ($\eta_{\text{theo}}$)

The minimum voltage above the equilibrium potential at which all elementary steps become thermodynamically downhill:

$$
\eta_{\text{theo}} = \frac{\max_i(\Delta G_i)}{e} - E^0
$$

where $\Delta G_i$ are the free energy changes of each elementary step and $E^0$ is the equilibrium potential (1.23 V for OER). Lower $\eta_{\text{theo}}$ means higher intrinsic activity.

For OER, the scaling-relation floor is $\eta_{\text{theo}} \geq 0.37$ V (Man et al. 2011).

**Scoring**: `lower_is_better_linear` on $[0.37, 1.0]$ V (OER) or dataset-appropriate range.

The built-in OER acid config combines the volcano descriptor and $\eta_{\text{theo}}$ via `geometric_mean`, so a candidate must score well on both.

### Limiting potential ($U_L$)

The most negative (or least positive) potential at which all elementary steps are exergonic:

$$
U_L = -\frac{\max_i(\Delta G_i)}{e}
$$

For **NRR**, the built-in config scores activity via $|U_L - U_{eq}|$ where $U_{eq} = +0.092$ V vs RHE (N$_2$ + 6H$^+$ + 6e$^-$ $\to$ 2NH$_3$). This is scored with `lower_is_better_linear` on $[0.0, 1.5]$ V: a catalyst with $U_L$ close to $U_{eq}$ requires the least overpotential. The config also includes an HER-suppression guard ($\Delta G_H - \Delta G_{N_2H} \geq 0$), because any practical NRR catalyst must suppress the competing hydrogen evolution.

### d-band centre ($\varepsilon_d$)

The first moment of the projected d-band density of states relative to the Fermi level (Hammer and Norskov 1995). Correlates with adsorption strength across transition metals: higher (less negative) $\varepsilon_d$ means stronger binding.

**Scoring**: `volcano_gaussian` or `volcano_linear` when a Sabatier optimum for $\varepsilon_d$ is known for the specific reaction and surface.

### Generalised coordination number (GCN)

The GCN accounts for the local geometric environment of the active site by weighting each neighbour's conventional coordination (Calle-Vallejo et al. *Science* 2015). For HER on Pt, GCN $\approx$ 7.5 gives optimal $\Delta G_H$.

**Scoring**: `volcano_gaussian` with the reaction-specific GCN optimum.

## Experimental activity descriptors

### Exchange current density ($j_0$)

The exchange current density in A/cm$^2$ quantifies the rate of the forward and reverse reactions at equilibrium. Extracted from Tafel analysis or impedance spectroscopy. Higher $j_0$ means faster kinetics.

Spans orders of magnitude: ~$10^{-3}$ A/cm$^2$ for Pt in HER down to ~$10^{-12}$ A/cm$^2$ for Au.

**Scoring**: `higher_is_better_log` on $[10^{-12}, 10^{-1}]$ A/cm$^2$.

```yaml
activity:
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
from ascicat import selectivity_margin, selectivity_descriptor

df = selectivity_margin(df, target_col="dG_OCHO", competitor_col="dG_COOH")
d = selectivity_descriptor(midpoint=0.0, width=0.2)   # scores 'selectivity_margin'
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
  descriptors:
    - name: dG_H
      scoring: volcano_gaussian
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
| $\Delta E_H$ (electronic) | Theoretical | `volcano_linear` | $x^* = -0.27$ eV (BEEF-vdW) | Greeley et al. 2006 |
| $\Delta G_H$ (free energy) | Theoretical | `volcano_gaussian` | $x^* = 0.0$ eV | Norskov et al. 2005 |
| $\Delta G_O - \Delta G_{OH}$ | Theoretical | `volcano_linear` | $x^* = 1.6$ eV, $\sigma = 0.4$ | Man et al. 2011 |
| $\Delta G_{OH}$ (ORR) | Theoretical | `volcano_linear` | $x^* = 0.92$ eV | Norskov et al. 2004 |
| $\eta_{\text{theo}}$ | Theoretical | `lower_is_better_linear` | $[0.37, 1.0]$ V (OER) | Man et al. 2011 |
| $\lvert U_L - U_{eq}\rvert$ (NRR) | Theoretical | `lower_is_better_linear` | $[0.0, 1.5]$ V | Skulason et al. 2012 |
| $\varepsilon_d$ | Theoretical | `volcano_gaussian` | reaction-specific | Hammer and Norskov 1995 |
| GCN | Theoretical | `volcano_gaussian` | site-specific | Calle-Vallejo et al. 2015 |
| $j_0$ | Experimental | `higher_is_better_log` | $[10^{-12}, 10^{-1}]$ A/cm$^2$ | - |
| TOF | Experimental | `higher_is_better_log` | $[10^{-3}, 10^{3}]$ s$^{-1}$ | - |
| $\eta_{10}$ | Experimental | `lower_is_better_linear` | dataset-specific | McCrory et al. 2015 |
| Tafel slope | Experimental | `lower_is_better_linear` | $[25, 200]$ mV/dec | - |
| Mass activity | Experimental | `higher_is_better_log` | $[10^{-3}, 10^{2}]$ A/mg | - |
| FE | Experimental | `higher_is_better_linear` | $[0, 1]$ | - |
