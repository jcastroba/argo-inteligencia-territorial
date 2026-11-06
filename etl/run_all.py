"""Rebuild everything from scratch: puesto registry, canon parquets, frontend JSON, partidos.csv, VALIDACION.md.
Order matters for pids: elections closest to the Divipole 2026 anchor go first, so older ones can chain onto
pids created by newer ones."""
import shutil, subprocess, sys, pathlib
from common import CANON, APP

ORDER = ["load_congreso2026_escrutinio", "load_mmv2026", "load_presidencia2026_escrutinio", "load_consultas2025", "load_territoriales2023", "load_presidencia2022",
         "load_congreso2022", "load_territoriales2019", "load_congreso2018", "load_cede", "report"]
for f in [CANON / "puestos.parquet", CANON / "puesto_crosswalk.csv", *CANON.glob("unmatched_*.csv"), *CANON.glob("*.parquet"),
          *(CANON / "validacion").glob("*")]:
    f.unlink(missing_ok=True)
shutil.rmtree(APP / "elecciones", ignore_errors=True)
here = pathlib.Path(__file__).parent
for s in ORDER:
    print(f"==> {s}", flush=True)
    subprocess.run([sys.executable, str(here / f"{s}.py")], check=True, cwd=here)
# Per-municipio classification of coaliciones / grupos por firmas (research/07) goes into the fresh files.
subprocess.run([sys.executable, '-I', str(here.parent / 'scripts' / 'aplicar_clasificacion.py')], check=True)
