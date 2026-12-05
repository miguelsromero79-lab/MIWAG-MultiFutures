# Input data catalogue

This guide describes the implemented Austria (`AUT`), `Reference` workflow as
reviewed on 2026-11-29. Paths below are relative to the directory passed to
`--data` (normally `data/`). It documents the local files and their consumers;
upstream provenance and redistribution rights remain unverified unless stated.
See [model.md](model.md) for equations and [quickstart.md](quickstart.md) for execution.

## Required files

Every file below is read by `prepare_aut`, including the population RDS, although
model preparation uses the separate model RDS. Inputs are not packaged with Python.

| ID | Relative path | Role and reader |
| --- | --- | --- |
| D01 | `Cleaned Data/Unisex_model_data_AUT.rds` | Combined demographic/economic profiles; `shared/io.py`, `shared/demo.py`, `shared/econ.py` |
| D02 | `Cleaned Data/Cleaned Demographic data/POPMultiFutures_AUT.rds` | Population source table loaded by `shared/io.py`; returned as `Sources.pop`, not used by the active preparation pipeline |
| D03 | `Cleaned Data/Cleaned Economic data/integrated_data_1960_2070.csv` | Maps AUT to the country name in the REMES workbook; `shared/econ_load.py` |
| D04 | `Cleaned Data/Cleaned Parameters/preference_parameters_01.csv` | Consumption/energy preferences; `households/load.py`, `households/params.py` |
| D05 | `Cleaned Data/Cleaned Parameters/preference_parameters_transportation.csv` | Household/education transport preferences; same readers |
| D06 | `Cleaned Data/External/oecd_tax_wages_AUT.csv` | Austria-only wage-tax observations; `government/load.py`, `government/taxes.py` |
| D07 | `Exchange Data/Inflow/REMES/Original/REMES_REF.xlsx` | Sheet `Sheet1`: 2015 transport consumption/GDP PPP target; `shared/econ_load.py` |
| D08 | `Exchange Data/Inflow/REMES/Converted/REMES-EU_gdp_reference.csv` | 2015 AUT GDP calibration; `shared/econ_load.py` |
| D09 | `Exchange Data/Inflow/REMES/Converted/REMES-EU_consumption_reference.csv` | Household product consumption; `exchange/load.py` |
| D10 | `Exchange Data/Inflow/REMES/Converted/REMES-EU_prices_reference.csv` | Household product prices; `exchange/load.py` |
| D11 | `Exchange Data/Inflow/REMES/Converted/REMES-EU_total_output_reference.csv` | Product output joined to consumption; `exchange/load.py` |
| D12 | `Exchange Data/Inflow/REMES/Converted/REMES-EU_output_emissions_reference.csv` | Product carbon emissions; `exchange/load.py` |
| D13 | `Exchange Data/Inflow/REMES/Converted/REMES-EU_output_pollutants_pm25_reference.csv` | Product PM2.5 emissions; `exchange/load.py` |
| D14 | `Cleaned Data/External/gcb_co2_AUT.csv` | Austria CO2, 1861–2010; `exchange/load.py`, `exchange/emissions.py` |
| D15 | `Cleaned Data/External/edgar_pm25_AUT.csv` | Austria PM2.5, 1970–2010 (wide CSV); `exchange/load.py`, `exchange/pollutants.py` |
| D16 | `Cleaned Data/External/eea_pm25_concentration_AUT.csv` | Austria 2010 PM2.5 concentration; same readers |

Other pollutant files, initial-seed CSVs, transport-calibration files and
historical exchange outflows are not inputs to the default Python solve.

## Minimal external database inputs

D06 and D14–D16 are now country-specific CSVs in `Cleaned Data/External/`.
The four extracts contain 30 OECD rows, 150 CO2 rows, one wide EDGAR row (41
annual values) and one EEA concentration row. Values and units are preserved;
rescaling and calibration remain in the model code. The final OECD year is
retained because it contributes to the fitted ceiling even though the slope
calculation excludes it. The CO2 extract covers the earliest supplied cohort,
1861, through the 2010 baseline; it is specific to the current AUT grid.

[DATA_LICENSES.md](../DATA_LICENSES.md) provides source citations, legal terms
and modification notices. `Cleaned Data/External/provenance.json` records source
paths, checksums, selections, units and extraction software. To regenerate:

```sh
python tools/prepare_external_inputs.py --source-data /path/to/original/data --out-data data
```

