"""Extract the four external database inputs for the AUT/Reference model."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import pandas as pd


def extract(source_data, out_data):
    source_data, out_data = Path(source_data), Path(out_data)
    folder = out_data / "Cleaned Data/External"
    folder.mkdir(parents=True, exist_ok=True)
    records = []

    def save(frame, name, source, selection, unit):
        path = folder / name
        frame.to_csv(path, index=False)
        records.append(dict(
            file=name, rows=len(frame), columns=list(frame.columns), unit=unit,
            source_file=str(source.relative_to(source_data)),
            source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            selection=selection,
        ))

    source = source_data / "Raw Data/OECD Taxes/OECD_TAX_WAGES.csv"
    frame = pd.read_csv(source, dtype=str, keep_default_na=False)
    frame = frame.loc[frame.REF_AREA == "AUT",
                      ["REF_AREA", "INCOME_PRINCIPAL", "TIME_PERIOD", "OBS_VALUE"]]
    assert len(frame) == 30 and not frame.duplicated(["TIME_PERIOD", "INCOME_PRINCIPAL"]).any()
    save(frame, "oecd_tax_wages_AUT.csv", source,
         "AUT; all supplied 2015-2024 observations at AW67/AW100/AW167; original row order and value strings",
         "OBS_VALUE: percentage of labour costs (average tax wedge)")

    source = source_data / "Raw Data/Global Carbon Budget/national_fossil_carbon_territorial_emissions_1850_2023.csv"
    frame = pd.read_csv(source, skiprows=1, converters={"million_tonnes_CO2": float})
    frame = frame.loc[(frame.iso3 == "AUT") & frame.year.between(1861, 2010),
                      ["year", "iso3", "million_tonnes_CO2"]]
    assert len(frame) == 150 and set(frame.year) == set(range(1861, 2011))
    save(frame, "gcb_co2_AUT.csv", source,
         "AUT; 1861-2010, including earliest cohort year and 2010 calibration baseline; no rescaling",
         "million_tonnes_CO2: million tonnes CO2/year")

    source = source_data / "Raw Data/Global Air Pollutant Emissions EDGAR v8.1/EDGAR_PM25_1970_2022.xlsx"
    frame = pd.read_excel(source, sheet_name="TOTALS BY COUNTRY", header=9)
    frame = frame.loc[frame.Country_code_A3 == "AUT",
                      ["Country_code_A3", *[f"Y_{year}" for year in range(1970, 2011)]]]
    assert len(frame) == 1 and frame.notna().all().all()
    save(frame, "edgar_pm25_AUT.csv", source,
         "TOTALS BY COUNTRY sheet; header row 10; AUT; Y_1970 through Y_2010; original wide layout; no unit conversion",
         "Y_1970..Y_2010: Gg PM2.5/year (equivalent to kt/year)")

    source = source_data / "Raw Data/Burden of Disease of Air Pollution/concentration_2010_and_coefficients.csv"
    frame = pd.read_csv(source)
    frame = frame.loc[(frame.country_code == "AUT") & (frame.year == 2010),
                      ["country_code", "year", "PM25_2010_ug_m3"]]
    assert len(frame) == 1 and frame.notna().all().all()
    save(frame, "eea_pm25_concentration_AUT.csv", source,
         "AUT; 2010; only PM2.5 concentration; omit other pollutants and fitted coefficients; no unit conversion",
         "PM25_2010_ug_m3: micrograms per cubic metre")

    manifest = dict(
        extraction_time_utc=datetime.now(timezone.utc).isoformat(), original_download_dates="Not recorded, except EEA retrieval date in local script: 2026-10-17",
        scope="Current AUT/Reference grid: ages 0-100, years 1961-2150, cohorts 1861-2150",
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        pandas_version=pd.__version__,
        legal_notice="../../../DATA_LICENSES.md", files=records,
    )
    (folder / "provenance.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-data", type=Path, required=True)
    parser.add_argument("--out-data", type=Path, required=True)
    args = parser.parse_args()
    extract(args.source_data, args.out_data)
