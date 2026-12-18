"""Exporta resultados 2026 de Medellín por puesto de votación a Excel (un archivo por elección).
Fuente: data/canon (escrutinio oficial). Uso: python scripts/export_medellin_puestos_2026.py"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CANON = ROOT / "data/canon"
OUT = ROOT.parents[0] / "DatosMedellin2026"
OUT.mkdir(exist_ok=True)

ESPECIALES = ["VOTOS EN BLANCO", "VOTOS NULOS", "VOTOS NO MARCADOS"]
KEY = ["pid", "comuna_cod", "comuna_nombre", "zona", "puesto", "puesto_nombre"]

pot = pd.read_parquet(CANON / "puestos.parquet").set_index("pid")[["potencial", "lat", "lng"]]


def load(name, corp=None):
    d = pd.read_parquet(CANON / f"{name}.parquet")
    d = d[d.dane_mun == "05001"]
    if corp:
        d = d[d.corporacion == corp]
    d["puesto"] = d.puesto_reg.str[-2:]
    # 10 puestos sin comuna en la fuente (estadio, Plaza Mayor, cárceles...): sin esto el groupby los descarta
    d["comuna_cod"] = d.comuna_cod.fillna("SC")
    d["comuna_nombre"] = d.comuna_nombre.fillna("SIN COMUNA ASIGNADA")
    # blanco/nulos/no marcados no traen partido
    d["partido_cod"] = d.partido_cod.fillna("-")
    d["partido_nombre"] = d.partido_nombre.fillna("-")
    return d


def info(d):
    """Datos del puesto: mesas y potencial."""
    i = d.groupby(KEY).agg(mesas=("mesa", "nunique")).reset_index()
    return i.join(pot, on="pid")


def wide(d, col):
    """Puestos x `col`, especiales y total al final, columnas ordenadas por votos."""
    t = d.pivot_table(index=KEY, columns=col, values="votos", aggfunc="sum", fill_value=0)
    orden = [c for c in t.sum().sort_values(ascending=False).index if c not in ESPECIALES]
    t = t[orden + [c for c in ESPECIALES if c in t]]
    t["TOTAL VOTOS"] = t.sum(axis=1)
    return info(d).merge(t.reset_index(), on=KEY)


def write(path, sheets):
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        for name, df in sheets.items():
            df = df.sort_values([c for c in ["comuna_cod", "zona", "puesto"] if c in df]).drop(columns="pid", errors="ignore")
            df.to_excel(xw, sheet_name=name, index=False)
            ws = xw.sheets[name]
            ws.freeze_panes = "G2" if "puesto_nombre" in df else "A2"
            ws.auto_filter.ref = ws.dimensions
    print(path.name, {k: v.shape for k, v in sheets.items()})


def congreso(corp, principal):
    d = load("congreso2026", corp)
    # blanco/nulos/no marcados vienen como candidato: los subo a nivel partido para la tabla ancha
    d["partido_col"] = d.partido_nombre.where(~d.candidato_nombre.isin(ESPECIALES), d.candidato_nombre)
    sheets = {}
    for circ, x in d.groupby("circunscripcion"):
        sheets[f"Partidos {circ}"[:31]] = wide(x, "partido_col")
    # principal primero
    sheets = {f"Partidos {principal}": sheets.pop(f"Partidos {principal}"), **sheets}
    det = (d.groupby(KEY + ["circunscripcion", "partido_cod", "partido_nombre", "candidato_cod", "candidato_nombre"])
             .votos.sum().reset_index())
    sheets["Detalle candidatos"] = det[det.votos > 0]
    write(OUT / f"Medellin_2026_{corp.capitalize()}_por_puesto.xlsx", sheets)


def presidencia(name, label):
    d = load(name)
    write(OUT / f"Medellin_2026_Presidencia_{label}_por_puesto.xlsx", {label: wide(d, "candidato_nombre")})


if __name__ == "__main__":
    congreso("camara", "territorial")
    congreso("senado", "nacional")
    presidencia("presidencia2026_1v", "1ra vuelta")
    presidencia("presidencia2026_2v", "2da vuelta")
