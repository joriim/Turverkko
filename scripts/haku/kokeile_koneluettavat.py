"""Kokeilu: aja annetut hakuskriptit GitHubin ajokoneella ja tulosta niiden CSV:t lokiin.

Käyttö: Actions → Automaattihaku → Run workflow, kokeilu = true, skripti = kokeile_koneluettavat.py.
Muokkaa listaa SKRIPTIT tarpeen mukaan. Tulokset eivät tallennu repoon.
"""
import runpy, sys, traceback
sys.path.insert(0, "scripts/haku")
SKRIPTIT = ("epa", "swecris", "maainfo")
for s in SKRIPTIT:
    print(f"\n#####CSV {s}", flush=True)
    try:
        runpy.run_path(f"scripts/haku/{s}.py", run_name="__main__")
    except Exception:  # noqa: BLE001
        traceback.print_exc()
    print(f"#####LOPPU {s}", flush=True)
