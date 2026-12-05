"""Start the local MIWAG interface with the project environment and data."""

from pathlib import Path
import os
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    environment = root / ".venv"
    python = environment / "bin/python"
    if python.is_file() and Path(sys.prefix).resolve() != environment.resolve():
        os.execv(str(python), [str(python), str(root / "launch.py"), *sys.argv[1:]])

    from miwag.cli import main

    raise SystemExit(main(["serve", "--open-browser", "--data", str(root / "data"),
                           "--out", str(root / "output"), *sys.argv[1:]]))
