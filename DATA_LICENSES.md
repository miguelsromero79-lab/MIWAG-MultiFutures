# Data sources, licences and redistribution status

Terms reviewed: 2026-11-29. This notice applies to the input files listed below.
It records source terms and
outstanding checks; it does not grant permissions or certify publication clearance.
No repository-wide code licence overrides third-party data rights. Licence notices,
source citations and applicable restrictions must accompany redistributed extracts.

## File-to-source register

Paths are relative to `data/`. Detailed schemas and derivations are in
[docs/inputs.md](docs/inputs.md).

| Input files | Provider/source | Applicable terms and publication status |
| --- | --- | --- |
| `Cleaned Data/External/oecd_tax_wages_AUT.csv` | OECD, Labour taxation – OECD comparative country indicators; dataflow `OECD.CTP.TPS:DSD_TAX_WAGES_COMP@DF_TW_COMP(2.1)` | OECD data terms permit redistribution unless dataset-specific or third-party restrictions apply. Confirm extract metadata; retain attribution and pass on its acknowledgement requirement. Do not automatically apply CC BY 4.0 to this extract. |
| `Cleaned Data/External/eea_pm25_concentration_AUT.csv` | Project-derived table from EEA, Burden of disease of air pollution (Countries, NUTS regions and cities) | EEA general reuse policy permits distribution/adaptation with acknowledgement, subject to specific notices and third-party rights. Exact source edition and applicable exceptions remain to be checked. |
| `Cleaned Data/External/gcb_co2_AUT.csv` | Global Carbon Project, Global Carbon Budget 2024 national territorial fossil-carbon emissions | Referenced ICOS national dataset uses the ICOS licence, CC BY 4.0. Attribute, link the licence and identify extraction/conversion changes. Exact source revision of the local CSV remains unconfirmed. |
| `Cleaned Data/External/edgar_pm25_AUT.csv` | European Commission, Joint Research Centre; EDGAR v8.1, August 2024 | JRC dataset catalogue explicitly authorises reuse with source acknowledgement under the European Commission reuse notice, subject to individual notices and third-party-right exceptions. The extract records source, selection and units. |
| `Cleaned Data/Unisex_model_data_AUT.rds`; `Cleaned Data/Cleaned Demographic data/POPMultiFutures_AUT.rds` | Prepared MultiFutures model/population tables | Creator, upstream sources and applicable redistribution rights remain to be confirmed. No open licence is assigned by this notice. |
| `Cleaned Data/Cleaned Economic data/integrated_data_1960_2070.csv`; both preference CSVs under `Cleaned Data/Cleaned Parameters/` | Prepared project economic series and calibrated preferences | Creator, upstream rights and permission to publish remain to be confirmed. |
| `Exchange Data/Inflow/REMES/Original/REMES_REF.xlsx`; six `REMES-EU_*_reference.csv` files under `Exchange Data/Inflow/REMES/Converted/` | REMES Reference scenario provider | Provider/run attribution, exchange agreement and permission to redistribute remain to be confirmed. A licence for REMES code does not establish rights in its data. |

The six REMES CSVs are the GDP, consumption, prices, total-output,
output-emissions and output-pollutants-PM2.5 files. This register covers all
16 current runtime input files. This register does not establish permission to
publish the larger original source files.

## OECD wage-tax extract

