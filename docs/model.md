# MIWAG model guide

This guide describes the implemented Python AUT/Reference model as inspected on
2026-11-29. MIWAG links household lifecycle consumption, saving, health and
longevity with environmental inputs and fiscal feedback, producing REMES
exchanges and Beyond GDP indicators for MultiFutures. The implemented entry
point is Austria (`AUT`), scenario `Reference`; other countries and scenarios
are not established by this guide. Population and employment profiles are
exogenous, so these results should not be interpreted as an endogenous
population projection or a labour-market-clearing forecast. A definitive MIWAG
research-paper citation and the attribution of its behavioural formulation
remain to be supplied by the model owner.
See [inputs.md](inputs.md) for data and units and [quickstart.md](quickstart.md)
for execution commands.

## Structure and execution

Three economic agents are represented: heterogeneous households, a neoclassical
firm under a small open economy assumption, and government. Demographics,
environmental inputs, medical progress, bequests, macro accounts and equilibrium
coordination support these agents; they are not additional economic agents.

| Module | Responsibility |
| --- | --- |
| `shared` | RDS loading, demographic grids/mortality fitting, economic normalization and productivity |
| `households` | Preference loading/preparation, lifecycle equations/solver, wealth transfers, spending, footprints, aggregation and bequests |
| `firm` | Prepared factor inputs and production/capital/investment calculations |
| `government` | Tax and pension preparation, income transfers, public spending, revenue, debt and budget closure |
| `exchange` | REMES prices, carbon intensities, historical emissions and PM2.5 concentration |
| `macro` | Combines agent aggregates into named annual accounts |
| `equilibrium` | Household passes, accounting assembly, feedback and convergence |
| `outputs` | Snapshot persistence, country indicators and long/wide exchange compilation |

`run.prepare_aut(data)` loads and prepares a named `Setup`. Preparation supplies
fixed population/employment/productivity profiles, policy parameters, consumer
prices, pollution mortality and medical progress. Initial wealth, bequests,
lump-sum transfers and bailouts used for income preparation are zero. Preparing
inputs is not solving equilibrium.

`equilibrium.model.solve(setup)` performs an initial household pass, assembles
spending, aggregates, firm results, government budgets and macro accounts, then
repeats with feedback. `outputs.export.write(setup, result.state, folder)` writes
results; callers using this low-level API must check `result.converged` first.
The CLI enforces that check. API example:

```python
from miwag.run import prepare_aut
from miwag.equilibrium.model import solve
from miwag.outputs.export import write

setup = prepare_aut("data")
result = solve(setup)
if not result.converged:
    raise RuntimeError("Equilibrium did not converge")
write(setup, result.state, "output/Python")
```

## Dimensions and time

The supplied model table covers ages 0–100 and years 1960–2150; preparation uses
1961–2150. Households have three types (source labels 1–3: childless couples,
single mothers, couples with children) and two education groups (`low`, `high`).
Population profiles are exogenous weights; household survival choices do not
replace the supplied population projection.

Period arrays are age × calendar year × household × education. Cohort arrays
are age × birth year × household × education. Goods and energy add a commodity
axis. Cohort/calendar correspondence is `year = birth year + age`. Array
position and actual age differ: decision positions 19 and 22 mean ages 18 and
21. The mortality equation evaluates its age term using the one-based position,
as in Julia. A stored parameter named `retire = 80` must not be interpreted as
an independently implemented retirement policy; employment profiles drive work.

`shared/grids.py` holds out-of-range input years at their boundaries. Conversion
of cohorts to periods substitutes the first complete cohort for earlier birth
cohorts and applies the supplied productivity ratio. The Beyond GDP exporter
instead uses direct cohort diagonals, preserving its separate source convention.

## Household behavior and numerical solution

Each household/education/cohort solves a forward lifecycle with wealth, survival
and modal age as states and three associated shadow prices. Choices include
commodity consumption, energy, private health, work/other travel time and unpaid
work. Market employment and paid-hours profiles are prepared inputs.

Consumption and energy use CES composites. For quantities `q_j`, normalized
weights `w_j` and curvature `rho`, the composite is
`(sum_j w_j q_j^rho)^(1/rho)`, with the geometric-mean limit near zero curvature.
Home production combines energy and unpaid work with energy share 0.2. Flow
utility combines logarithms of consumption and home production per equivalent
consumer, travel and unpaid-work disutility, and a felicity constant. See
`households/choices.py` for the demand and utility equations.

For model age position `a`, modal age `m`, Makeham term `M` and fixed slope
`beta = 0.1`, the lifecycle hazard is:

