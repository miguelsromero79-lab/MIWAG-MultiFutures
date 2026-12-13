**Program objective**
The MIWAG model generates economic results for the MultiFutures project. The
Python workflow produces REMES and Beyond GDP outputs for Austria's Reference
scenario. The original Julia code and notebook are available in the development
archive. The `data/` folder contains the inputs required to run the model.

A local browser interface is available with `miwag serve --data data --out output`.
Open `http://127.0.0.1:8765` to run, restore, explore and download results.

The code in this repository is licensed under the [Apache License 2.0](LICENSE).
Third-party datasets are subject to their respective terms. See [data sources and licences](DATA_LICENSES.md) for attribution and reuse conditions.

To cite the MIWAG repository, use its Zenodo DOI [10.5281/zenodo.25138100](https://doi.org/10.5281/zenodo.25138100).

**Python quick start**

Install Python >=3.11 and R on each computer. Ensure `Rscript` is on PATH
(on Windows, add the folder containing `Rscript.exe` to PATH and reopen the
terminal). Check with `Rscript --version`; no additional R packages or Julia
installation are needed for normal Python runs.

The interface and model also require these Python packages: **NumPy, pandas,
SciPy and openpyxl**. The `pip install .` command below installs the program
and all four packages automatically into the local environment; you do not
need to install them individually. Internet access is normally needed during
installation to download the packages. Complete this setup on each computer
before running calculations through the interface.

Keep the complete project, including `data/`, on each computer. Open a terminal
in the project folder containing `pyproject.toml`. Create the environment locally
on each computer; do not copy `.venv` between macOS and Windows.

**One-time setup on macOS (Terminal)**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install .
```

**One-time setup on Windows (PowerShell)**

PowerShell is a Windows terminal application. Run the commands below in
PowerShell, not inside Python or R.

1. If the project was supplied as a ZIP file, extract it first.
2. Open **File Explorer** and navigate into the extracted project folder.
   You should see `pyproject.toml`, `README.md`, `miwag` and `data` inside it.
3. Click the **address bar** at the top of File Explorer (not the search box).
   Type `powershell` and press **Enter**. A PowerShell window opens in that
   project folder. Keep this window open for the following commands.
4. Check that Python and R are available. Copy each line below into PowerShell
   and press **Enter** after each one:

```powershell
python --version
Rscript --version
```

Python must be version 3.11 or newer. If either command is not recognised,
install the required program and ensure its command is on PATH, then close
PowerShell and open it again using step 3. For R, PATH must include the folder
containing `Rscript.exe`.

5. Create the Python environment by entering this line and pressing **Enter**:

```powershell
python -m venv .venv
```

Wait until the PowerShell prompt returns. A `.venv` folder is created inside
the project folder.

6. Install the program and its Python dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install .
```

Wait for installation to finish and the prompt to return before continuing.
The final dot in `install .` is required: it means the current project folder.

**Copy only the command text inside the code boxes.** Do not copy the word
`powershell`, the triple backticks, or a terminal prompt such as `PS C:\...>`.
If a command reports an error, stop and copy the complete error message when
requesting help.

**Start the interface whenever needed**

Open a terminal in the project folder and use the command for your computer.
These commands use the environment directly, so activation is unnecessary.

macOS:

```sh
.venv/bin/python -m miwag serve --data data --out output --open-browser
```

Windows: open PowerShell in the project folder using steps 2–3 above, then
paste this command and press **Enter**. After the one-time setup, this is the
only command needed to start the interface:

```powershell
.\.venv\Scripts\python.exe -m miwag serve --data data --out output --open-browser
```

The interface opens at `http://127.0.0.1:8765`; enter that address manually if
the browser does not open. Keep the terminal running while using the interface.
Press **Ctrl+C** in the terminal to stop it, and run the same start command
again next time. If port 8765 is occupied, add `--port 8766` and use
`http://127.0.0.1:8766`. Each computer runs its own local interface and model.
Closing the browser alone does not stop the server. You do not need to recreate
the environment or reinstall the program each time you open the interface.

To run the model directly in the terminal instead, replace
`serve --data data --out output --open-browser` with
`run --data data --out output/Python` in the appropriate command above.

See [the quick-use guide](docs/quickstart.md) for saved-snapshot exports and output
files, [the input catalogue](docs/inputs.md) for required datasets and provenance
gaps, [the model guide](docs/model.md) for equations and equilibrium, and
[the coverage audit](docs/coverage.md) for remaining Julia utilities.

The demographic database contains the following information


| Column name   | Explanation                                                                    |
|:--------------|:-------------------------------------------------------------------------------|
| Country       | Country = EU-27 + NOR                                                          |
| Year          | Year = {1960,...,2150}                                                         |
| Age           | Age  = {0,...,100}                                                             |
| Skill         | Skill = {Low=1, High=2}                                                        |
| HHtypes       | Household Types = {1=childless couples, 2=single mon, 3=couples with children} |
| Pop           | Population size by age, skill, and household type                              | 
| Lx            | Person-years lived by age, skill, and household type                           |
| Fertility     | Age-specific fertility rate                                                    |
| HighSkill     | Fraction with high skill                                                       |
| Projection    | Eurostat Population Projection used                                            |
| Cohort        | Birth cohort                                                                   |
| Childlessness | Fraction of childless women                                                    |
| ChildrenSize  | Conditional number of children on having at least one                          |


**Program structure**

The main runtime and archived development folders are:

```text
MULTIFUTURES Program/
├── README.md
├── IMPLEMENTATIONS.md
├── pyproject.toml
├── launch.py                         # Starts the local browser interface
├── miwag/                            # Python model, CLI and interface
├── docs/                             # Input/model guides, quick start and coverage
├── notebooks/
│   └── MIWAG_python.ipynb             # Active Python notebook
├── development_archive/              # Not required for Python execution
│   ├── README.md                     # Contents and restoration instructions
│   ├── src/                          # Original Julia model
│   ├── notebooks/                    # Julia notebook and Housekeeping.jl
│   └── tests/                        # All development tests and validation runners
├── data/                             # Runtime inputs and reference exchange files
└── output/                           # Results, snapshots and validation evidence
```

See [the development archive](development_archive/README.md) for restoration
instructions before rerunning historical validation commands.

`data/Cleaned Data/` holds the prepared demographic, economic, and parameter
inputs. `data/Exchange Data/` holds incoming and outgoing REMES exchange data.
`data/Intermediate Data/` holds calibration data and initial model seeds, while
`data/Raw Data/` holds the retained source datasets.

**Julia reference execution notes**

The archived Julia notebook uses `development_archive/notebooks/Housekeeping.jl`
and `development_archive/src/00_Main.jl`. Restore their original layout before
using the historical execution workflow. Julia packages and R support
through `RCall` are required for that reference workflow. Production Python uses
Rscript only for RDS loading and does not require Julia.

**Credits**

The MIWAG–MULTIFUTURES economic model and program were developed by:

| Author | Affiliation | Contact |
| --- | --- | --- |
| [Miguel Sánchez-Romero](https://iiasa.ac.at/staff/miguel-sanchez-romero) | IIASA | [sanchez@iiasa.ac.at](mailto:sanchez@iiasa.ac.at) |
| [Ibrahim Tahri](https://iiasa.ac.at/staff/ibrahim-tahri) | IIASA | [tahri@iiasa.ac.at](mailto:tahri@iiasa.ac.at) |
| [Ha (Kimi) Vu](https://iiasa.ac.at/staff/kimi-vu) | IIASA | [vuhadieu@iiasa.ac.at](mailto:vuhadieu@iiasa.ac.at) |
| [Michael Kuhn](https://iiasa.ac.at/staff/michael-kuhn) | IIASA | [kuhn@iiasa.ac.at](mailto:kuhn@iiasa.ac.at) |

**IIASA:** International Institute for Applied Systems Analysis, Laxenburg, Austria.
