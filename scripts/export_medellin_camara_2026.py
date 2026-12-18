"""Cámara 2026 Medellín por puesto: un Excel por partido y otro por candidato.
Reusa helpers de export_medellin_puestos_2026. Uso: python scripts/export_medellin_camara_2026.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from export_medellin_puestos_2026 import ESPECIALES, KEY, OUT, load, wide, write  # noqa: E402

CIRCS = {"territorial": "Territorial", "afro": "Afro", "indigena": "Indigena"}
CAND = ["circunscripcion", "partido_cod", "partido_nombre", "candidato_cod", "candidato_nombre"]

d = load("congreso2026", "camara")
d["partido_col"] = d.partido_nombre.where(~d.candidato_nombre.isin(ESPECIALES), d.candidato_nombre)
d["circ_orden"] = d.circunscripcion.map(list(CIRCS).index)

# --- Partidos ---
rp = d.groupby(["circ_orden", "circunscripcion", "partido_col"]).votos.sum().reset_index()
rp["pct"] = (100 * rp.votos / rp.groupby("circunscripcion").votos.transform("sum")).round(2)
rp = rp.sort_values(["circ_orden", "votos"], ascending=[True, False]).drop(columns="circ_orden")
partidos = {"Resumen partidos": rp.rename(columns={"partido_col": "partido"})}
partidos |= {name: wide(d[d.circunscripcion == c], "partido_col") for c, name in CIRCS.items()}
write(OUT / "Medellin_2026_Camara_Partidos_por_puesto.xlsx", partidos)

# --- Candidatos ---
rc = d.groupby(["circ_orden", *CAND, "es_persona"]).votos.sum().reset_index()
rc["pct"] = (100 * rc.votos / rc.groupby("circunscripcion").votos.transform("sum")).round(2)
rc["rank_partido"] = rc.groupby(["circunscripcion", "partido_cod"]).votos.rank(ascending=False, method="min").astype(int)
rc = rc.sort_values(["circ_orden", "votos"], ascending=[True, False]).drop(columns="circ_orden")
det = d.groupby(KEY + CAND).votos.sum().reset_index()
t = d[d.circunscripcion == "territorial"]
t = t.assign(col=t.partido_col.where(t.candidato_nombre.isin(ESPECIALES), t.partido_nombre + " | " + t.candidato_nombre))
write(OUT / "Medellin_2026_Camara_Candidatos_por_puesto.xlsx",
      {"Resumen candidatos": rc, "Detalle por puesto": det[det.votos > 0], "Territorial ancho": wide(t, "col")})
