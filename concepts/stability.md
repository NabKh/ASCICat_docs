# Stability descriptors

Stability is the pillar most often neglected in single-descriptor screening studies, yet it determines whether a computationally predicted catalyst survives operando conditions. ASCICat treats stability as a fully scored pillar with dedicated scoring functions and multi-descriptor aggregation.

## Theoretical stability descriptors

### Surface energy ($\gamma$)

Surface energy in J/m2 quantifies the thermodynamic cost of creating a surface from the bulk:

$$
\gamma = \frac{E_{\text{slab}} - n \cdot E_{\text{bulk}}}{2A}
$$

where $E_{\text{slab}}$ is the DFT total energy of the slab, $E_{\text{bulk}}$ the bulk energy per atom, $n$ the number of atoms, and $A$ the surface area. A lower $\gamma$ means a smaller penalty for exposing that facet (a lower tendency to reconstruct or facet). It is a proxy: it does not measure bond strength, dissolution or oxidation under the operating potential.

**Scoring**: `inverse_linear` or `lower_is_better_linear` on $[0.1, 5.0]$ J/m2. The window is a design choice that spans the values reported by Tran et al. (*Sci. Data* 2016).

:::{warning} Limitation
Surface energy does not capture electrochemical dissolution, adsorbate-induced reconstruction, or pH/potential-dependent stability. For operando-relevant stability, use Pourbaix-based descriptors.
:::

### Bulk Pourbaix decomposition energy ($\Delta G_{\text{pbx}}$)

The thermodynamic driving force for a material to decompose under electrochemical conditions at a given (U, pH). Computed from Materials Project Pourbaix diagrams (Persson et al. *Phys. Rev. B* 2012):

- $\Delta G_{\text{pbx}} \leq 0$: thermodynamically stable at the operating point.
- $\Delta G_{\text{pbx}} > 0$: metastable or unstable; small positive values may survive through kinetic passivation (Singh et al. 2017). Tran et al. (2024), for example, call oxides with $E_{\text{PBX}} \leq 0.5$ eV/atom bulk-stable (case study CS4).

ASCICat scores this with `pourbaix_step`:

$$
S = \exp\!\Bigl(-\frac{\max(0,\; \Delta G_{\text{pbx}})}{\tau}\Bigr)
$$

The exponential soft step and its default $\tau = 0.05$ eV/atom are ASCICat design choices, not a literature convention: they avoid a hard binary cut-off at $\Delta G_{\text{pbx}} = 0$, where DFT error makes the sign uncertain. Report $\tau$ with any result.

:::{tip} Multi-condition stability
A cathode does not sit at a single potential. Use `min_worst` aggregation to evaluate Pourbaix stability at several operating points and take the worst case. Case study CS2 does this for HER at two points, 0 V and $-0.5$ V vs RHE at pH 0:

```yaml
stability:
  name: stability
  descriptors:
    - name: decomp_pH0_V0
      scoring: pourbaix_step
      params: {tau: 0.05}
    - name: decomp_pH0_Vneg05
      scoring: pourbaix_step
      params: {tau: 0.05}
  aggregator: min_worst
  aggregator_weights: [0.5, 0.5]
```
:::

### Energy above hull ($E_{\text{hull}}$)

Distance from the thermodynamic convex hull in eV/atom (Materials Project convention). Materials with $E_{\text{hull}} = 0$ are ground-state stable; positive values indicate metastability.

$$
E_{\text{hull}} = E_{\text{formation}} - E_{\text{hull boundary}}
$$

**Scoring**: `lower_is_better_linear`. The builder `synthesizability_descriptor(..., kind="e_hull")` (see below) scores it on $[0, 0.1]$ eV/atom by default, the empirical metastability scale below which most observed inorganic polymorphs fall (Sun et al. 2016).

### Vacancy formation energy ($E_{\text{vac}}$)

The energy cost of removing an atom from the surface:

$$
E_{\text{vac}} = E_{\text{slab+vac}} + \mu_{\text{atom}} - E_{\text{slab}}
$$

where $\mu_{\text{atom}}$ is the chemical potential of the removed species in solution or gas phase. Low $E_{\text{vac}}$ suggests susceptibility to dissolution under operando conditions.

**Scoring**: `higher_is_better_linear` (higher = harder to dissolve = more stable).

## Experimental stability descriptors

### Cherevko S-number

The S-number is the number of desired product molecules (e.g. O2 for OER) evolved per metal atom dissolved, measured operando by ICP-MS coupled to an electrochemical flow cell (Geiger et al. *Nat. Catal.* 2018; Cherevko et al. *Catal. Today* 2016):