The original database files are not required at runtime. Regeneration requires
obtaining the four original files separately and arranging them at the paths recorded in
`Cleaned Data/External/provenance.json` under the supplied source-data directory.
The source/derivation records below describe those historical originals; the
extraction script remains in `tools/prepare_external_inputs.py`.

## Model RDS: D01

The supplied table has 115,746 rows and 27 columns, covering 1960–2150,
ages 0–100, household labels 1–3, education `low`/`high`, and country `AUT`.
Preparation excludes 1960, giving period axes of 101 ages × 190 years ×
3 households × 2 education groups. Cohorts are birth years (`year - age`).
The grid includes 1861–2150; complete cohorts solved directly start in 1961.

| Fields consumed | Meaning and preparation |
| --- | --- |
| `ctry`, `year`, `age`, `hhtype`, `edu` | Country and ordered profile keys; education axis is explicitly `low`, `high` |
| `pop` | Population weights; identical demographic/economic population is required |
| `lx` | Life-table person-years; adjacent-age ratios determine conditional survival |
| `fertility` | Age-specific fertility; cumulative cohort fertility enters bequest allocation |
| `childrensize` | Dependent-child profile; equivalent consumers are `sqrt(1 + childrensize)` |
| `productivity` | Relative age/education productivity profile |
| `hr_profile` | Hours profile; divided by 4,368 to obtain model time fractions |
| `emp_profile` | Employment profile used as an employment weight/fraction |
| `gdp` | GDP series; code multiplies by one million before normalizing and calibrating to REMES |
| `edu_exp`, `health_exp` | Public spending profiles multiplied by average worker income |
| `consumption_to_gdp`, `debt_to_gdp` | Percentage inputs converted to fractions; public ratios use age 0, household 1, high education rows |

Remaining stored columns are `emp`, `hr`, `labor_supply`, `capital`,
`capital_output_ratio`, `time_work_private`, `time_work_public`,
`time_other_private`, `time_other_public`, and `children_education`.
They are not directly consumed by the active preparation functions.

Each year/household/education group must contain ages 0–100 in order. Years must
be consecutive and ordered. Household order follows source appearance; do not
reorder it independently of the parameter tables. Demographic survival must be
positive and finite; economic profiles must be finite. These are implemented
checks, not a comprehensive validation of every scientific assumption.

## Population RDS: D02

The supplied table has 77,164 rows and 18 columns:
`Country`, `Year`, `Age`, `Sex`, `Pop`, `Lx`, `Fertility`, `HighSkill`,
`Projection`, `Cohort`, `Childlessness`, `ChildrenSize`, `Children_Education`,
`CFR`, `Inheritance`, `Edu`, `prob_partnered`, `prob_same_partner`.
These names differ from D01. Do not substitute this table for D01 or assume
that the demographic schema in the README describes the active model table.

Both RDS files are read with base R via `Rscript --vanilla`. The packaged R helper
preserves supported atomic column types, missing values, column order, and numeric
precision. Unsupported column classes fail; R row names are not imported.

## Economic and preference tables: D03–D05

D03 contains `iso3`, `country_name`, `year`, `hours_worked`, `employment`,
`total_hours`, `real_gdp`, `capital_stock`, `capital_output_ratio`. The current
loader only needs the unique AUT country name at 2015; it does not rebuild D01
from these macro series.

D04 columns are `country`, `parameter`, `good`, `value`. Active parameter names
are `sigma_con`, `sigma_ene`, `delta_con`, `delta_ene`, `alpha_con`, `alpha_ene`.
Goods weights are sorted stably by `good`; duplicate goods fail. CES curvature
is `rho = 1 - 1/sigma`. Missing `sigma_con`/`rho_con` entries are filled with 1,
and missing `delta_con` with 0, with warnings; `rho_con` is not used to set the
returned CES curvature. Repeated scalar parameters retain the last row.
Nonfinite required scalars/weights fail. Reference-good checks use `SERV` and `GSL`.

D05 columns are `country`, `hh`, `edu`, `epsilon_w`, `alpha_w`, `r2_w`,
`epsilon_x`, `alpha_x`, `r2_x`. The four epsilon/alpha columns are used; fit
statistics are not model inputs. Every household/education combination must
exist. The first matching row is selected. A missing country falls back to AUT
with a warning; this does not establish support for another country.

## OECD and REMES schemas: D06–D13

