"""Kokeilu: aja annetut hakuskriptit ja tulosta niiden CSV:t lokiin. Muokkaa listaa tarpeen mukaan."""
import runpy, sys, traceback
sys.path.insert(0, "scripts/haku")
for s in ("epa", "swecris", "maainfo"):
    print(f"\n#####CSV {s}", flush=True)
    try:
        runpy.run_path(f"scripts/haku/{s}.py", run_name="__main__")
    except Exception:  # noqa: BLE001
        traceback.print_exc()
    print(f"#####LOPPU {s}", flush=True)
