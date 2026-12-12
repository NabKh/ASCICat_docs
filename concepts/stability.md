# Stability descriptors

The stability pillar scores any column that measures whether a candidate survives operation. As for activity, ASCICat scores the values in your data; it does not compute them.

## Computed descriptors

### Surface energy ($\gamma$)

$$
\gamma = \frac{E_{\text{slab}} - n \cdot E_{\text{bulk}}}{2A}
$$

A lower $\gamma$ means a smaller penalty for exposing that facet. It is a proxy for facet stability: it does not describe dissolution or oxidation under the operating potential.

**Scoring**: `inverse_linear` (or `lower_is_better_linear`) on $[0.1, 5.0]$ J/m², a design choice that spans the values reported by Tran et al. (*Sci. Data* 2016).

### Bulk Pourbaix decomposition energy ($\Delta G_{\text{pbx}}$)

The free energy for a material to decompose into the most stable aqueous and solid species at a given potential and pH, computed from Materials Project Pourbaix diagrams (Persson et al. 2012; Singh et al. 2017). $\Delta G_{\text{pbx}} \leq 0$ means the material lies on the Pourbaix hull.

ASCICat scores it with `pourbaix_step`:

$$
S = \exp\!\Bigl(-\frac{\max(0,\; \Delta G_{\text{pbx}})}{\tau}\Bigr)
$$

The soft step and its default $\tau = 0.05$ eV/atom are ASCICat design choices that avoid a hard cut-off at $\Delta G_{\text{pbx}} = 0$. Report $\tau$ with any result.

To require stability at several operating points, give one descriptor per point and aggregate with `min_worst`, as case study CS2 does at 0 V and $-0.5$ V vs RHE, pH 0:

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

### Energy above the convex hull ($E_{\text{hull}}$)

Scored with `lower_is_better_linear`. The builder `synthesizability_descriptor(..., kind="e_hull")` uses $[0, 0.1]$ eV/atom by default, a design choice informed by the distribution of metastability of known inorganic crystals (Sun et al. 2016).

## Measured descriptors

The scoring window is set from the spread of your data.

| Quantity | Suggested scoring |
|---|---|
| S-number: product molecules evolved per dissolved metal atom (Geiger et al. 2018) | `higher_is_better_log` (the OER-acid built-in uses $[10^3, 10^7]$, a design choice) |
| Change of overpotential or potential drift after a stress test | `lower_is_better_linear` |
| Cycles to a defined performance loss | `higher_is_better_log` |
| ECSA retention after a stress test | `higher_is_better_linear` on $[0, 1]$ |
| Dissolved metal measured by ICP-MS | `lower_is_better_log` |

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

## Synthesizability

`synthesizability_descriptor` scores either an ML-predicted synthesizability probability or $E_{\text{hull}}$:

```python
from ascicat import synthesizability_descriptor

d = synthesizability_descriptor("synth_prob", kind="score")   # probability in [0, 1], higher is better
d = synthesizability_descriptor("E_hull", kind="e_hull")       # eV/atom on [0, 0.1], lower is better
```

Use it as an extra stability descriptor or as a `binary_guard`.

## Combining stability descriptors

`geometric_mean` requires a candidate to score well on every descriptor, for example a computed Pourbaix energy and a measured S-number:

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
