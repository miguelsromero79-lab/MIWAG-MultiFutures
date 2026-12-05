"""Command-line workflow for the validated AUT/Reference model."""

import argparse
from pathlib import Path
import sys
import time

import numpy as np

from .run import prepare_aut
from .equilibrium.model import solve
from .outputs.snapshot import load,save
from .outputs.export import write


def main(argv=None):
    parser = argparse.ArgumentParser(prog="miwag",description="Run the validated Austria Reference model.")
    commands = parser.add_subparsers(dest="command",required=True)
    run = commands.add_parser("run",help="Solve equilibrium, save a snapshot, and export results")
    export = commands.add_parser("export",help="Export an existing converged snapshot without solving again")
    for command in (run,export):
        command.add_argument("--data",type=Path,default=Path("data"),help="Project data directory")
        command.add_argument("--out",type=Path,default=Path("output/Python"),help="Destination directory")
    run.add_argument("--max-iter",type=int,default=20,help="Maximum feedback passes after initialization")
    run.add_argument("--tol",type=float,default=.5,help="Source equilibrium tolerance")
    export.add_argument("--snapshot",type=Path,required=True,help="Directory with saved micro, income, and status")
    serve = commands.add_parser("serve",help="Open the local browser interface")
    serve.add_argument("--data",type=Path,default=Path("data"))
    serve.add_argument("--out",type=Path,default=Path("output"),help="Snapshot search and run output root")
    serve.add_argument("--port",type=int,default=8765)
    serve.add_argument("--open-browser",action="store_true",help="Open the interface in the default browser")
    args = parser.parse_args(argv)
    if args.command == "serve":
        if not 0 <= args.port <= 65535:
            parser.error("--port must be between 0 and 65535")
        from .interface.server import serve as start_server
        try:
            start_server(args.data,args.out,args.port,open_browser=args.open_browser)
            return 0
        except OSError as error:
            print(f"MIWAG: {error}",file=sys.stderr)
            return 1
    if args.command == "run" and (args.max_iter < 0 or not np.isfinite(args.tol) or args.tol <= 0):
        parser.error("--max-iter must be nonnegative and --tol must be positive and finite")
    start = time.monotonic()
    try:
        if args.command == "export" and not (args.snapshot / "summary.json").is_file():
            raise FileNotFoundError(f"Missing snapshot summary: {args.snapshot / 'summary.json'}")
        print("Preparing AUT/Reference inputs...",flush=True)
        setup = prepare_aut(args.data)
        if args.command == "run":
            def progress(row):
                if row.total is None:
                    print("Initial household pass complete.",flush=True)
                else:
                    print(f"Iteration {row.index}: error={row.total:.8g}",flush=True)
            result = solve(setup,args.max_iter,args.tol,progress)
            save(result,args.out,args.tol,args.max_iter,time.monotonic()-start)
            if not result.converged:
                print(f"Iteration limit reached. Unconverged snapshot saved in {args.out}.",file=sys.stderr)
                return 1
            state = result.state
        else:
            state = load(setup,args.snapshot)
        files = write(setup,state,args.out)
        for file in files:
            print(file,flush=True)
        print(f"Completed in {time.monotonic()-start:.1f} seconds.",flush=True)
        return 0
    except (OSError,ValueError,RuntimeError,FloatingPointError) as error:
        print(f"MIWAG: {error}",file=sys.stderr)
        return 1
