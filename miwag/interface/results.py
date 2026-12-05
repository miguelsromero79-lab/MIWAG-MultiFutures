"""Read saved results within the configured output directory."""

import json
from pathlib import Path

import numpy as np
import pandas as pd


def snapshot(root, name):
    root = Path(root).resolve()
    folder = (root / name).resolve()
    if not folder.is_relative_to(root) or not (folder / "summary.json").is_file():
        raise ValueError("Choose a saved snapshot inside the output directory")
    return folder


def catalogue(root):
    rows = []
    for path in sorted(Path(root).rglob("summary.json")):
        try:
            folder = snapshot(root, str(path.parent.relative_to(root)))
            if all((folder / name).is_file() for name in ("micro.npz", "income.npz", "iterations.csv")):
                rows.append(dict(name=str(folder.relative_to(Path(root).resolve())),
                                 **json.loads(path.read_text())))
        except (OSError, ValueError, TypeError):
            continue
    return rows


def files(folder):
    return sorted(path for group in ("remes", "indicators")
                  for path in (folder / group).glob("*.csv")
                  if path.resolve().is_relative_to(folder.resolve()))


def population(setup):
    """Annual population counts partitioned by employment and education."""
    pop, employed = setup.demo.pop, setup.economy.homes.employed
    if pop.shape != employed.shape or not np.isfinite(employed).all() or np.any((employed < 0) | (employed > 1)):
        raise ValueError("Population requires finite employment fractions between zero and one")
    workers = (pop * employed).sum(axis=(0, 2, 3))
    inactive = pop * (1 - employed)
    ages = np.asarray(setup.demo.grid.ages)
    years = setup.demo.grid.years
    def series(label, values, view):
        return dict(group="population", label=label, unit="Million people", view=view,
                    points=[[int(year), float(values[i]) / 1e6] for i, year in enumerate(years) if 2010 <= year <= 2060])
    rows = [series("Employed", workers, "employment"),
            series("Not employed", inactive.sum(axis=(0, 2, 3)), "employment")]
    groups = (("Ages 0–19", ages < 20),
              ("Ages 20–64", (ages >= 20) & (ages < 65)),
              ("Ages 65+", ages >= 65))
    rows += [series(label, pop[mask].sum(axis=(0, 2, 3)), "age") for label, mask in groups]
    young = series("Ages 0–20", pop[ages <= 20].sum(axis=(0, 2, 3)), "education")
    young["gray"] = True
    adults = pop[ages > 20].sum(axis=(0, 2))
    return rows + [young] + [series(f"Ages 21+ · {skill} education", adults[:, i], "education")
                              for i, skill in enumerate(setup.demo.grid.skills)]


def read(folder):
    summary = json.loads((folder / "summary.json").read_text())
    if not summary.get("converged"):
        raise ValueError("This snapshot did not converge; run again before viewing exports")
    tables = []
    for group, name, key in (("remes", "MIWAG_output_AUT_(Reference).csv", "Variable"),
                              ("indicators", "MIWAG_indicator_AUT_(Reference).csv", "Indicator")):
        frame = pd.read_csv(folder / group / name)
        for (label, unit), rows in frame.groupby([key, "Unit"], sort=False):
            tables.append(dict(group=group, label=label, unit=unit,
                               points=rows[["Year", "Value"]].values.tolist()))
    if (folder / "population.json").is_file():
        tables.extend(json.loads((folder / "population.json").read_text()))
    trace = pd.read_csv(folder / "iterations.csv").astype(object)
    return dict(summary=summary, series=tables,
                breakdowns=json.loads((folder / "breakdowns.json").read_text()) if (folder / "breakdowns.json").is_file() else {},
                history=trace.where(trace.notna(), None).to_dict("records"),
                files=[path.relative_to(folder).as_posix() for path in files(folder)])
