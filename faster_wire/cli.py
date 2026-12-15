"""Command line: list the experiments and run any of them.

    faster-wire list
    faster-wire run <name>        e.g.  faster-wire run total
    faster-wire run all

Each run happens in a fresh temporary copy of the experiments, so scripts that
write files (like the chip generator) never touch the installed package.
"""
import os, runpy, shutil, sys, tempfile
from importlib.resources import files

FOLDERS = {"wire": "faster_wire.wire", "robot": "faster_wire.robot",
           "superconducting": "faster_wire.superconducting"}
NEEDS_TOOLS = {"combine", "everything"}          # need: pip install "faster-wire-experiments[tools]"
NEEDS_VERILOG = {"everything"}                   # also need Icarus Verilog (iverilog, vvp)
SKIP = {"__init__", "make_chip"}                 # make_chip is a helper, run it via "chip"

def _catalog():
    out = {}
    for folder, pkg in FOLDERS.items():
        for f in sorted(files(pkg).iterdir()):
            name = f.name[:-3] if f.name.endswith(".py") else None
            if name and name not in SKIP:
                out[name] = (folder, f.name)
    out["chip"] = ("robot", "make_chip.py")
    return out

def _describe(folder, fname):
    src = (files(FOLDERS[folder]) / fname).read_text()
    for line in src.splitlines():
        s = line.strip()
        if s.startswith("#") and len(s) > 3:
            return s.lstrip("# ").strip()
    return ""

def _run(name, catalog, root):
    folder, fname = catalog[name]
    here = os.path.join(root, folder)
    old_cwd, old_argv, old_path = os.getcwd(), sys.argv[:], sys.path[:]
    try:
        os.chdir(here); sys.argv = [fname]; sys.path.insert(0, here)
        runpy.run_path(os.path.join(here, fname), run_name="__main__")
    finally:
        os.chdir(old_cwd); sys.argv = old_argv; sys.path[:] = old_path

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    catalog = _catalog()
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__); return 0
    if argv[0] == "list":
        for name, (folder, fname) in catalog.items():
            extra = "  [needs extras]" if name in NEEDS_TOOLS else ""
            print(f"  {name:<14} {folder:<16} {_describe(folder, fname)[:70]}{extra}")
        return 0
    if argv[0] == "run" and len(argv) == 2:
        names = [n for n in catalog if n not in NEEDS_TOOLS] if argv[1] == "all" else [argv[1]]
        bad = [n for n in names if n not in catalog]
        if bad:
            print(f"unknown experiment: {bad[0]}  (try: faster-wire list)"); return 2
        with tempfile.TemporaryDirectory(prefix="faster_wire_") as root:
            for folder, pkg in FOLDERS.items():
                shutil.copytree(str(files(pkg)), os.path.join(root, folder),
                                ignore=shutil.ignore_patterns("__pycache__"))
            for n in names:
                if len(names) > 1: print(f"\n##### {n} #####")
                if n in NEEDS_VERILOG and not shutil.which("iverilog"):
                    print("this one also needs Icarus Verilog (iverilog) installed"); continue
                try:
                    _run(n, catalog, root)
                except ModuleNotFoundError as e:
                    print(f"missing package {e.name}: run  pip install \"faster-wire-experiments[tools]\"")
        return 0
    print(__doc__); return 2

if __name__ == "__main__":
    sys.exit(main())
