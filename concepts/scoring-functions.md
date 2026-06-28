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

**Typical use**: ΔG_H for HER ($x^* = 0.0$ eV, $\sigma = 0.15$ eV per Norskov 2005), ΔG_O-ΔG_OH for OER ($x^* = 1.6$ eV, $\sigma = 0.4$ eV per Man 2011).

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

**Typical use**: material cost in \$/kg ($x_{\min} = 0.5$, $x_{\max} = 200{,}000$), where Fe costs \$0.5/kg and Ir costs \$160,000/kg.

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

**Parameters**: `tau` (default 0.05 eV/atom, following the Singh 2017 convention that absorbs DFT exchange-correlation error and kinetic passivation effects).

**References**: Persson et al. *Phys. Rev. B* 85, 235438 (2012); Singh et al. *Chem. Mater.* 29, 10159 (2017).

## General-purpose

### `sigmoid`

$$
S(x) = \frac{1}{1 + e^{\pm(x - x_0)/k}}
$$

Logistic sigmoid centred at $x_0$ with steepness $k$. Sign depends on direction: negative exponent for `lower_better`, positive for `higher_better`. Uses `scipy.special.expit` for numerical stability.

**Parameters**: `x0` (midpoint), `k` (steepness), `direction`.

**Typical use**: onset potential, Faradaic efficiency thresholds.

### `binned`

Piecewise-constant scoring from user-defined bins:

```yaml
params:
  bins:
    - [1500, 1.0]    # HHI <= 1500 -> score 1.0
    - [2500, 0.5]    # 1500 < HHI <= 2500 -> score 0.5
    - [10000, 0.0]   # HHI > 2500 -> score 0.0
```

**Typical use**: Herfindahl-Hirschman Index (HHI) for supply-chain concentration, following standard DOJ/USGS tier thresholds.

### `binary_guard`

Pass/fail predicate that multiplies the pillar score:

```yaml
params:
  column: is_us_critical_2025
  operator: "=="
  threshold: false
  passes_score: 1.0
  fails_score: 0.0
```

**Typical use**: exclude catalysts containing US 2025 or EU CRM 2023 critical minerals, enforce HER-suppression condition for NRR ($\Delta G_H - \Delta G_{N_2H} \geq 0$).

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
