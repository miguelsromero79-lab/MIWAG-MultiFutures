"""One background model operation, with thread-safe progress reporting."""

from dataclasses import asdict
import json
from pathlib import Path
import shutil
import tempfile
import threading
import time

from ..run import prepare_aut
from ..equilibrium.model import solve
from ..outputs.snapshot import save
from ..outputs.export import write
from .results import population, read
from .breakdowns import prepare as breakdowns


class Jobs:
    def __init__(self, data, root):
        self.data, self.root = Path(data).resolve(), Path(root).resolve()
        self.lock = threading.Lock()
        self.state = dict(status="idle", message="Ready", history=[], folder=None, revision=None)

        folder = self.root / "Interface/current"
        previous = folder.with_name(".previous")
        if not folder.exists() and previous.exists():
            previous.rename(folder)
        try:
            saved = read(folder)
        except (OSError, ValueError, KeyError, TypeError):
            pass
        else:
            self.state.update(status="complete", message="Saved results ready",
                              history=saved["history"], folder="Interface/current",
                              revision=str((folder / "summary.json").stat().st_mtime_ns))
            if previous.exists():
                shutil.rmtree(previous)

    def status(self):
        with self.lock:
            return {**self.state, "history": list(self.state["history"])}

    def update(self, **values):
        with self.lock:
            self.state.update(values)

    def start(self, max_iter=20, tol=.5):
        folder = self.root / "Interface/current"
        with self.lock:
            if self.state["status"] == "running":
                raise ValueError("A model operation is already running")
            self.state = dict(status="running", message="Preparing AUT/Reference inputs…",
                              history=[], folder=self.state["folder"], revision=self.state["revision"])
        threading.Thread(target=self.work, args=(folder, max_iter, tol), daemon=True).start()
        return self.status()

    def work(self, folder, max_iter, tol):
        started = time.monotonic()
        try:
            setup = prepare_aut(self.data)
            def progress(row):
                with self.lock:
                    self.state["history"].append(asdict(row))
                    self.state["message"] = ("Initial household pass complete" if row.total is None
                        else "Solving model…")
            self.update(message="Solving initial household pass…")
            result = solve(setup, max_iter, tol, progress)
            if not result.converged:
                self.update(status="unconverged", message="Iteration limit reached. Previous saved results retained.")
                return
            state = result.state
            self.update(message="Exporting results…")
            folder.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(prefix=".pending-", dir=folder.parent) as temp:
                pending = Path(temp) / "results"
                save(result, pending, tol, max_iter, time.monotonic() - started)
                write(setup, state, pending)
                (pending / "population.json").write_text(json.dumps(population(setup), allow_nan=False))
                (pending / "breakdowns.json").write_text(json.dumps(breakdowns(setup, state), allow_nan=False))
                read(pending)
                previous = folder.with_name(".previous")
                with self.lock:
                    if folder.exists():
                        folder.rename(previous)
                    try:
                        pending.rename(folder)
                    except OSError:
                        if previous.exists():
                            previous.rename(folder)
                        raise
                    self.state.update(status="complete", message="Results ready",
                                      folder="Interface/current", revision=str(time.time_ns()))
                if previous.exists():
                    shutil.rmtree(previous)
        except Exception as error:
            self.update(status="error", message=str(error))
