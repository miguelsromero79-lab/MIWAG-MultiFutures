"""Write country outputs and invoke the two requested compilation routines."""

from pathlib import Path

from . import remes, indicators
from .compile import remes as compile_remes, beyond as compile_beyond


def write(setup,state,folder,iteration="reference",scenario="Reference",country="AUT",emissions=True):
    folder = Path(folder)
    rfolder,ifolder = folder / "remes",folder / "indicators"
    rfolder.mkdir(parents=True,exist_ok=True)
    ifolder.mkdir(parents=True,exist_ok=True)
    remes.generate(setup,state,country,scenario,emissions=emissions).to_csv(
        rfolder / f"MIWAG_output_{country}_({scenario}).csv",index=False)
    indicators.generate(setup,state,country,scenario).to_csv(
        ifolder / f"MIWAG_indicator_{country}_({scenario}).csv",index=False)
    return (*compile_remes(rfolder,rfolder,iteration,scenario,emissions),
            *compile_beyond(ifolder,ifolder,iteration,scenario))
