"""Assemble the source REMES table without reading or modifying files."""

import numpy as np


def prepare(source, goods, energy, region="AT"):
    def basket(products):
        return np.select([products.isin(["p" + x for x in energy]),
                          products.isin(["p" + x for x in goods]),
                          products.eq("pTRAN"), products.eq("pHEA")],
                         ["ENE", "CON", "TRA", "HEA"], default="")
    # Joins and shares are country-local; exclude unrelated regions first.
    frame = source.consumption.loc[(source.consumption.country == region) &
                                   (source.consumption.sector == "HOUS") &
                                   (source.consumption["product"] != "pSER") &
                                   (source.consumption.origin == "Total"),
                                   ["country","product","period","value"]].copy()
    frame["basket"] = basket(frame["product"])
    frame["share_ratio"] = frame.value / frame.groupby(["country","period"],sort=False).value.transform("sum")
    keys = ["country","basket","product","period"]
    for raw, sector, label in ((source.prices,"HOUS","price"), (source.output,"OUTPUT","output"),
                               (source.carbon,"OUTPUT","emissions")):
        rows = raw.loc[(raw.country == region) & (raw.sector == sector) & (raw["product"] != "pSER"),
                       ["country","product","period","value"]].copy()
        rows["basket"] = basket(rows["product"])
        rows = rows.rename(columns={"value":label})
        frame = frame.merge(rows[keys + [label]],on=keys,how="left",sort=False,validate="many_to_one")
    pm = source.pm25.loc[(source.pm25.country == region) & (source.pm25.sector == "OUTPUT") &
                        (source.pm25["product"] != "pSER"),
                        ["country","product","period","value"]].rename(columns={"value":"pollutant_pm25"})
    frame = frame.merge(pm,on=["country","product","period"],how="left",sort=False,validate="many_to_one")
    frame = frame.loc[frame.country == region].sort_values(["period","basket","product"],kind="stable")
    if frame.empty:
        raise ValueError(f"No REMES consumption for {region}")
    columns = ["country","basket","product","period","value","share_ratio","price","output",
               "emissions","pollutant_pm25"]
    if not np.isfinite(frame[columns[4:]].to_numpy(float)).all():
        raise ValueError("Incomplete or nonfinite REMES source joins")
    return frame[columns].reset_index(drop=True)
