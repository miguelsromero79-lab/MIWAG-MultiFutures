# Python quick-use guide

The current workflow runs Austria (`AUT`), scenario `Reference`, using the supplied
`data/` folder. Start with the browser interface below.

## Install

Requirements: Python 3.11 or later and `Rscript` on PATH. Production loading uses
base R `readRDS()`; Julia and extra R packages are needed only for original-model
validation, not normal Python runs.

Install Python 3.11 or later and R before continuing. Ensure their commands are
available in your terminal. Download or clone the complete project from GitHub,
including the required `data/` folder, and open a terminal in its root directory
(the folder containing `pyproject.toml`).

On macOS/Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
Rscript --version
miwag --help
```

On Windows PowerShell, create and activate the environment with:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install .
Rscript --version
python -m miwag --help
```

`python -m pip install .` installs NumPy, pandas, SciPy, and openpyxl. The package includes
its R helper. Input data are kept separately in the project `data/` directory;
they are not embedded in the Python package.

## Run through the browser interface

With the environment activated, run:

```sh
python -m miwag serve --data data --out output --open-browser
```

The browser opens at `http://127.0.0.1:8765`. If it does not open automatically,
enter that address manually. Keep the terminal running while using the interface.

1. Click **Run**. Preparation and individual household solves may take time.
2. Wait for **Results ready**, then explore the charts and tables and download the
   REMES and Beyond GDP CSV files.

A successful, converged run creates `output/Interface/current/`, with CSV files in its `remes/`
and `indicators/` subfolders. Browser downloads go to your browser's download location.
Each new interface run overwrites the current run; copy its folder elsewhere first
if you want to preserve it. Only a completed, converged run is available for viewing
and downloading. If the iteration limit is reached, no new results are saved;
previous results, if present, remain available.

Browser refresh reconnects to an active operation; closing the browser does not
stop it. Press **Ctrl+C** in the terminal to stop the server and any active work.
After restarting the server, run the model again to view results in the interface;
previous snapshots can also be exported using the command below. Partial solves
cannot resume. Use `--port 8766` if the default port is occupied.

## Run Austria / Reference from the terminal

```sh
miwag run --data data --out output/Python
```

The equivalent module command is:

```sh
python -m miwag run --data data --out output/Python
```

The command prepares inputs, solves equilibrium, saves a snapshot, and exports
the two country files and four compiled files. It prints progress after each
complete household pass. Runtime depends on the machine and convergence.

Defaults are at most 20 feedback passes and tolerance `0.5`.
`--max-iter` and `--tol` can change those settings. An iteration-limit result returns exit code 1, saves
its unconverged snapshot, and does not export country/compilation files.

## Output layout

```text
output/Python/
├── summary.json
├── iterations.csv
├── micro.npz
├── income.npz
├── remes/
│   ├── MIWAG_output_AUT_(Reference).csv
│   ├── MIWAG_to_REMES_reference_Reference_Emissions.csv
│   └── MIWAG_to_REMES_reference_Reference_wider_Emissions.csv
└── indicators/
    ├── MIWAG_indicator_AUT_(Reference).csv
    ├── MIWAG_to_BeyondGDP_reference_Reference.csv
    └── MIWAG_to_BeyondGDP_reference_Reference_wider.csv
```

The long files contain Model, Scenario, Region, Variable/Indicator, Unit, Year,
and Value. Wide files use year columns. Export labels, units, and rounding follow the
existing REMES and Beyond GDP exchange formats.

## Export a completed snapshot

```sh
miwag export --data data --snapshot output/Python --out output/Reexport
```

This restores the saved micro and income arrays and recomputes accounting and
exports without solving households again. It requires a converged `summary.json`
and the same input data/calibration used for that snapshot. A completed snapshot
can be reused after restarting Python. Interrupted household solves are not
resumed by this command.

All paths are relative to the current directory unless absolute paths are used.
Use a separate output directory for each run to keep snapshots/results together.

## Further documentation

See [model.md](model.md) for the model formulation and [inputs.md](inputs.md) for
input files, schemas and provenance. The model guide summarises historical
validation and its limits. Original validation artifacts and development tests
are no longer included in this workspace.
