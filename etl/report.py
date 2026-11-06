"""partidos.csv (raw party name -> partido_norm across elections) and VALIDACION.md from data/canon/validacion/*.json."""
from common import *

con = connect()
p = con.execute(f"""select partido_nombre, partido_norm, string_agg(distinct eleccion_id, ' ' order by eleccion_id) elecciones, sum(votos)::bigint votos
    from read_parquet('{CANON.as_posix()}/*.parquet', union_by_name=true) where partido_nombre is not null
    group by 1, 2 order by partido_norm, votos desc""").df()
p.to_csv(CANON / "partidos.csv", index=False, encoding="utf-8")

V = [json.load(open(f, encoding="utf-8")) for f in sorted((CANON / "validacion").glob("*.json"))]
V.sort(key=lambda v: ELECCIONES[v["eleccion_id"]][0])
L = ["# Validación del ETL canónico (Antioquia)", "",
     "Generado por `etl/report.py`. Totales en votos (incluyen blanco, nulos y no marcados). "
     "`match` = % de puestos de la elección con pid anclado (exacto/fuzzy/código) en vez de pid nuevo.", "",
     "| Elección | Tipo | Nivel | Filas | Votos canon | Votos fuente | Dif | Mun | Puestos | exacto | fuzzy | código | nuevo | match |",
     "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
for v in V:
    e = v["eleccion_id"]
    fe, _, tipo, nivel, _ = ELECCIONES[e]
    src = {k: x for k, x in v["fuente"].items() if not k.startswith(("Regionales2023", "DEPARTAMENTOS"))}
    st = sum(src.values()) if src else None
    m = v.get("metodo", {})
    f = lambda n: f"{n:,}".replace(",", ".")
    L.append(f"| {e} | {tipo} | {nivel} | {f(v['filas'])} | {f(v['votos'])} | {f(st) if st else '—'} | {f(v['votos'] - st) if st else '—'} | "
             f"{v['municipios']} | {v.get('puestos', '—')} | {m.get('exacto', '')} | {m.get('fuzzy', '')} | {m.get('codigo', '')} | "
             f"{m.get('nuevo', '')} | {str(round(100 * v['match_rate'], 1)) + '%' if 'match_rate' in v else '—'} |")
L += ["", "## Totales por fuente y notas", ""]
for v in V:
    L.append(f"**{v['eleccion_id']}**: " + "; ".join(f"{k} = {x:,}".replace(",", ".") for k, x in v["fuente"].items()))
    L += [f"- {n}" for n in v["notas"]]
    L.append("- Por corporación: " + "; ".join(f"{c['corporacion']}/{c['circunscripcion']} {c['v']:,}".replace(",", ".") for c in v["por_corp"]))
    L.append("")
mc = CANON / "validacion" / "mesa_vs_cede.csv"
if mc.exists():
    L += ["## Mesa vs CEDE (municipio a municipio)", "", pd.read_csv(mc).to_markdown(index=False), ""]
reg = load_registry()
L += ["## Registro de puestos (pid)", "",
      f"- {len(reg)} pids: {int((reg.fuente == 'divipole2026').sum())} anclados en Divipole 2026 (con lat/lng) y "
      f"{int((reg.fuente != 'divipole2026').sum())} nuevos (sin coordenadas; puesto que ya no existe en 2026 o no cruzó).",
      "- Nuevos por elección que los creó: " + ", ".join(f"{k} {n}" for k, n in reg[reg.fuente != 'divipole2026'].fuente.value_counts().items()),
      "- Detalle: `puesto_crosswalk.csv`; pendientes de revisión manual: `unmatched_<eleccion>.csv`.",
      "- Advertencia: el paso 'código' (mismo zona-puesto, similitud ≥ 70) puede unir puestos distintos entre ciclos de Divipole; "
      "revisar los de score 70–80 en el crosswalk.", ""]
(CANON / "VALIDACION.md").write_text("\n".join(L), encoding="utf-8")
print("\n".join(L[:30]))
