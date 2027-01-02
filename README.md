# osl-age-tools

Transparent luminescence (OSL) age and dose-rate calculations with
uncertainty propagation — a small, tested Python package and CLI for
Quaternary geochronology teaching, checking and batch work.

> **Status:** new project, v0.2.0. Formulas are standard and unit-tested;
> please verify against your laboratory workflow before publication use.

## Formulas

Age from equivalent dose and environmental dose rate:

```
Age (ka) = De (Gy) / dose rate (Gy/ka)
```

Relative uncertainty (independent errors, quadrature):

```
sigma_age / Age = sqrt( (sigma_De / De)^2 + (sigma_DR / DR)^2 )
```

Dose-rate summation with alpha efficiency (a-value) and attenuation factors:

```
DR = a * f_alpha * DR_alpha + f_beta * DR_beta + f_gamma * DR_gamma + DR_cosmic
```

Component uncertainties are scaled by the same factors and combined in
quadrature.

Optional water-content attenuation (Zimmerman, 1971; Aitken, 1985). With
W = mass of water / dry mass of sediment (0.15 means 15%), each dry
component is divided by ``1 + k * W``:

```
k = 1.50 (alpha), 1.25 (beta), 1.14 (gamma)
DR_wet = DR_dry / (1 + k * W)        # cosmic dose is not attenuated
```

Worked example: at W = 0.20 the factors are alpha 0.769, beta 0.800 and
gamma 0.814, so a dry beta component of 1.25 Gy/ka becomes 1.00 Gy/ka
in situ. The explicit attenuation factors above still multiply on top
(use them for grain size / etching); do not fold water into both.

## Install

```bash
git clone https://github.com/Balu90007/osl-age-tools.git
cd osl-age-tools
pip install -e .
```

## Usage

Single age:

```bash
osl-age age --de 25 --de-err 1.5 --dose-rate 2.5 --dose-rate-err 0.15
# Age = 10.000 +/- 0.849 ka (8.5% relative, 1 sigma)
```

Dose-rate components:

```bash
osl-age dose-rate --alpha 10 --beta 1.0 --gamma 0.8 --cosmic 0.2 \
  --a-value 0.04 --beta-attenuation 0.9
```

With water-content attenuation of the dry components (W = 0.15):

```bash
osl-age dose-rate --beta 1.25 --gamma 0.9 --cosmic 0.2 --water-content 0.15
```

CSV batch (see `examples/samples.csv`):

```bash
osl-age batch examples/samples.csv ages.csv
```

Python API:

```python
from osl_age_tools import luminescence_age, dose_rate, water_attenuation

age = luminescence_age(25.0, 1.5, 2.5, 0.15)
print(age.age_ka, age.uncertainty_ka)
print(water_attenuation(0.20))  # {'alpha': 0.769..., 'beta': 0.8, 'gamma': 0.814...}
```

## Limitations — read before use

- This is **not** a replacement for laboratory analysis software or
  dose-rate models such as DRAC. It does not calculate dose rates from
  radionuclide concentrations, grain-size attenuation tables or
  cosmic-dose models — those inputs are yours.
- Water attenuation uses the fixed Zimmerman (1971) coefficients above;
  uncertainty in the water content itself is not propagated — fold it
  into the component uncertainties if it matters for your sample.
- Other attenuation factors and the a-value are inputs, not computed here.
- Uncertainties assume independent, normally distributed 1-sigma errors;
  systematic errors shared between De and dose rate are not modelled.
- No fading correction, residual-dose subtraction or age-model statistics.

## Related projects

- [Luminescence](https://github.com/R-Lum/Luminescence) — the R package by
  the R-Luminescence Group: a comprehensive collection of functions for
  luminescence dating data analysis (equivalent-dose models, plotting,
  import/export). For full luminescence data analysis in R, start there;
  `osl-age-tools` is a small, transparent Python complement for age and
  dose-rate arithmetic with uncertainty propagation.
  Stable release on [CRAN](https://CRAN.R-project.org/package=Luminescence);
  project homepage at [r-luminescence.org](https://r-luminescence.org).

## References

- Aitken, M.J. (1985). *Thermoluminescence Dating.* Academic Press.
- Aitken, M.J. (1998). *An Introduction to Optical Dating.* Oxford
  University Press.
- Zimmerman, D.W. (1971). Thermoluminescent dating using fine grains
  from pottery. *Archaeometry*, 13, 29–52.
- Guérin, G., Mercier, N. & Adamiec, G. (2011). Dose-rate conversion
  factors: update. *Ancient TL*, 29.
- Wintle, A.G. (2008). Fifty years of luminescence dating. *Archaeometry*,
  50.

## Tests

```bash
python -m pytest        # or: python -m unittest discover -s tests
```

## License

MIT — see [LICENSE](LICENSE). Contributions welcome, see
[CONTRIBUTING.md](CONTRIBUTING.md).

Maintained by [A. Durga Prasad](https://github.com/Balu90007) — Quaternary
geology and optical dating, Institute of Seismological Research, Gandhinagar.
