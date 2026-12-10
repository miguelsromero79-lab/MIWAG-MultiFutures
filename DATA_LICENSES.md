# Data sources, licences and redistribution status

Initial terms review: 2026-11-29. OECD, EEA and Global Carbon Budget terms
rechecked against official sources: 2026-12-10. This notice applies to the input files listed below
in the working project and its clean release copy, and to project-owned data
and results as specified below. It records the project data licence, source terms
and outstanding checks; it does not certify publication clearance.
No repository-wide code licence overrides third-party data rights. Licence notices,
source citations and applicable restrictions must accompany redistributed extracts.

## Project-owned data and results

**Owner decision (2026-12-10):** the project owner confirms ownership of the two
prepared RDS files listed below and chooses public availability with attribution
for the project's own data and results.

Project-owned data and model results are licensed under the
[Creative Commons Attribution 4.0 International licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/),
[legal code](https://creativecommons.org/licenses/by/4.0/legalcode.en), to the
extent of rights held by the project owners. This covers original project
contributions to prepared model inputs and generated results. It does not
relicense third-party source material or override confidentiality, privacy or
research-access obligations. Files containing such material retain the source
conditions recorded below; unresolved checks must be completed before release.

Users may share and adapt the licensed material, including commercially, without
separate permission, subject to CC BY 4.0. Give appropriate credit, link the
licence, identify modifications and retain supplied attribution, copyright,
licence and disclaimer notices. Do not imply endorsement or impose additional
legal or technical restrictions on the licensed material. No warranties are given.

**Citation:** use the author/creator names, dataset or results title, version,
year and DOI or repository URL supplied with the released dataset. Cite the
specific version used and retain applicable upstream acknowledgements. Final
release-specific creator lists, titles, versions and persistent identifiers
remain to be recorded; none is invented by this notice. A recommended citation
will accompany each release and does not add restrictions beyond CC BY 4.0.

This decision does not publish or upload files. The planned Apache 2.0 code
licence has not been applied by this notice.

## File-to-source register

Paths are relative to `data/`. Detailed schemas and derivations are in
[docs/inputs.md](docs/inputs.md).

| Input files | Provider/source | Applicable terms and publication status |
| --- | --- | --- |
| `Cleaned Data/External/oecd_tax_wages_AUT.csv` | OECD, Labour taxation – OECD comparative country indicators; dataflow `OECD.CTP.TPS:DSD_TAX_WAGES_COMP@DF_TW_COMP(2.1)` | OECD data terms permit redistribution unless dataset-specific or third-party restrictions apply. Confirm extract metadata; retain attribution and pass on its acknowledgement requirement. Do not automatically apply CC BY 4.0 to this extract. |
| `Cleaned Data/External/eea_pm25_concentration_AUT.csv` | Project-derived table from EEA, Burden of disease of air pollution (Countries, NUTS regions and cities) | EEA general reuse policy permits reproduction, adaptation and distribution with acknowledgement and preservation of meaning, subject to specific notices and third-party rights. No restriction preventing reuse of this concentration extract has been identified. Exact edition remains unknown (provenance gap); its specific notice has not been independently verified. |
| `Cleaned Data/External/gcb_co2_AUT.csv` | Global Carbon Project, Global Carbon Budget 2024 national territorial fossil-carbon emissions | Referenced ICOS national dataset uses the ICOS licence, CC BY 4.0. Attribute, link the licence and identify extraction/conversion changes. Exact source revision of the local CSV remains unconfirmed. |
| `Cleaned Data/External/edgar_pm25_AUT.csv` | European Commission, Joint Research Centre; EDGAR v8.1, August 2024 | JRC dataset catalogue explicitly authorises reuse with source acknowledgement under the European Commission reuse notice, subject to individual notices and third-party-right exceptions. The extract records source, selection and units. |
| `Cleaned Data/Unisex_model_data_AUT.rds`; `Cleaned Data/Cleaned Demographic data/POPMultiFutures_AUT.rds` | Prepared MultiFutures model/population tables | Project ownership confirmed by the owner on 2026-12-10. Original project contributions are covered by CC BY 4.0 above; upstream source mapping, rights and disclosure/publication checks remain to be completed before release. |
| `Cleaned Data/Cleaned Economic data/integrated_data_1960_2070.csv`; both preference CSVs under `Cleaned Data/Cleaned Parameters/` | Prepared project economic series and calibrated preferences | Original project contributions are covered by CC BY 4.0 above. File-specific creator attribution, upstream rights and publication checks remain to be confirmed before release. |
| `Exchange Data/Inflow/REMES/Original/REMES_REF.xlsx`; six `REMES-EU_*_reference.csv` files under `Exchange Data/Inflow/REMES/Converted/` | REMES Reference scenario provider | Provider/run attribution, exchange agreement and permission to redistribute remain to be confirmed. A licence for REMES code does not establish rights in its data. |

The six REMES CSVs are the GDP, consumption, prices, total-output,
output-emissions and output-pollutants-PM2.5 files. This register covers all
16 current runtime input files. Larger source files retained only in the working
project are not automatically cleared for publication by this register.

## OECD wage-tax extract

**Citation:** OECD (n.d.), *Labour taxation – OECD comparative country indicators*
[Database], OECD Data Explorer, dataflow version 2.1 as recorded in the local file.
[Database](https://data-explorer.oecd.org/vis?df%5Bag%5D=OECD.CTP.TPS&df%5Bds%5D=DisseminateFinalDMZ&df%5Bid%5D=DSD_TAX_WAGES_COMP%40DF_TW_COMP).
Documentation access: 2026-11-29; original extract download date is unrecorded.

**Terms:** [OECD Terms & Conditions, section 3: Data](https://www.oecd.org/en/about/terms-conditions.html).
These permit copying, adaptation and distribution, including commercial use,
except where additional restrictions apply. Use the dataset citation and retain
the source acknowledgement requirement in downstream licences/sub-licences.
The OECD policy for written publications is not a substitute for these data
terms.

**Dataset metadata check (2026-12-10):** inspected the official dataflow
structure for version 2.1 and the
[Austrian AW100 reference metadata](https://sdmx.oecd.org/public/rest/v2/data/dataflow/OECD.CTP.TPS/DSD_TAX_WAGES_COMP@DF_TW_COMP/2.1/AUT.AV_TW.PT_COS_LB.S_C0.AW100._Z.A?attributes=msd).
No additional redistribution restriction or third-party rights notice was found
in the inspected metadata. The `REC_USE_LIM` field describes methodological
limitations of example-household comparisons and incomplete coverage of taxes,
benefits and public services; it does not state an additional licensing
restriction. Apply OECD's general data terms and the attribution notice below.
The direct series check covered Austria's average tax wedge for a single person
without children earning 100% of average wages (`AW100`). Requests covering all
three local earnings levels returned empty responses, so earnings-level-specific
metadata for `AW67` and `AW167` remain unchecked. This records the scope of the
inspection, not a finding that those series carry different restrictions.
Original download date remains unknown; the metadata review date is not a
substitute for it.

**Local processing:** the supplied extract includes 2015–2024 observations; the
loader selects four columns and the preparation selects Austria, adjusts for
contributions and fits the tax curve. The Austria-only CSV preserves all 30 supplied observations for both the slope
and ceiling calculations, including the final year used in the ceiling calculation.

**Notice to accompany redistribution:** Source: OECD, *Labour taxation – OECD
comparative country indicators*, dataflow
`OECD.CTP.TPS:DSD_TAX_WAGES_COMP@DF_TW_COMP(2.1)`; database link above;
terms checked 2026-12-10 (original download date unknown). Extract: Austria,
2015–2024, AW67/AW100/AW167; selected columns, with source values retained.
Model tax adjustments and fitted curves are project calculations.
Reuse is subject to OECD Data Terms & Conditions, section 3, and any applicable
dataset-specific terms. Users sharing or sublicensing work using these data
must retain the source acknowledgement requirement and require further
sublicensees to do the same. No CC BY licence is assigned to this extract here.

## EEA air-pollution burden-of-disease data

**Citation:** European Environment Agency (n.d.), *Burden of disease of air
pollution (Countries, NUTS regions and cities)* [Database].
[Catalogue](https://www.eea.europa.eu/en/datahub/datahubitem-view/f735fb1c-895d-4ea4-9dd7-fc7fdff6fbc8).
The local processing script records source retrieval on 2026-10-17; the source
edition has not been independently established.

**Terms:** [EEA legal notice](https://www.eea.europa.eu/en/legal-notice/).
EEA's general policy permits reuse, adaptation and distribution of EEA-owned
material with source acknowledgement and preservation of its original meaning.
The current legal notice links to CC BY 4.0, unless otherwise indicated;
dataset-specific conditions and third-party rights still apply where present.
No restriction preventing use or redistribution of this concentration extract
has been identified. The unidentified edition is a provenance gap, not evidence
that permission is missing. The edition-specific notice has not been independently
verified; checking it would establish whether an exception applies, rather than
imply that reuse is prohibited in the meantime. Cite EEA, retain the source and
legal-notice links and identify the extraction described below. Do not imply
EEA endorsement of MIWAG or its estimated relationships.

**Local processing:** project R scripts filter the EEA observations, map country
codes and extract 2010 exposures. Separate regressions produce the coefficient
columns. The minimal CSV contains only Austria's 2010 PM2.5 concentration,
12.6 micrograms per cubic metre, with country/year identifiers. Other pollutants,
countries and fitted coefficients are omitted. Retain this modification notice
when redistributing the extract; do not present the extract as the full EEA database.

**Notice to accompany redistribution:** Source: European Environment Agency,
*Burden of disease of air pollution (Countries, NUTS regions and cities)*;
catalogue and legal-notice links above. Source retrieval date recorded by the
project script: 2026-10-17; exact edition unconfirmed. Project extract: Austria,
2010 PM2.5 concentration only (12.6 micrograms/m³); other observations and
project-fitted coefficients omitted. This is a filtered extract, not the full
EEA database. Preserve this acknowledgement, the source link and the EEA
legal-notice link with each copy. Record the edition as unknown until identified;
retain any additional rights notices or attributions if found in its metadata.
Project modelling does not imply EEA endorsement.

## Global Carbon Budget

**Data citation:** Global Carbon Project (2024), *Supplemental data of Global
Carbon Budget 2024 (Version 1.0)* [Data set],
[doi:10.18160/GCP-2024](https://doi.org/10.18160/GCP-2024).
The archived national v1.0 component has
[PID 11676/mNRkixV0ZZViLvv5ADVGQCtx](https://hdl.handle.net/11676/mNRkixV0ZZViLvv5ADVGQCtx).
The [official national component record](https://meta.icos-cp.eu/objects/mNRkixV0ZZViLvv5ADVGQCtx)
explicitly identifies the ICOS CC BY 4.0 licence. It marks v1.0 as superseded;
this does not require replacing the model's historical input.
Confirm which revision produced the local CSV before treating this component
identifier as its exact provenance.

**Local version check (2026-12-10):** the retained workbook
`data/Raw Data/Global Carbon Budget/National_Fossil_Carbon_Emissions_2024v1.0-3.xlsx`
has SHA-256
`5c33111d2228c9b723e54027444f58eb6a67e249ddb3409c7adf9611f0664a34`.
The official v1.0 record reports
`98d4648b15746595622efbf9003546402b71e735e90454d81fb79a7de9c7ab2a`.
These are different files; this alone does not establish whether their data
values differ. The workbook-to-CSV derivation and precise source revision
remain unverified. Do not describe the local CSV as a verified copy of that
archived component.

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

**Notice to accompany redistribution:** Source: Global Carbon Project (2024),
*Supplemental data of Global Carbon Budget 2024*,
[doi:10.18160/GCP-2024](https://doi.org/10.18160/GCP-2024), national territorial
fossil-carbon emissions; precise local revision unconfirmed.
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Project extract: Austria, 1861–2010, in million tonnes CO2/year; source-to-CSV
conversion is not fully documented. The extraction script filters this CSV
without rescaling; model calculations subsequently rescale to REMES 2010.
Keep source observations distinct from model results. Retain the applicable
source credit, licence and disclaimer notices and identify modifications;
provide the exact component PID once verified. Do not imply source endorsement
or impose legal or technical restrictions on the CC BY material beyond those
permitted by its licence.

ICOS also requests that users inform data providers about publications and
consider acknowledgement or co-authorship where justified by their contribution.
This request is distinct from the attribution and redistribution conditions of
CC BY 4.0; it is not a blanket co-authorship requirement.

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
REMES/concentration baselines. The source workbook is retained in the working
project and omitted from the clean release.

## Additional upstream sources acknowledged in the interface

Added and source documentation checked: 2026-12-04. The project owner identified
the initial four sources for acknowledgement. EU-SILC, HETUS and AGENTA were subsequently confirmed on 2026-12-10. They are upstream references for prepared
project data, rather than four additional runtime files. Their exact mapping to
local files, downloaded editions, selections and transformations remains to be
confirmed. These references do not resolve the upstream rights and publication checks for prepared data above.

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
The project owner confirmed use of scientific-use microdata. Exact releases,
pooled years, countries and estimation specifications remain to be recorded.
The derived profiles are hours of work and employment rate (see the mapping below).

**Terms/status:** scientific-use microdata are governed by the research access
agreement and Eurostat publication guidelines, rather than the general reuse
permission for public aggregate statistics. See the shared conditions below.

### Eurostat EU Statistics on Income and Living Conditions (EU-SILC)

**Citation:** European Commission, Eurostat (n.d.), *EU Statistics on Income and
Living Conditions (EU-SILC)* [Scientific-use microdata].
[Official source](https://ec.europa.eu/eurostat/web/microdata/collections-research/european-union-statistics-on-income-and-living-conditions).
The project owner confirmed this source for labour-productivity age profiles.
Exact reference years, release date, version and DOI remain to be recorded.
Scientific-use access and publication conditions apply (see below).

### Eurostat Harmonised European Time Use Surveys (HETUS)

**Citation:** European Commission, Eurostat (n.d.), *Harmonised European Time
Use Surveys (HETUS)* [Scientific-use microdata].
[Official source](https://ec.europa.eu/eurostat/web/microdata/collections-research/harmonised-european-time-use-surveys).
The project owner confirmed this source for travel-time age profiles. Exact
reference years, release date, version and DOI remain to be recorded.
Scientific-use access and publication conditions apply (see below).

### Age-profile sources and Eurostat scientific-use conditions

Mapping supplied by the project owner in the uploaded calibration table,
confirmed on 2026-12-10. “Yes” indicates a dimension present in that table.

| Age profile | Database | Age | Country | Gender | Education | Children |
| --- | --- | --- | --- | --- | --- | --- |
| Hours of work | EU-LFS | Yes | Yes | Yes | Yes | Yes |
| Employment rate | EU-LFS | Yes | Yes | Yes | Yes | Yes |
| Labour productivity | EU-SILC | Yes | Yes | Yes | Yes | Yes |
| Time to work, public transport | HETUS | Yes | Yes | Yes | Yes | Yes |
| Time to work, private transport | HETUS | Yes | Yes | Yes | Yes | Yes |
| Time to other purposes, public transport | HETUS | Yes | Yes | Yes | Yes | Yes |
| Time to other purposes, private transport | HETUS | Yes | Yes | Yes | Yes | Yes |
| Public spending on education | AGENTA | Yes | No | No | Yes | No |
| Public spending on health | AGENTA | Yes | No | No | No | No |

The owner described pooling several years, econometrically estimating employment
and labour-income profiles, and rescaling with the Ageing Report to construct
MultiFutures economic data. The supplied table identifies labour productivity
with EU-SILC and hours/employment with EU-LFS; the precise construction of labour
income from these inputs remains to be documented. Survey-specific pooling,
weights, estimation and subsequent transformations remain to be recorded.

EU-LFS, EU-SILC and HETUS inputs were scientific-use microdata, not public
aggregate tables. Their access restrictions must not be presented as a ban on
all research results, nor may estimation/rescaling be treated as automatic
publication clearance. No respondent records are authorised for redistribution
by this notice. Published profiles must comply with the applicable access
agreement and [Eurostat publication guidelines](https://ec.europa.eu/eurostat/documents/203647/771732/Guidelines%2Bfor%2Bpublication).
Disclosure/reliability checks for the released fitted profiles remain unverified,
including the treatment of single-year-age LFS profiles.

Source acknowledgements must identify the survey, reference years, release date,
version and DOI where available, and state that responsibility for all conclusions
drawn from the data lies entirely with the authors. The survey citations above
are provisional until those release details are supplied.

### AGENTA European National Transfer Accounts

**Citation:** Istenič, T., Hammer, B., Šeme, A., Lotrič Dolinar, A., & Sambt, J.
(2016). *European National Transfer Accounts*.
[AGENTA data explorer](https://dataexplorer.wittgensteincentre.org/nta/).
This is the citation recommended by the explorer for European NTA.

**Use:** age profiles of public spending on education and health, as specified
in the owner's table above. This is a separate dataset from the Wittgenstein
Centre Human Capital Data Explorer v3. Exact downloaded selections, units and
subsequent rescaling remain to be recorded.

**Terms/status:** the project owner confirmed on 2026-12-10 that AGENTA data
are available for reuse upon citation. Retain the citation and identify
modifications or rescaling; no additional licence is assigned by this notice.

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
data. The current loaders read the four minimal CSVs. Original database files are
retained only in the working project, not in the clean release.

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
