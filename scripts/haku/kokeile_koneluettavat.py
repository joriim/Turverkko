"""Kokeilu: aja RTK- ja Projektatlas-haut ja tulosta CSV:t lokiin."""
import runpy, sys
sys.path.insert(0, "scripts/haku")
for s in ("rtk", "projektatlas"):
    print(f"\n#####CSV {s}")
    runpy.run_path(f"scripts/haku/{s}.py", run_name="__main__")
    print(f"#####LOPPU {s}")