D06 reads `REF_AREA`, `INCOME_PRINCIPAL`, `TIME_PERIOD`, `OBS_VALUE` as strings.
Tax fitting maps earnings codes `AW67`, `AW100`, `AW167` to 0.67, 1, 1.67 times
average earnings. Non-numeric observations are dropped. The source contribution
adjustment is applied before fitting; the last observation year is excluded
from slope fitting. Country fallback is AUT. Other OECD dimensions are not
filtered by the loader: a replacement file must preserve the supplied extract's
selection and provide unique observations for each fitted year/earnings level.

D07 requires `region`, `variable`, and a 2015 column. For the country name from
D03 it selects `Consumption|Households|pTRAN|Total` and `GDP|PPP` and takes their
ratio. D08 uses `country`, `sector`, `period`, `value`, selecting exactly one
`AT`, `GDP`, 2015 observation.

D09 uses `country`, `sector`, `product`, `origin`, `period`, `value`.
D10–D13 use `country`, `sector`, `product`, `period`, `value`. Preparation selects
`AT`, household consumption (`HOUS`) with `origin = Total`, and excludes `pSER`.
Prices use `HOUS`; output/emissions/pollutants use `OUTPUT`. Joins must be
many-to-one and numerically complete. Product names must match `p` plus the
sorted preference goods/energy codes; `pTRAN` and `pHEA` form separate baskets.

Annual values use the nearest REMES period, with the first anchor winning ties.
Goods/energy consumption volumes are spending divided by VAT-inclusive price;
carbon intensities divide emissions by these volumes. Health/travel intensities
use spending as denominator. Zero consumption gives zero intensity. VAT is added
to prepared consumer prices; health/travel base consumer prices are `1 + VAT`.
REMES input unit metadata are not carried in the converted CSV schema; upstream
currency, price base, emissions units, and conversion history need confirmation.

## Historical environment: D14–D16

D14 is a minimal CSV with a standard header and columns `iso3`, `year`, `million_tonnes_CO2`.
AUT years must be unique and the 2010 value nonzero. Historical carbon is rescaled
to the REMES 2010 total and used before 2010, including the cohort footprint
rescaling. Coverage must include the required cohort/calendar years.

D15 is a CSV extracted from the source workbook's `TOTALS BY COUNTRY` sheet
(zero-based header offset 9). It contains one `Country_code_A3 = AUT` row
and `Y_1970` through `Y_2010`. Values are divided
by 1,000 and rescaled to REMES 2010 PM2.5. D16 requires one `country_code = AUT`,
`year = 2010` row with finite nonnegative `PM25_2010_ug_m3`. This concentration
converts the emissions trajectory to micrograms/m³. Years before 1970 retain
1970 PM2.5; years from 2010 use the REMES trajectory. Other pollutant baselines
and coefficient columns from the source table are omitted from D16; the mortality response
coefficients are currently constants in `households/choices.py`.

## Internal units and array conventions

Period profiles use age × year × household × education; cohort profiles replace
year with birth cohort. Product quantities add a final commodity axis. Internal
money is normalized by `econ.scale`, computed as aggregate 2020 GDP (times one
million) divided by aggregate 2020 population across countries present in D01.
The supplied D01 contains AUT only. REMES GDP separately calibrates the 2015 level.
Export routines restore monetary scale; source output labels are preserved.
Hours use the source denominator 4,368; rates are annual fractions internally.
Calendar ages start at zero, while some calibrated parameters are one-based
array positions. See [model.md](model.md) before interpreting age thresholds.

Boundary rules, missing-value behavior, and historical scaling are part of the
replication contract. There is no universal missing-value imputation policy;
do not assume an arbitrary replacement dataset will be repaired automatically.

## Database references

Use the following database citations alongside the local-file identifiers D01–D16.
Links were checked on 2026-11-29; this is the documentation access date, not
necessarily the date on which the model inputs were downloaded.

