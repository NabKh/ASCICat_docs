# Scoring functions

ASCICat provides 12 scoring functions that map raw descriptor values to normalised scores in $[0, 1]$. Each function is registered in the `ScoringRegistry` and referenced by name in YAML configs.

## Volcano functions

For descriptors governed by the Sabatier principle, where an intermediate binding energy has an optimal value and deviations in either direction reduce catalytic performance.

### `volcano_linear`

$$
S(x) = \max\!\bigl(0,\; 1 - |x - x^*| / \sigma\bigr)
$$

Triangular volcano centred at $x^*$ with half-width $\sigma$. Score drops linearly from 1 at the apex to 0 at $|x - x^*| = \sigma$.

**Parameters**: `x_star` (optimal value), `sigma` (tolerance width).

**Typical use**: ΔG_H for HER ($x^* = 0.0$ eV, Nørskov 2005; $\sigma = 0.15$ eV is a design choice), ΔG_O-ΔG_OH for OER ($x^* = 1.6$ eV, $\sigma = 0.4$ eV, after Man 2011).

### `volcano_gaussian`

$$
S(x) = \exp\!\Bigl(-\frac{(x - x^*)^2}{2\sigma^2}\Bigr)
$$

Gaussian volcano. Smoother than linear: penalises moderate deviations less but never reaches exactly zero.

**Parameters**: `x_star`, `sigma`.

### `volcano_log`

Log-space volcano for descriptors spanning several orders of magnitude (e.g. TOF, exchange current density). Applies the volcano shape to $\log_{10}(x)$ rather than $x$ directly. Supports both Gaussian and linear shapes.

**Parameters**: `x_star` (in original units, converted to log internally), `sigma`, `shape` (`"gaussian"` or `"linear"`).

## Monotone functions

For descriptors where more (or less) is always better.

### `lower_is_better_linear`

$$
S(x) = 1 - \frac{x - x_{\min}}{x_{\max} - x_{\min}}
$$

Linear normalisation where $x_{\min}$ scores 1 and $x_{\max}$ scores 0. Clipped to $[0, 1]$.

**Parameters**: `x_min`, `x_max`.

**Typical use**: OER overpotential η (lower = more active), surface energy γ.

### `lower_is_better_log`

$$
S(x) = \frac{\log_{10}(x_{\max}) - \log_{10}(x)}{\log_{10}(x_{\max}) - \log_{10}(x_{\min})}
$$

Log-scale version for descriptors spanning orders of magnitude.

**Parameters**: `x_min`, `x_max`.

**Typical use**: material cost in \$/kg ($x_{\min} = 0.5$, $x_{\max} = 200{,}000$ by default), where Fe costs \$0.5/kg and Ir about \$154,000/kg in the bundled price table.

### `higher_is_better_linear`

$$
S(x) = \frac{x - x_{\min}}{x_{\max} - x_{\min}}
$$

**Typical use**: abundance, recyclability, ECSA retention after AST.

### `higher_is_better_log`

Log-scale version for descriptors like Cherevko S-number ($10^3$ to $10^7$) or production rate.

**Parameters**: `x_min`, `x_max`.

## Electrochemistry-specific

### `pourbaix_step`

$$
S(\Delta G_{\text{pbx}}) = \exp\!\Bigl(-\frac{\max(0,\; \Delta G_{\text{pbx}})}{\tau}\Bigr)
$$

Soft step function for Pourbaix decomposition energy. Materials with $\Delta G_{\text{pbx}} \leq 0$ (thermodynamically stable) score 1. Metastable materials ($\Delta G_{\text{pbx}} > 0$) decay exponentially with characteristic scale $\tau$.

**Parameters**: `tau` (required; the built-in configs use 0.05 eV/atom). The exponential soft step and the value of $\tau$ are ASCICat design choices, not a literature convention: they soften the cliff at $\Delta G_{\text{pbx}} = 0$, where DFT error and kinetic passivation make the sign uncertain. Report $\tau$ with any result.

**References**: Persson et al. *Phys. Rev. B* 85, 235438 (2012); Singh et al. *Chem. Mater.* 29, 10159 (2017).

## General-purpose

### `sigmoid`

$$
S(x) = \frac{1}{1 + e^{\pm(x - x_0)/k}}
$$

Logistic sigmoid centred at $x_0$ ($S = 0.5$ at $x = x_0$) with width $k > 0$ (smaller $k$ is a sharper transition). For `direction: lower_better` (the default) $S = 1/(1 + e^{+(x - x_0)/k})$, which falls with $x$; for `higher_better` $S = 1/(1 + e^{-(x - x_0)/k})$, which rises with $x$. Uses `scipy.special.expit` for numerical stability.

**Parameters**: `x0` (midpoint), `k` (width), `direction`.

**Typical use**: onset potential, Faradaic efficiency thresholds.

### `binned`

Piecewise-constant scoring from user-defined `(upper_bound, score)` bins, sorted by strictly increasing upper bound. A value gets the score of the first bin whose upper bound is at least the value; values above every bound get `default` (0.0 if not given):

```yaml
params:
  bins:
    - [1500, 1.0]    # HHI <= 1500 -> score 1.0
    - [2500, 0.5]    # 1500 < HHI <= 2500 -> score 0.5
  default: 0.0       # HHI > 2500 -> score 0.0
```

**Typical use**: Herfindahl-Hirschman Index (HHI) for supply-chain concentration, with the tier thresholds of the 2010 U.S. DOJ/FTC Horizontal Merger Guidelines (the tier scores are a design choice).

### `binary_guard`

Pass/fail predicate, normally used as a guard that multiplies the pillar score. The column it reads is the descriptor's `name`; `predicate` is one of `>=`, `>`, `<=`, `<`, `==`, `!=`, compared with `threshold`. Rows that satisfy the predicate score `passes_score` (default 1.0), the others `fails_score` (default 0.0):

```yaml
guards:
  - name: is_us_critical_2025   # 1 if the material contains a critical mineral, else 0
    units: binary
    scoring: binary_guard
    params:
      predicate: "=="
      threshold: 0
      passes_score: 1.0
      fails_score: 0.0
```

**Typical use**: exclude or penalise catalysts containing US 2025 or EU critical minerals, enforce the HER-suppression condition for NRR ($\Delta G_H - \Delta G_{N_2H} \geq 0$). The built-in guards are soft (`fails_score` 0.7 for OER acid, 0.8 for ORR, 0.2 for the NRR guard).

### `inverse_linear`

$$
S(x) = \frac{x_{\max} - x}{x_{\max} - x_{\min}}
$$

Algebraically equivalent to `lower_is_better_linear`. Retained for backward compatibility with legacy single-descriptor configs.

## Adding custom scoring functions

Register a new function via the `ScoringRegistry`:

```python
from ascicat import ScoringRegistry
import numpy as np

@ScoringRegistry.register("my_custom_scorer")
def my_custom_scorer(values, params):
    # values: numpy array of raw descriptor values
    # params: dict from the YAML config
    # must return numpy array in [0, 1]
    threshold = params["threshold"]
    return np.clip(1.0 - values / threshold, 0.0, 1.0)
```

Then reference `scoring: my_custom_scorer` in your YAML config.