**Citation:** OECD (n.d.), *Labour taxation – OECD comparative country indicators*
[Database], OECD Data Explorer, dataflow version 2.1 as recorded in the local file.
[Database](https://data-explorer.oecd.org/vis?df%5Bag%5D=OECD.CTP.TPS&df%5Bds%5D=DisseminateFinalDMZ&df%5Bid%5D=DSD_TAX_WAGES_COMP%40DF_TW_COMP).
Documentation access: 2026-11-29; original extract download date is unrecorded.

**Terms:** [OECD Terms & Conditions, section 3: Data](https://www.oecd.org/en/about/terms-conditions.html).
These permit copying, adaptation and distribution, including commercial use,
except where additional restrictions apply. Use the dataset citation and retain
the source acknowledgement requirement in downstream licences/sub-licences.
Verify exceptions in the dataset metadata before publishing. The OECD policy
for written publications is not a substitute for these data terms.

**Local processing:** the supplied extract includes 2015–2024 observations; the
loader selects four columns and the preparation selects Austria, adjusts for
contributions and fits the tax curve. The Austria-only CSV preserves all 30 supplied observations for both the slope
and ceiling calculations, including the final year used in the ceiling calculation.

## EEA air-pollution burden-of-disease data

**Citation:** European Environment Agency (n.d.), *Burden of disease of air
pollution (Countries, NUTS regions and cities)* [Database].
[Catalogue](https://www.eea.europa.eu/en/datahub/datahubitem-view/f735fb1c-895d-4ea4-9dd7-fc7fdff6fbc8).
The local processing script records source retrieval on 2026-10-17; the source
edition has not been independently established.

**Terms:** [EEA legal notice](https://www.eea.europa.eu/en/legal-notice/).
General EEA reuse includes reproduction, adaptation and distribution with source
acknowledgement and preservation of meaning. Its CC BY reference and general
permissions are subject to dataset-specific conditions and third-party rights.
Confirm the applicable notice for the downloaded edition. Do not imply EEA
endorsement of MIWAG or its estimated relationships.

**Local processing:** project R scripts filter the EEA observations, map country
codes and extract 2010 exposures. Separate regressions produce the coefficient
columns. The minimal CSV contains only Austria's 2010 PM2.5 concentration,
12.6 micrograms per cubic metre, with country/year identifiers. Other pollutants,
countries and fitted coefficients are omitted. Retain this modification notice
when redistributing the extract; do not present the extract as the full EEA database.

## Global Carbon Budget

**Data citation:** Global Carbon Project (2024), *Supplemental data of Global
Carbon Budget 2024 (Version 1.0)* [Data set],
[doi:10.18160/GCP-2024](https://doi.org/10.18160/GCP-2024).
The archived national v1.0 component has
[PID 11676/mNRkixV0ZZViLvv5ADVGQCtx](https://hdl.handle.net/11676/mNRkixV0ZZViLvv5ADVGQCtx).
Confirm which revision produced the local CSV before treating this component
identifier as its exact provenance.

**Scientific reference:** Friedlingstein et al. (2025), *Global Carbon Budget
2024*, Earth System Science Data, 17, 965–1039,
[doi:10.5194/essd-17-965-2025](https://doi.org/10.5194/essd-17-965-2025).

**Terms:** [ICOS Data Licence](https://www.icos-cp.eu/data-services/data-portal/data-licence),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Redistribution and adaptation are permitted under the licence. Retain attribution,
the source DOI/PID and licence link; indicate modifications and do not impose
additional restrictions on the licensed material or imply endorsement.

**Local processing:** territorial national emissions are supplied as a CSV with
columns `year`, `iso3`, `million_tonnes_CO2`; the original conversion procedure is
not recorded. The minimal CSV selects Austria for 1861–2010 (earliest cohort year through
calibration baseline), with no rescaling. Runtime code rescales historical
emissions to the REMES 2010 total. Preserve original units and distinguish source observations
from model-rescaled results.

## EDGAR v8.1 air-pollutant emissions

**Citation:** European Commission, Joint Research Centre (2024), *Emissions
Database for Global Atmospheric Research (EDGAR), Global Air Pollutant Emissions,
v8.1, 1970–2022*, August 2024 release [Data set].
[Release page and conditions of use](https://edgar.jrc.ec.europa.eu/dataset_ap81).

**Terms/status:** the [official JRC catalogue record](https://doi.org/10.2905/JRC.E1ZGQER)
explicitly assigns the European Commission reuse notice to the air-pollutant time
series and lists unrestricted anonymous access. Reuse is authorised with source
acknowledgement, subject to individual notices and third-party-right exceptions.
The [Commission legal notice](https://commission.europa.eu/legal-notice_en)
uses CC BY 4.0 for EU-owned content unless otherwise indicated and requires
appropriate credit and identification of changes. Preserve the dataset-specific
reuse notice; this document does not independently relicense third-party works.
The reference to underlying IEA data does not itself establish a ban on reusing
these published EDGAR PM2.5 totals. The release page requires a link to EDGAR
v8.1; co-authorship is appreciated rather than stated as mandatory.

**Catalogue citation:** Crippa, M.; Guizzardi, D.; Pagani, F.; Banja, M.;
Muntean, M.; Schaaf, E.; Becker, W.; Monforti Ferrario, F.; Quadrelli, R.;
Risquez Martin, A.; Grassi, G.; Rossi, S.; Brandao De Melo, J.;
Jacome Felix Oom, D.; Branco, A.; San-Miguel, J.; Vignati, E. (2026).
*EDGAR v8.1 Global Air Pollutant Emissions*. European Commission, Joint Research
Centre [Dataset]. [doi:10.2905/JRC.E1ZGQER](https://doi.org/10.2905/JRC.E1ZGQER).
The current catalogue citation year 2026 is distinct from the August 2024 release
designation embedded in the source workbook; retain both.

**Local processing:** the extraction script reads the source workbook's
`TOTALS BY COUNTRY` sheet and selects Austria and `Y_1970`–`Y_2010` without
changing the Gg/year units. The CSV retains a single wide-format country row.
At runtime the existing model converts Gg to million tonnes and rescales to the
REMES/concentration baselines. Reproducing the extract requires obtaining the
source workbook separately.

## Additional upstream sources acknowledged in the interface

These four sources are upstream references for prepared project data, rather
than four additional runtime files. Their exact mapping to
local files, downloaded editions, selections and transformations remains to be
confirmed. These references do not resolve the prepared-data rights gaps above.

### Wittgenstein Centre Explorer for Global Human Capital (v3)

**Source:** Wittgenstein Centre for Demography and Global Human Capital,
*Human Capital Data Explorer*, version 3.
[Official data explorer](https://dataexplorer.wittgensteincentre.org/wcde-v3/).

**Suggested scientific citation:** K.C., S., Dhakad, M., Potancokova, M.,
Adhikari, S., Yildiz, D., Mamolo, M., Sobotka, T., Zeman, K., Abel, G.,
Lutz, W., and Goujon, A. (2024). *Updating the Shared Socioeconomic Pathways
(SSPs) Global Population and Human Capital Projections*. IIASA Working Paper
WP-24-003, Laxenburg, Austria.
[Working paper](https://pure.iiasa.ac.at/19487/).
This is the citation recommended by the explorer. The currently accessible v3
page describes version 3.3; the precise v3 revision used locally is unconfirmed.

**Terms/status:** retain the source and scientific citation. The data licence
applicable to the actual downloaded release has not been verified; confirm that
release's terms before redistribution. The licence of an R package used to
access the explorer does not establish a licence for the underlying data.

### Eurostat population projections

**Citation:** European Commission, Eurostat (n.d.), *Population projections*
[Database].
[Official database](https://ec.europa.eu/eurostat/web/population-demography/population-projections/database).
The projection round, table codes, scenarios and retrieval date used in the
prepared project tables remain to be identified; no specific round is assumed.

**Terms/status:** the [Eurostat copyright and reuse notice](https://ec.europa.eu/eurostat/help/copyright-notice)
authorises reuse of published statistical data with source acknowledgement,
subject to individual notices and exceptions. Retain the relevant dataset codes,
edition, selections and modification details with any extract.

### Eurostat Labour Force Survey (EU-LFS)

**Citation:** European Commission, Eurostat (n.d.), *Employment and unemployment
(Labour Force Survey)* [Database].
[Official database](https://ec.europa.eu/eurostat/web/lfs/database).
Exact tables or microdata releases, years, selections and local processing remain
to be documented.

**Terms/status:** published aggregate statistics follow the
[Eurostat copyright and reuse notice](https://ec.europa.eu/eurostat/help/copyright-notice),
subject to dataset-specific exceptions. Scientific-use or confidential microdata
have separate [access conditions](https://ec.europa.eu/eurostat/web/microdata/overview);
public aggregate-data reuse permissions do not establish permission to redistribute
such microdata. Confirm which form of EU-LFS data was used locally.

### Ageing Report 2024

**Citation:** European Commission, Directorate-General for Economic and Financial
Affairs (2024), *2024 Ageing Report: Economic and Budgetary Projections for the
EU Member States (2022–2070)*, European Economy, Institutional Paper 279,
April 2024. [doi:10.2765/022983](https://doi.org/10.2765/022983).
[Official report and supporting downloads](https://economy-finance.ec.europa.eu/publications/2024-ageing-report-economic-and-budgetary-projections-eu-member-states-2022-2070_en).

**Terms/status:** the report's legal notice authorises reuse with source
acknowledgement under Commission Decision 2011/833/EU; material outside EU
copyright requires permission from its rights holders. Confirm any specific terms
on the supporting tables actually used. The exact annex/workbook, country series
and transformations incorporated into project inputs remain unconfirmed.

## Minimal extracts and publication

A smaller CSV is still an extract or adaptation of its source. File format,
column removal, aggregation or a new filename does not automatically extinguish
copyright, database rights or licence obligations. This notice documents those
obligations; it cannot replace permission where permission is required.

For each proposed minimal extract, retain the source citation/version and licence
notice, document selected countries/years/columns and conversions, and preserve
a reproducible extraction procedure separately. Compare prepared model inputs
and outputs before replacing existing files. When redistribution remains
unresolved, supply source-download and preparation instructions instead of the
data. The current loaders read the four minimal CSVs. Extraction requires the
original database files separately.

### Reproduce the extracts

Run from the project root with pandas and openpyxl installed:

```sh
python tools/prepare_external_inputs.py --source-data data --out-data data
```

For a clean release whose raw source files are stored separately:

```sh
python tools/prepare_external_inputs.py --source-data /path/to/original/data --out-data data
```

The source root must contain the original four files at the paths recorded in
`data/Cleaned Data/External/provenance.json`. The script is an extractor, not a
downloader. Consult the official database links above to obtain original data;
original download dates are unknown except for the EEA script's recorded retrieval.
The manifest records the extraction timestamp, input/output SHA-256 hashes,
script hash, pandas version, schemas, units and selections. Reproducing exact
hashes requires the recorded source files and compatible software; source hashes
identify local artifacts and do not prove upstream authenticity.

The CSVs contain source values with country/year/column filtering only; no new
model fitting or rescaling is performed by this extraction script. Keep this
notice and the manifest with the CSVs. Data source attribution and reuse
conditions remain applicable to the extracts. Rights/provenance checks for
prepared project tables and REMES inputs are unaffected by this change.