$$
S = \frac{n_{\text{O}_2}}{n_{\text{M,dissolved}}}
$$

This directly quantifies the trade-off between activity and dissolution under realistic conditions.

**Scoring**: `higher_is_better_log` on $[10^3, 10^7]$, the default of the built-in OER-acid config. The window brackets the published spectrum: most catalysts in acidic OER have S-numbers below $10^4$, while benchmark IrO2 reaches about $10^6$ to $10^7$.

```yaml
stability:
  name: stability
  descriptors:
    - name: S_number
      scoring: higher_is_better_log
      params:
        x_min: 1000
        x_max: 10000000
```

### Chronopotentiometry degradation rate

Voltage drift in mV/h during constant-current operation (typically at 10 mA/cm2 for extended periods). Lower is more stable. Standard protocol per Spori et al. *ACS Catal.* (2017).

**Scoring**: `lower_is_better_linear` or `lower_is_better_log` depending on the data spread.

### Accelerated stress test (AST) cycles

Number of potential cycles to a defined performance loss threshold (e.g. 10% ECSA loss, or 30 mV increase in $\eta_{10}$). Protocols follow DOE/FCCJ guidelines. Higher is more durable.

**Scoring**: `higher_is_better_log` (cycle counts span $10^2$ to $10^5$).

### ECSA retention

Electrochemically active surface area retained after a fixed number of AST cycles, expressed as a fraction:

$$
\text{ECSA retention} = \frac{\text{ECSA}_{\text{after}}}{\text{ECSA}_{\text{before}}}
$$

**Scoring**: `higher_is_better_linear` on $[0, 1]$.

### ICP-MS metal leaching rate

Metal concentration in the electrolyte after operation, in ppb or $\mu$g/cm2. Lower is more stable. Measured by ICP-MS or ICP-OES on aliquots collected during or after electrochemical testing.

**Scoring**: `lower_is_better_log`.

## Synthesizability

A material that is stable under operation is still useless if it cannot be made. Synthesizability is distinct from operando stability, and screening that ignores it nominates candidates no laboratory can realise. ASCICat does not predict synthesizability — the value comes from your data — but `synthesizability_descriptor` scores it in two common conventions:

```python
from ascicat import synthesizability_descriptor

# An ML-predicted synthesizability probability in [0, 1] (higher is better):
d = synthesizability_descriptor("synth_prob", kind="score")

# Or energy above the convex hull (eV/atom; lower is better), scored on the
# empirical metastability scale [0, 0.1] (Sun et al. 2016):
d = synthesizability_descriptor("E_hull", kind="e_hull")
```

Use it as an extra stability descriptor, or as a `binary_guard` to exclude candidates above a feasibility threshold.

## Combining multiple stability descriptors

A single stability metric rarely captures all degradation mechanisms. ASCICat's multi-descriptor architecture allows combining complementary descriptors.

:::{admonition} Thermodynamic + kinetic stability
Combine Pourbaix stability (thermodynamic) with S-number (kinetic/operando) using `geometric_mean` to ensure that a candidate must be adequate on both:

```yaml
stability:
  name: stability
  descriptors:
    - name: E_PBX
      scoring: pourbaix_step
      params: {tau: 0.05}
    - name: S_number
      scoring: higher_is_better_log
      params: {x_min: 1000, x_max: 10000000}
  aggregator: geometric_mean
  aggregator_weights: [0.5, 0.5]
```
:::

## Summary table

| Descriptor | Type | Scoring function | Typical range | Key reference |
|-----------|------|-----------------|---------------|--------------|
| $\gamma$ | Theoretical | `inverse_linear` | $[0.1, 5.0]$ J/m2 (design choice) | Tran et al. 2016 |
| $\Delta G_{\text{pbx}}$ | Theoretical | `pourbaix_step` | $\tau = 0.05$ eV/atom (design choice) | Persson et al. 2012; Singh et al. 2017 |
| $E_{\text{hull}}$ | Theoretical | `lower_is_better_linear` | $[0, 0.1]$ eV/atom | Sun et al. 2016 |
| $E_{\text{vac}}$ | Theoretical | `higher_is_better_linear` | dataset-specific | - |
| S-number | Experimental | `higher_is_better_log` | $[10^3, 10^7]$ | Geiger et al. 2018 |
| Degradation rate | Experimental | `lower_is_better_log` | dataset-specific | Spori et al. 2017 |
| AST cycles | Experimental | `higher_is_better_log` | $[10^2, 10^5]$ | DOE protocol |
| ECSA retention | Experimental | `higher_is_better_linear` | $[0, 1]$ | - |
| ICP-MS leaching | Experimental | `lower_is_better_log` | dataset-specific | - |
