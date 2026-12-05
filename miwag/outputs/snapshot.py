"""Restore accounting/output inputs from a saved converged Python run."""

from pathlib import Path
import json
from dataclasses import asdict

import numpy as np
import pandas as pd

from ..households.life_types import Micro
from ..government.types import Income, Profiles
from ..equilibrium.model import assemble


def save(result,folder,tol=.5,max_iter=20,seconds=None):
    """Persist the state needed for repeatable export, including convergence status."""
    folder = Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    pd.DataFrame([asdict(row) for row in result.history]).to_csv(folder / "iterations.csv",index=False)
    np.savez_compressed(folder / "micro.npz",**vars(result.state.micro))
    np.savez_compressed(folder / "income.npz",**{
        f"{name}_{axis}":getattr(profile,axis) for name,profile in vars(result.state.income).items()
        for axis in ("period","cohort")})
    summary = dict(country="AUT",converged=result.converged,iterations=len(result.history)-1,
                   error=result.history[-1].total,tolerance=tol,max_iter=max_iter,seconds=seconds)
    (folder / "summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    return summary


def load(setup,folder):
    folder = Path(folder)
    if not json.loads((folder / "summary.json").read_text()).get("converged"):
        raise ValueError("Output snapshot must come from a converged equilibrium run")
    with np.load(folder / "micro.npz") as data:
        micro = Micro(**{name:data[name] for name in Micro.__dataclass_fields__})
    with np.load(folder / "income.npz") as data:
        income = Income(**{name:Profiles(data[f"{name}_period"],data[f"{name}_cohort"])
                            for name in Income.__dataclass_fields__})
    trace = pd.read_csv(folder / "iterations.csv",converters={"used":float})
    # Bequests need not be reconstructed: all income categories were persisted.
    return assemble(setup,micro,income,adjust=float(trace.used.iloc[-1]))
