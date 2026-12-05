"""Shared output schema and population aggregation."""

import pandas as pd


YEARS = tuple(range(2010,2061,5))
MONEY = "billion EUR_2020/yr"


def total(values,pop):
    return (values * pop).sum(axis=(0,2,3))


def frame(rows,key):
    return pd.DataFrame(rows,columns=["Model","Scenario","Region",key,"Unit","Year","Value"])


def household_name(name):
    suffix = (name[:-2] + "|" + ("Imported" if name[-2:] == "_I" else "Domestic")
              if "_" in name else name + "|Total")
    return "Consumption|Households|p" + suffix


def carbon_name(name):
    return "Output|Emissions|p" + (name[:-2] if "_" in name else name)
