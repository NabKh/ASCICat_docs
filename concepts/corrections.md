# DFT reference corrections

ASCICat scores the descriptor values it is handed. If those values carry the
familiar DFT reference errors, the ranking inherits them. The most consequential
case is the activity pillar: GGA functionals overbind the gas-phase O$_2$
molecule by roughly 0.4 eV, which shifts the apex of an oxygen-reaction volcano
and can reverse the relative order of candidates. Correcting the references
*before* scoring is therefore not optional bookkeeping — it changes the ranking.

The `corrections` module collects the standard, convention-level corrections so
they are applied once, consistently, and traceably. Nothing in it is fitted or
guessed: the potential term is the exact computational-hydrogen-electrode (CHE)
shift, the free-energy assembly is the definitional $G = E + \mathrm{ZPE} - TS$,
and the oxygen reference uses the *experimental* formation free energy of water.
Functional- and species-specific ZPE and $TS$ values are supplied by you,
because their correct values depend on the calculation.

## Free energy under the CHE

$$
\Delta G = \Delta E + \Delta\mathrm{ZPE} - T\Delta S - n\,e\,U
$$

```python
from ascicat import che_free_energy

# A two proton-electron step, electronic energy -0.50 eV, at U = 0 V (RHE):
dG = che_free_energy(-0.50, zpe=0.04, ts=0.20, n_electrons=2, potential_V=0.0)
```

The potential $U$ is on the RHE scale, where the pH dependence cancels. The
function is vectorised: pass a NumPy array of `delta_e` to correct a whole
column at once before placing it in the scoring DataFrame.

## Oxygen referenced to water

Rather than use the poorly described O$_2$ molecule, reference oxygen through
water and hydrogen — both well described by GGA — plus the experimental water
formation free energy:

$$
\mu_\mathrm{O} = G[\mathrm{H_2O}] - G[\mathrm{H_2}] - \Delta G_f(\mathrm{H_2O})
$$

```python
from ascicat import oxygen_chemical_potential_from_water
from ascicat.corrections import DG_FORMATION_H2O_GAS_EV

# Pass your own free energies of H2O and H2 (eV, same DFT setup). With both
# set to zero the result is mu_O relative to the H2O - H2 reference, -Delta G_f:
mu_O = oxygen_chemical_potential_from_water(g_h2o=0.0, g_h2=0.0)              # 2.4578 eV
mu_O_gas = oxygen_chemical_potential_from_water(
    g_h2o=0.0, g_h2=0.0, dg_formation_h2o=DG_FORMATION_H2O_GAS_EV)           # 2.3694 eV
```

The default $\Delta G_f$ is that of liquid water at 298.15 K, $-2.4578$ eV
($-237.14$ kJ/mol); pass `dg_formation_h2o=DG_FORMATION_H2O_GAS_EV`
($-2.3694$ eV) for a gas-phase reference.

:::{warning} Match the apex to the correction
A volcano apex is only meaningful relative to the energy convention it was
derived in (see [Activity descriptors](activity.md)). Correct your
descriptors and set `x_star` consistently — applying one without the other
reintroduces exactly the misranking these corrections remove.
:::

**Reference.** Nørskov *et al.*, *J. Phys. Chem. B* **108**, 17886 (2004),
DOI: 10.1021/jp047349j.
