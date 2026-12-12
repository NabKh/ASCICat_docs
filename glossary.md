# Glossary

Scientific terms and abbreviations used throughout the ASCICat documentation.

## Electrochemical reactions

HER
:   Hydrogen Evolution Reaction. $\ce{2H+ + 2e- -> H2}$. The cathodic half-reaction in water electrolysis.

OER
:   Oxygen Evolution Reaction. $\ce{2H2O -> O2 + 4H+ + 4e-}$. The anodic half-reaction in water electrolysis.

ORR
:   Oxygen Reduction Reaction. $\ce{O2 + 4H+ + 4e- -> 2H2O}$. Cathode reaction in fuel cells.

CO2RR
:   Carbon Dioxide Reduction Reaction. Electrochemical conversion of $\ce{CO2}$ to fuels or chemicals ($\ce{CO}$, $\ce{HCOOH}$, $\ce{CH4}$, $\ce{C2H4}$).

NRR
:   Nitrogen Reduction Reaction. $\ce{N2 + 6H+ + 6e- -> 2NH3}$. Electrochemical ammonia synthesis.

## Energy conventions

$\Delta E$
:   Electronic adsorption energy from DFT, without thermodynamic corrections. For hydrogen: $\Delta E_H = E_{\text{slab+H}} - E_{\text{slab}} - \tfrac{1}{2}E_{H_2}$.

$\Delta G$
:   Gibbs free energy of adsorption. Includes zero-point energy and entropy corrections: $\Delta G = \Delta E + \Delta E_{\text{ZPE}} - T\Delta S$.

CHE
:   Computational Hydrogen Electrode (Nørskov et al. 2004). Framework that sets the free energy of $\ce{(H+ + e-)}$ equal to $\tfrac{1}{2}G_{\ce{H2}}$ at 0 V vs RHE, pH 0, 298 K.

$\eta_{\text{theo}}$
:   Theoretical overpotential. The minimum voltage above equilibrium at which all elementary steps become thermodynamically downhill.

$U_L$
:   Limiting potential. The most negative potential at which all elementary steps are exergonic.

## Stability descriptors

$\gamma$
:   Surface energy (J/m$^2$). Thermodynamic cost of creating a unit area of surface. Lower values indicate more stable surfaces.

$\Delta G_{\text{pbx}}$
:   Pourbaix decomposition energy (eV/atom). The driving force for a material to decompose into the most stable phases at a given pH and potential. Zero or negative means thermodynamically stable.

$E_{\text{hull}}$
:   Energy above the convex hull (eV/atom). A measure of thermodynamic stability relative to competing phases. Zero means the material is on the hull (ground state).

S-number
:   Stability number. Moles of product (e.g. $\ce{O2}$) per mole of dissolved catalyst (Geiger et al. 2018). Higher is more stable. The built-in OER-acid config scores it on a log scale over $[10^3, 10^7]$.

## Experimental quantities

$j_0$
:   Exchange current density (A/cm$^2$). Rate of forward and reverse reactions at equilibrium.

TOF
:   Turnover Frequency (s$^{-1}$). Number of reaction events per active site per second.

$\eta_{10}$
:   Overpotential at 10 mA/cm$^2$. Standard benchmarking metric for electrocatalysts.

ECSA
:   Electrochemically Active Surface Area (cm$^2$). Measured via hydrogen underpotential deposition, CO stripping, or double-layer capacitance.

FE
:   Faradaic Efficiency. Fraction of charge transferred that produces the desired product. FE = 1.0 means 100% selectivity.

## Cost and supply

HHI
:   Herfindahl-Hirschman Index. Market concentration metric computed from country production shares: $\text{HHI} = \sum_i s_i^2$ where $s_i$ is the share of country $i$ in percent. Range 0 to 10,000; the 2010 U.S. DOJ/FTC tiers used by ASCICat call values below 1500 unconcentrated, 1500 to 2500 moderately concentrated and above 2500 highly concentrated.

CRM
:   Critical Raw Material. Designation from regulatory bodies (the EU list in Regulation (EU) 2024/1252, the US 2025 Final List of Critical Minerals) indicating supply-chain vulnerability.

PGM
:   Platinum Group Metal. Ir, Ru, Pt, Pd, Rh, Os. Scarce and expensive; a key driver of the cost pillar.

## Scoring

ASCI
:   Activity-Stability-Cost Index. The composite score: $\text{ASCI} = w_A \cdot S_A + w_S \cdot S_S + w_C \cdot S_C$ where $S_A, S_S, S_C \in [0, 1]$ are pillar scores and $w_A + w_S + w_C = 1$.

Sabatier volcano
:   Principle that catalytic activity is maximised at intermediate binding strength. Too weak: reactant does not adsorb. Too strong: product does not desorb. The apex ($x^*$) is the optimal binding energy.

## Computational methods

DFT
:   Density Functional Theory. Quantum mechanical method for computing electronic structure of materials.

BEEF-vdW
:   Bayesian Error Estimation Functional with van der Waals corrections. Exchange-correlation functional that provides an ensemble of energies for uncertainty quantification.

RPBE
:   Revised Perdew-Burke-Ernzerhof GGA functional. The functional of the HER data of case studies CS1 and CS2 and of the OCx24 data of CS3.

GCN
:   Generalised Coordination Number. Geometric descriptor that weights each neighbour by its own coordination, capturing the local environment of an active site.

RHE
:   Reversible Hydrogen Electrode. Reference electrode whose potential shifts with pH: $E_{\text{RHE}} = E_{\text{SHE}} + 0.059 \times \text{pH}$ at 298 K.
