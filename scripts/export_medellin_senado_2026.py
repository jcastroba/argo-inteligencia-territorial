"""Senado 2026 Medellín por puesto: un Excel por partido y otro por candidato.
Reusa helpers de export_medellin_puestos_2026. Uso: python scripts/export_medellin_senado_2026.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from export_medellin_puestos_2026 import ESPECIALES, KEY, OUT, info, load, wide, write  # noqa: E402

d = load("congreso2026", "senado")
d["partido_col"] = d.partido_nombre.where(~d.candidato_nombre.isin(ESPECIALES), d.candidato_nombre)
circs = ["nacional"] + sorted(set(d.circunscripcion) - {"nacional"})

# --- Partidos
res = d.groupby(["circunscripcion", "partido_col"]).votos.sum().reset_index(name="votos")
res["pct"] = (100 * res.votos / res.groupby("circunscripcion").votos.transform("sum")).round(2)
res["circunscripcion"] = res.circunscripcion.astype("category").cat.set_categories(circs)
res = res.sort_values(["circunscripcion", "votos"], ascending=[True, False]).rename(columns={"partido_col": "partido"})
sheets = {"Resumen partidos": res}
for c in circs:
    sheets[c.capitalize()] = wide(d[d.circunscripcion == c], "partido_col")
write(OUT / "Medellin_2026_Senado_Partidos_por_puesto.xlsx", sheets)

# --- Candidatos
cols = ["circunscripcion", "partido_cod", "partido_nombre", "candidato_cod", "candidato_nombre"]
rc = d.groupby(cols).votos.sum().reset_index()
rc["pct"] = (100 * rc.votos / rc.groupby("circunscripcion").votos.transform("sum")).round(2)
rc["rank_partido"] = rc.groupby(["circunscripcion", "partido_cod"]).votos.rank(ascending=False, method="min").astype(int)
rc["circunscripcion"] = rc.circunscripcion.astype("category").cat.set_categories(circs)
rc = rc.sort_values(["circunscripcion", "votos"], ascending=[True, False])
det = d.groupby(KEY + cols).votos.sum().reset_index()
det = info(d).merge(det[det.votos > 0], on=KEY)
write(OUT / "Medellin_2026_Senado_Candidatos_por_puesto.xlsx", {"Resumen candidatos": rc, "Detalle por puesto": det})
