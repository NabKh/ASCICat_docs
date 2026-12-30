# Activity descriptors

The activity pillar scores any column that measures how well a candidate drives the target reaction: a computed adsorption or reaction free energy, a theoretical overpotential, or a measured quantity. ASCICat does not compute descriptors; it scores the values in your data with the function and parameters you choose.

## Computed descriptors

### Adsorption energies and the volcano apex

For a single rate-determining intermediate, activity is scored with a volcano centred on the optimal binding energy $x^*$ (`volcano_linear` or `volcano_gaussian`, see [Scoring functions](scoring-functions.md)).

The apex only has meaning on the energy scale on which it was defined:

- $\Delta G_H$ (free energy): the thermoneutral optimum is $\Delta G_H = 0$ eV (Nørskov et al. 2005). This is the built-in HER config (`volcano_linear`, $x^* = 0$, $\sigma = 0.15$ eV).
- $\Delta E_H$ (electronic energy): with the correction $\Delta G_H \approx \Delta E_H + 0.24$ eV of Nørskov et al. (2005), $\Delta G_H = 0$ corresponds to $\Delta E_H \approx -0.24$ eV. Case study CS1 uses $x^* = -0.27$ eV on RPBE $\Delta E_H$, i.e. $\Delta G_H \approx -0.03$ eV, as adopted by Tran and Ulissi (2018) and Oguz et al. (2025).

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

:::{warning} Match the apex to your data
A volcano apex taken from a different energy convention (ΔE versus ΔG, another functional, another gas-phase reference) shifts every score. Set `x_star` on the scale of your own column, and check the ranking with the [sensitivity tools](sensitivity.md).
:::

### Built-in multi-step reactions

| Reaction | Activity descriptor(s) in the built-in config | Apex and width | Source of the values |
|---|---|---|---|
| OER (acid, alkaline) | $\Delta G_O - \Delta G_{OH}$, combined with $\eta_{\text{theo}}$ by `geometric_mean` | $x^* = 1.6$ eV, $\sigma = 0.4$ eV; $\eta_{\text{theo}}$ on $[0.37, 1.0]$ V | apex and 0.37 V floor from the scaling relation of Man et al. (2011); widths are design choices |
| ORR | $\Delta G_{OH}$ | $x^* = 0.92$ eV, $\sigma = 0.20$ eV | apex about 0.1 eV weaker OH binding than Pt(111) (Nørskov et al. 2004; Stamenkovic et al. 2007); width a design choice |
| CO2RR, CO | $\Delta G_{\text{CO}}$ | $-0.4$ eV, 0.3 eV | approximate starting values (design choices) |
| CO2RR, HCOOH | $\Delta G_{\text{OCHO}}$ | $-0.4$ eV, 0.2 eV | approximate starting values (design choices) |
| CO2RR, CH4 | $\Delta G_{\text{CHO}}$ and $\Delta G_{\text{CO}}$, `geometric_mean` (0.6, 0.4) | $-0.48$ / $-0.6$ eV; 0.15 / 0.3 eV | approximate starting values (design choices) |
| CO2RR, C2 | $\Delta E_{\text{CO}}$ and step density, `geometric_mean` (0.6, 0.4) | $-0.6$ eV, 0.25 eV; step density on $[0, 0.5]$ | approximate starting values (design choices) |
| NRR | $\lvert U_L - U_{eq}\rvert$ with an HER-suppression guard | `lower_is_better_linear` on $[0, 1.5]$ V; guard keeps 0.2 of the score | design choices; $U_{eq} = 0.092$ V vs RHE |

The CO2RR built-in apexes have no single literature source on a defined energy scale: treat them as starting points and replace them with values that match your data. Case study CS3 does this for OCx24 electronic energies: $-0.67$ eV for \*CO (the optimum of the CO-reduction volcano of Liu et al. 2017, converted to RPBE electronic energy by Tran and Ulissi 2018; it describes CO binding for the further reduction of CO, not the release of CO) and $-0.22$ / $-0.42$ eV for \*CHO / \*COCOH (median over the facets of fcc Cu, mp-30, in OCx24; a design rule). See [Case studies](../case-studies.md).

### Theoretical overpotential and limiting potential

$\eta_{\text{theo}} = \max_i(\Delta G_i)/e - E^0$ and $U_L = -\max_i(\Delta G_i)/e$ are scored with `lower_is_better_linear` (for $\eta_{\text{theo}}$) or on $\lvert U_L - U_{eq}\rvert$ (NRR built-in).

### Other computed descriptors

Any column can be scored, for example a d-band centre (Hammer and Nørskov 1995) or a generalised coordination number (Calle-Vallejo et al. 2015), provided you supply an optimum appropriate to your reaction and surfaces.

## Measured descriptors

Measured activities enter the same way. The scoring window is yours to set from the spread of your data; ASCICat ships no default for them.

| Quantity | Suggested scoring | Note |
|---|---|---|
| Exchange current density $j_0$ | `higher_is_better_log` | spans decades |
| Turnover frequency | `higher_is_better_log` | spans decades |
| Overpotential at a fixed current density (e.g. $\eta_{10}$, McCrory et al. 2015) | `lower_is_better_linear` | compare only data measured under one protocol |
| Tafel slope | `lower_is_better_linear` | |
| Mass or specific activity | `higher_is_better_log` | |
| Faradaic efficiency of the target product | `higher_is_better_linear` on $[0, 1]$, or `faradaic_efficiency_descriptor` | product-specific |
| Onset potential | `sigmoid`, direction set by the reaction | |

```yaml
activity:
  name: activity
  descriptors:
    - name: j0_A_cm2
      scoring: higher_is_better_log
      params:
        x_min: 1.0e-12   # set from the range of your data
        x_max: 0.1
```

:::{warning} Pooling measurements
Measured activities from different protocols, loadings or cells are not directly comparable. Harmonise them before scoring them together.
:::

## Selectivity

`selectivity_margin` computes the energetic preference for a target branch over a competitor, and `selectivity_descriptor` scores it with a logistic soft threshold. For CO2RR, \*COOH (bound through carbon) leads to CO and \*OCHO (bound through oxygen) to formate (Feaster et al. 2017).

```python
import pandas as pd
from ascicat import selectivity_margin, selectivity_descriptor

df = pd.DataFrame({"dG_OCHO": [-0.2, 0.3], "dG_COOH": [0.1, -0.1]})   # illustrative values, eV
df = selectivity_margin(df, target_col="dG_OCHO", competitor_col="dG_COOH")
# selectivity_margin = dG_COOH - dG_OCHO; positive favours the target (HCOOH)
d = selectivity_descriptor(midpoint=0.0, width=0.2)   # scores 'selectivity_margin' with a sigmoid
```

For measured selectivity, score the Faradaic efficiency of the target product:

```python
from ascicat import faradaic_efficiency_descriptor

d = faradaic_efficiency_descriptor(column="FE_CH4")   # higher is better, [0, 1]
```

Either can be added as an extra activity descriptor (with `geometric_mean`, so a candidate must be both active and selective) or used as a `binary_guard`.

## Combining computed and measured descriptors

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

With `geometric_mean`, a zero score on either descriptor gives a zero pillar score.