- **D06 — OECD.** OECD (n.d.). *Labour taxation – OECD comparative country
  indicators* [Database]. OECD Data Explorer. Dataflow
  `OECD.CTP.TPS:DSD_TAX_WAGES_COMP@DF_TW_COMP`, version `2.1` as recorded in the
  supplied extract. [Database record](https://data-explorer.oecd.org/vis?df%5Bag%5D=OECD.CTP.TPS&df%5Bds%5D=DisseminateFinalDMZ&df%5Bid%5D=DSD_TAX_WAGES_COMP%40DF_TW_COMP).
  Local observations cover 2015–2024; selection details are recorded below.
- **D14 — Global Carbon Project.** Global Carbon Project (2024).
  *Supplemental data of Global Carbon Budget 2024 (Version 1.0)* [Data set].
  Global Carbon Project; distributed through the ICOS Carbon Portal.
  [doi:10.18160/GCP-2024](https://doi.org/10.18160/GCP-2024).
  The national component has its own citation: Global Carbon Project (2024),
  *Supplemental data of the Global Carbon Project 2024: National Fossil Carbon
  Emissions 2024 v1.0, 1850–2023* [Data set],
  [persistent identifier](https://hdl.handle.net/11676/mNRkixV0ZZViLvv5ADVGQCtx).
  This identifies the archived v1.0 component, not proof that the local CSV was
  extracted from that exact object. The portal marks it as superseded; retain
  the version used by the model rather than silently replacing it.
- **D15 — EDGAR.** European Commission, Joint Research Centre (2024).
  *Emissions Database for Global Atmospheric Research (EDGAR), Global Air
  Pollutant Emissions, v8.1, 1970–2022*, August 2024 release [Data set].
  [Official database and required source acknowledgement](https://edgar.jrc.ec.europa.eu/dataset_ap81).
  The runtime CSV is extracted from the PM2.5 country-total workbook. This
  release designation is explicitly recorded in the original workbook. The
  [catalogue DOI](https://doi.org/10.2905/JRC.E1ZGQER) supplies a 2026 catalogue
  citation, distinct from the 2024 workbook release; the full citation and reuse
  notice are in [DATA_LICENSES.md](../DATA_LICENSES.md).
- **D16 — EEA.** European Environment Agency (n.d.). *Burden of disease of air
  pollution (Countries, NUTS regions and cities)* [Database].
  [Official data catalogue](https://www.eea.europa.eu/en/datahub/datahubitem-view/f735fb1c-895d-4ea4-9dd7-fc7fdff6fbc8);
  [country/NUTS data viewer](https://discomap.eea.europa.eu/App/AQViewer/index.html?fqn=Airquality_Dissem.ebd.countries_and_nuts).
  The local processing script records retrieval on 2026-10-17 and the supplied
  extract covers 2005–2023. The catalogue lists multiple editions; no exact
  edition is assigned to the local extract without a saved download record.

**Prepared project inputs:** D01–D05 are supplied MultiFutures model, population,
economic and preference tables; D07–D13 are supplied REMES Reference scenario
exchange files. Their complete creator/year/title/version citations cannot be
established from the available records. They should be cited as project-supplied
inputs with the filenames in the required-files table until the providers supply
formal attribution. The generic database citations above do not establish the
upstream sources of these prepared tables.

## Source and derivation records

The records below distinguish identifiers embedded in supplied files from links
checked on 2026-11-29. That review date is not an original download date.

### OECD wage-tax extract: D06

The original OECD source CSV identifies dataflow
`OECD.CTP.TPS:DSD_TAX_WAGES_COMP@DF_TW_COMP(2.1)` and title
“Labour taxation – OECD comparative country indicators”. It contains annual
observations for 2015–2024, measure `AV_TW` (average tax wedge), unit `PT_COS_LB`
(percentage of labour costs), household `S_C0` (single person, no children),
and principal earnings `AW67`, `AW100`, `AW167`; spouse income and civil status
are `_Z`. These dimensions are present in the file, rather than explicitly
filtered by the loader. Retain the extract with these selections. The original
query URL, retrieval date and applicable redistribution terms are not recorded.

### Global Carbon Budget: D14

The first line of the original source CSV explicitly cites Friedlingstein et al.,
*Global Carbon Budget 2024*, the 2024 preprint `essd-2024-519`. The archived
Julia loader repeats that citation. The
[published article](https://essd.copernicus.org/articles/17/965/2025/) is
Friedlingstein et al. (2025), Earth System Science Data, 17, 965–1039,
DOI `10.5194/essd-17-965-2025`; it links the
[2024 data release](https://doi.org/10.18160/GCP-2024).
The article describes national territorial fossil/cement CO2 coverage of
1850–2023, consistent with the local filename. This identifies the cited release
family, but does not verify which workbook revision or extraction produced this
CSV. The original download date and workbook-to-source-CSV conversion remain
unconfirmed. The source-CSV-to-minimal-CSV extraction is now recorded in
`Cleaned Data/External/provenance.json`; the cited ICOS source uses CC BY 4.0.

### EDGAR PM2.5: D15

The original source workbook's `TOTALS BY COUNTRY` header identifies European Commission,
Joint Research Centre, EDGAR v8.1, August 2024, years 1970–2022, compound PM2.5,
and unit Gg. It embeds the
[EDGAR v8.1 dataset URL](https://edgar.jrc.ec.europa.eu/dataset_ap81) and an
instruction to acknowledge that source. The official page confirms the release
coverage and describes country totals in kt/year (numerically equivalent to
Gg/year). The extraction script reads this sheet; the runtime loader reads its minimal CSV.
Preparation divides by
1,000 to obtain million tonnes and rescales to REMES in 2010. Original download date and prior workbook modification history are unrecorded.
The [official catalogue](https://doi.org/10.2905/JRC.E1ZGQER) explicitly authorises
reuse under the European Commission reuse notice, with source acknowledgement
and exceptions for specific notices/third-party rights. See
[DATA_LICENSES.md](../DATA_LICENSES.md) for terms and the full catalogue citation.

### EEA concentration and PM2.5 calibration: D16

The local `BoDAP_PM2.5_regression.R` identifies the European Environment Agency's
[Burden of disease of air pollution: Countries and NUTS regions viewer](https://discomap.eea.europa.eu/App/AQViewer/index.html?fqn=Airquality_Dissem.ebd.countries_and_nuts),
with a recorded retrieval date of 2026-10-17. The viewer could not be fetched
independently during the documentation review. The local `BoDAP_All.csv`
contains years 2005–2023.

The original processing script selects total-sex attributable-death observations, uses annual
exposure for PM2.5/NO2 and SOMO35 for ozone, maps country codes, selects the 2010
exposure and pivots it into the original `concentration_2010_and_coefficients.csv`. It also
writes pooled, country/year fixed-effect regression coefficients. Only the
`PM25_2010_ug_m3` baseline is consumed by the active Python pipeline; the stored
linear coefficient columns are not used. Austria's supplied baseline is
12.6 µg/m³. The script contains a historical `Data/` path spelling; this review
documents its logic and does not claim it was rerun unchanged.

A separate local fit, `BoDAP_PM2.5_threshold4_fit.R`, uses
`BoDAP_PM2.5_with_deaths_30plus.csv`, excludes concentrations at or below 4 µg/m³
and estimates `ln(Value / Population)` against `ln(PM2.5 - 4)` with country/year
fixed effects and country-clustered errors. The saved
`threshold_comparison_results_PM25.csv` reports 463 observations, 27 countries,
18 observed years, exponent 0.662657368012959 and representative level
0.000177350303133982 at threshold 4. These values account for the rounded
constants in `households/choices.py`; the 4 µg/m³ threshold is a modelling
choice. These estimates differ from the linear coefficients stored in D16.
The construction of the age-30+ extract from the original source and its exact
source edition/rights remain unverified. Neither the statistical fit nor this
review establishes a causal response or validates proportional concentration
scaling from emissions.

## Provenance and reproducibility gaps

| Dataset group | Attribution identifiable locally | Still needed |
| --- | --- | --- |
| D01–D02 | Prepared MultiFutures model/population tables | Author, demographic projection edition, upstream datasets, construction scripts, revisions, units and rights |
| D03–D05 | Integrated economic series and calibrated preferences | Source citations, estimation sample/method, calibration version, transformation scripts and rights |
| D06 | CSV identifies OECD dataflow/version, selections and 2015–2024 coverage; see record above | Original query/download, retrieval date and usage conditions |
| D07–D13 | REMES Reference exchange | Provider, run/version, source units, workbook-to-CSV conversion, exchange agreement and rights |
| D14 | Embedded Global Carbon Budget 2024 preprint citation; published counterpart and data DOI identified | Exact source revision, extraction/conversion record, retrieval date and redistribution terms |
| D15 | Workbook identifies JRC, EDGAR v8.1 August 2024, 1970–2022 and Gg; official page checked | Workbook processing history and original download date |
| D16 | EEA viewer and retrieval date recorded in local script; baseline and separate threshold-fit derivations traced above | Source edition, age-30+ extract construction, independent reproduction and rights |

These are documentation gaps, not claims that data lack permission. No license
or redistribution permission is inferred from filenames. Publication remains an
owner decision. For reproducible runs retain the exact input files, code version,
command/settings, software versions, snapshot and comparison reports together.
Automatic input checksums, a locked environment, and complete run provenance are
not currently supplied by the CLI. Snapshot export requires matching input data
and calibration; it does not verify those with input fingerprints.
