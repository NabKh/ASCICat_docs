# Stability descriptors

Stability is the pillar most often neglected in single-descriptor screening studies, yet it determines whether a computationally predicted catalyst survives operando conditions. ASCICat treats stability as a fully scored pillar with dedicated scoring functions and multi-descriptor aggregation.

## Theoretical stability descriptors

### Surface energy ($\gamma$)

Surface energy in J/m2 quantifies the thermodynamic cost of creating a surface from the bulk:

$$
\gamma = \frac{E_{\text{slab}} - n \cdot E_{\text{bulk}}}{2A}
$$

where $E_{\text{slab}}$ is the DFT total energy of the slab, $E_{\text{bulk}}$ the bulk energy per atom, $n$ the number of atoms, and $A$ the surface area. Lower $\gamma$ generally indicates a more stable surface under vacuum or inert conditions.

**Scoring**: `inverse_linear` or `lower_is_better_linear` on $[0.1, 5.0]$ J/m2 (Tran et al. *Sci. Data* 2016 range covering metals and oxides).

:::{warning} Limitation
Surface energy does not capture electrochemical dissolution, adsorbate-induced reconstruction, or pH/potential-dependent stability. For operando-relevant stability, use Pourbaix-based descriptors.
:::

### Bulk Pourbaix decomposition energy ($\Delta G_{\text{pbx}}$)

The thermodynamic driving force for a material to decompose under electrochemical conditions at a given (U, pH). Computed from Materials Project Pourbaix diagrams (Persson et al. *Phys. Rev. B* 2012):

- $\Delta G_{\text{pbx}} \leq 0$: thermodynamically stable at the operating point.
- $0 < \Delta G_{\text{pbx}} \leq 0.5$ eV/atom: metastable; may survive if kinetically passivated.
- $\Delta G_{\text{pbx}} > 0.5$ eV/atom: likely unstable under operando conditions.

ASCICat scores this with `pourbaix_step`:

$$
S = \exp\!\Bigl(-\frac{\max(0,\; \Delta G_{\text{pbx}})}{\tau}\Bigr)
$$

The soft step with $\tau = 0.05$ eV/atom (Singh et al. *Chem. Mater.* 2017) avoids a hard binary cut-off and absorbs typical DFT exchange-correlation errors (~50 meV/atom).

:::{tip} Multi-condition stability
For HER, the cathode operates at $U \in [-0.5, 0]$ V vs RHE. Use `min_worst` aggregation to evaluate Pourbaix stability at multiple operating points and take the worst case:

```yaml
stability:
  descriptors:
    - name: decomp_pH0_V0
      scoring: pourbaix_step
      params: {tau: 0.05}
    - name: decomp_pH0_Vneg05
      scoring: pourbaix_step
      params: {tau: 0.05}
  aggregator: min_worst
```
:::

### Energy above hull ($E_{\text{hull}}$)

Distance from the thermodynamic convex hull in eV/atom (Materials Project convention). Materials with $E_{\text{hull}} = 0$ are ground-state stable; positive values indicate metastability.

$$
E_{\text{hull}} = E_{\text{formation}} - E_{\text{hull boundary}}
$$

**Scoring**: `lower_is_better_linear` on $[0.0, 0.5]$ eV/atom is typical. Materials above 0.5 eV/atom are rarely synthesisable.

### Vacancy formation energy ($E_{\text{vac}}$)

The energy cost of removing an atom from the surface:

$$
E_{\text{vac}} = E_{\text{slab+vac}} + \mu_{\text{atom}} - E_{\text{slab}}
$$

where $\mu_{\text{atom}}$ is the chemical potential of the removed species in solution or gas phase. Low $E_{\text{vac}}$ suggests susceptibility to dissolution under operando conditions.

**Scoring**: `higher_is_better_linear` (higher = harder to dissolve = more stable).

## Experimental stability descriptors

### Cherevko S-number

The S-number is the number of desired product molecules (e.g. O2 for OER) evolved per metal atom dissolved, measured operando by ICP-MS coupled to an electrochemical flow cell (Cherevko et al. *Nat. Catal.* 2018):

$$
S = \frac{n_{\text{O}_2}}{n_{\text{M,dissolved}}}
$$

This directly quantifies the trade-off between activity and dissolution under realistic conditions.

| Material | S-number | Interpretation |
|----------|---------|---------------|
| Polycrystalline Ir | ~$10^5$ | Benchmark OER catalyst |
| Thermally grown IrO2 | ~$10^7$ | Highly stable |
| RuO2 | ~$10^3$ | Rapid dissolution |
| Sputtered Ir | ~$10^4$ | Moderate stability |

**Scoring**: `higher_is_better_log` on $[10^3, 10^7]$.

```yaml
stability:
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
| $\gamma$ | Theoretical | `inverse_linear` | $[0.1, 5.0]$ J/m2 | Tran et al. 2016 |
| $\Delta G_{\text{pbx}}$ | Theoretical | `pourbaix_step` | $\tau = 0.05$ eV/atom | Singh et al. 2017 |
| $E_{\text{hull}}$ | Theoretical | `lower_is_better_linear` | $[0.0, 0.5]$ eV/atom | Materials Project |
| $E_{\text{vac}}$ | Theoretical | `higher_is_better_linear` | dataset-specific | - |
| S-number | Experimental | `higher_is_better_log` | $[10^3, 10^7]$ | Cherevko et al. 2018 |
| Degradation rate | Experimental | `lower_is_better_log` | dataset-specific | Spori et al. 2017 |
| AST cycles | Experimental | `higher_is_better_log` | $[10^2, 10^5]$ | DOE protocol |
| ECSA retention | Experimental | `higher_is_better_linear` | $[0, 1]$ | - |
| ICP-MS leaching | Experimental | `lower_is_better_log` | dataset-specific | - |