```text
mu = M + beta * exp(beta * (a - m))
wealth_next = wealth * (1 + after_tax_rate) + disposable_income - expenditure
survival_next = survival * exp(-mu)
mode_next = mode + medical_technology * (public_health + private_health)^health_gain
            + sum(goods * minimum(0, goods_impact))
```

`health_gain = 0.010`; goods impacts are zero in the default calibration.
Private health demand is constrained to be nonnegative and takes public health,
medical technology, price and shadow values into account. PM2.5 enters the
Makeham component through `0.000177 * max(concentration - 4, 0)^0.6627`.
The local threshold-comparison results report exponent 0.662657368012959 and
representative level 0.000177350303133982 for a 4 µg/m³ threshold, consistent
with the rounded code constants. The fit uses log attributable deaths per total
population with country/year fixed effects; it is an in-sample association,
not an independently validated causal exposure-response function. See the
[EEA derivation record](inputs.md#eea-concentration-and-pm25-calibration-d16).
Medical technology starts at 0.050; from time position 20 its recurrence is
`z_next = z * exp(-0.0290) + 0.0290 * 0.370`.

The forward evaluation ends when survival falls below 0.005 or the terminal age
position is reached. The shooting residuals are terminal wealth and the survival
and modal-age shadow prices. SciPy `root(method="hybr")` is attempted first,
then `least_squares`; acceptance requires maximum absolute terminal residual
at most `1e-8`. The capital shadow price is parameterized in logs to remain
positive. This differs from Julia's `RobustMultiNewton` algorithm; equivalence
is established by comparisons, not by identical solver implementation.

Cohorts are solved in order, reusing the previous cohort's root for each
household/education combination. All earlier cohorts copy the first complete
cohort. Source solver-buffer behavior and post-solve wealth/bailout transfers are
preserved. See `households/{lifecycle,solver,model,transfers}.py` for exact rules.

## Firm and economic preparation

Economic preparation normalizes monetary inputs by 2020 GDP per person and
calibrates GDP to REMES in 2015. Productivity is inferred from income, effective
labor and capital/output calibration, with source five-tap causal smoothing and
long-run 1.5% growth. This is not a centered moving average. Wage and interest
series are prepared before household equilibrium feedback.

The small open economy firm uses prepared effective labor `L`, wage `w`, capital
share `alpha`, rate `r` and depreciation `delta`:

```text
Y = w * L / (1 - alpha)
K = alpha * Y / (r + delta)
I[t] = K[t+1] - K[t] + delta * K[t]
```

Default capital share is 0.49411, depreciation 0.05, economic calibration rate
0.08 and household discount rate 0.032. The final investment repeats the previous
value. Firm inputs remain fixed across the current household feedback passes;
this implementation does not impose a domestic wealth-equals-productive-capital
condition. Productive capital and household financial wealth are separate accounts.

## Government, pensions and transfers

Pensions are prepared from earnings accrual and employment profiles, with PAYG
contributions financing aggregate benefits. The default Austrian statutory
accrual is 1.8%; employee/employer contribution constants are 10.25%/12.55%.
Labor taxes are fitted to OECD earnings observations after the source contribution
adjustment. Tax fitting, pensions and employment inputs are fixed during feedback.
VAT and capital-tax constants are 20% and 27.5%. These replicate the source
calibration and do not claim to describe current legislation.

Public education spending follows prepared profiles. Public health spending
responds to modeled mortality relative to the 2010 age baseline, with elasticity
0.20; younger-age and final-age source substitutions are retained. Other public
spending is calibrated in 2015 and scales with output from 2000 onward, including
2000–2014. It is explicitly zero in 1961–1999.
The baseline is calculated before scaling. This supersedes the original Julia
loop-order behavior that left all pre-2015 values at zero; historical Julia parity
results describe the earlier implementation.

Revenue combines labor, capital and consumption taxes. Debt follows the observed
ratio update through 2020, then adjusts toward debt/GDP 0.60 at rate 1/20, with
default deficit adjustment zero. The budget-financing identity is:

```text
lump[t] = (1 + r[t]) * debt[t] + public_spending[t] - taxes[t] - debt[t+1]
```

The household lump-sum transfer has the opposite sign and is allocated across
population at or above each education group's decision position. The terminal
financing value repeats the preceding value. Transfers also include pensions,
support, bequests and bailout financing; see `government/transfers.py` for the
income decomposition.

Active equilibrium bequests use the `"other"` allocation: initial recipients are
high-education households at their decision-entry position. Period receipts are
then normalized to the source giving-side total, which uses household positions
2–3. The alternative lifetime allocation is implemented but is not the default
feedback mode. Zero-flow normalization can retain source NaNs.

## Aggregation and equilibrium

Household spending converts quantities into expenditure and carbon footprints,
then weights period profiles by population. Total consumption includes goods,
energy, health and both travel categories. Savings are successive aggregate
wealth differences, with the final value repeated. Macro accounts combine these
aggregates with firm production/capital/investment and government spending,
taxes and debt; household aggregation and macro assembly remain separate.

Feedback updates bequests, wealth-dependent disposable income, bailouts,
government health costs, lump-sum transfers and a transport adjustment calibrated
to the 2015 REMES transport/GDP ratio. The newly calculated adjustment is applied
to the next household pass. Initial adjustment is 1.

For consecutive passes, convergence uses annual sums:

```text
R = (consumption + energy + health + work_travel + other_travel) / output
tax_error = sum(abs((taxes_new - taxes_old) / output_new))
consumption_error = sum(abs(R_new - R_old))
converged = tax_error + consumption_error < tolerance
```

This source criterion adds components already included in total consumption;
it is retained deliberately for replication. Defaults allow 20 feedback passes
in addition to initialization, with tolerance 0.5. This aggregate criterion is
separate from each household's terminal-residual criterion.

## Outputs, evidence and interpretation limits

Utility and shadow values of wealth, survival and modal age remain internal to
the household solver. They are excluded from returned cohort results and new
saved snapshots, reports and exports. Older snapshots may still contain these
arrays; restoring them ignores those fields.

Exports cover 2010–2060 in five-year steps. REMES contains commodity consumption
and emissions, public spending/debt, financial wealth, productive capital,
investment, saving, labor income and GDP. Beyond GDP contains ten
indicators: disposable income, income ratio, median wealth, employment, low pay,
life expectancy, modal death age, time off, infant mortality and aggregate wealth.
Country files feed long and wide compilations. REMES rounds to four decimals;
indicator precision follows each source indicator.

Source output units and labels are retained, including the median-wealth label
`EUR_2020/yr`. Indicator age slices include ages 17 onward and employment ages
24–63; comments in the original source should not override those implemented
positions. Distribution statistics retain source sorting/median/20–80 group
selection rather than substituting interpolated quantiles. REMES also preserves
its original scaling of emissions rows. Unit/nomenclature review remains open.

Historical AUT/Reference validation, before the government-spending change
described above, found convergence after six feedback passes
(seven household passes including initialization), with final combined error
approximately 0.38324. All six CSVs matched fresh Julia and stored references
exactly as parsed: schemas, labels, ordering and rounded numeric values, with
maximum absolute difference zero. These comparisons describe the earlier model,
not a fresh validation of the current government-spending rule. Byte-identical
CSV formatting is not claimed.
Reproducing those historical comparisons requires the original comparison
reports, validation runners and Julia sources separately.

Validation establishes replication of the agreed run, not scientific validity
of every retained convention or support for other countries/scenarios. Optional
legacy plots, calibration, seed utilities and CLUSTERS exports remain outside the
validated default workflow. Full scientific references, a locked environment,
complete input provenance, interface requirements and final owner review remain
outstanding. Code/data access and publication require the owner's agreement.


## Scientific references

The implementation specifies the equations reproduced above. The following
references identify numerical methods and external datasets; they do not supply
a missing citation for the complete MIWAG theoretical model.

- SciPy, [`root(method="hybr")`](https://docs.scipy.org/doc/scipy/reference/optimize.root-hybr.html)
  and [`least_squares`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html):
  documentation for the two numerical routines invoked by `households/solver.py`.
  Record the installed SciPy version when reproducing a run.
- Database citations for OECD wage-tax data, the Global Carbon Project 2024
  data release, JRC EDGAR v8.1 and the EEA air-pollution burden-of-disease database
  are collected in [Database references](inputs.md#database-references), with
  release identifiers, official links and their relationship to local inputs.
- Friedlingstein et al. (2025), *Global Carbon Budget 2024*, Earth System Science
  Data, 17, 965–1039,
  [doi:10.5194/essd-17-965-2025](https://essd.copernicus.org/articles/17/965/2025/),
  is the accompanying scientific publication, distinct from the database citation.

Outstanding scientific attribution includes the primary MIWAG publication,
origins of the utility and endogenous-health specification, medical-progress
calibration, preference estimates and prepared demographic/economic profiles.
No generic lifecycle or health-economics paper is substituted for a verified
model-specific source. Dataset-level evidence and remaining gaps are recorded
in [inputs.md](inputs.md#provenance-and-reproducibility-gaps).
