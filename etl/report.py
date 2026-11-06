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
if (CANON / "presidencia2026_1v_preconteo.parquet").exists():
    mn = pd.read_csv(DIVIPOLE, dtype=str).query("cod1 == '01'").assign(d=lambda x: x.cod2.map(REG2DANE)).groupby("d").municipio.first()
    L += ["## Preconteo vs escrutinio 2026 (Presidencia)", "",
          "Ambos cortes salen de los zips MMV del observatorio (`PRE{1v,2v}_MMV_9999_PRECONTEO.txt` vs "
          "`_ficheros_MMV_4_MMV_9999_ESCRUTINIO.csv`) y comparten códigos de candidato. `dif` = escrutinio − preconteo. "
          "Los parquets `presidencia2026_{1v,2v}_preconteo` quedan fuera del catálogo del frontend.", ""]
    for v in ("1v", "2v"):
        q = lambda e: pd.read_parquet(CANON / f"{e}.parquet", columns=["dane_mun", "candidato_nombre", "votos"])
        e, p = q(f"presidencia2026_{v}"), q(f"presidencia2026_{v}_preconteo")
        c = pd.concat([p.groupby("candidato_nombre").votos.sum(), e.groupby("candidato_nombre").votos.sum()],
                      axis=1, keys=["preconteo", "escrutinio"]).fillna(0).astype(int).sort_values("escrutinio", ascending=False)
        c.loc["TOTAL"] = c.sum()
        c["dif"] = c.escrutinio - c.preconteo
        c["dif_%"] = (100 * c.dif / c.preconteo.where(c.preconteo > 0)).round(3)
        k = ["dane_mun", "candidato_nombre"]
        m = pd.concat([p.groupby(k).votos.sum(), e.groupby(k).votos.sum()], axis=1, keys=["pre", "esc"]).fillna(0).astype(int)
        m["d"] = m.esc - m.pre
        g = m.groupby("dane_mun").agg(preconteo=("pre", "sum"), escrutinio=("esc", "sum"), dif=("d", "sum"), abs_dif=("d", lambda s: s.abs().sum()))
        g.insert(0, "municipio", g.index.map(mn))
        L += [f"### {v.upper()}: diferencia por candidato", "", c.rename_axis("candidato").reset_index().to_markdown(index=False), "",
              f"### {v.upper()}: top 10 municipios por diferencia absoluta (`abs_dif` = Σ |dif| de cada candidato y voto especial)", "",
              g.sort_values("abs_dif", ascending=False).head(10).reset_index().to_markdown(index=False), ""]
if (CANON / "congreso2026_marzo.parquet").exists():
    L += ["## Congreso 2026: corte 14-mar vs 17-jul", "",
          "`congreso2026` (Senado y Cámara) sale del escrutinio MMV 2026-07-17 del observatorio; `congreso2026_marzo` (oculto) es el MMV "
          "2026-03-14. Se cruzan por código (corporación, circunscripción, partido, candidato); `dif` = 17-jul − 14-mar. CITREP y las "
          "consultas no vienen en el corte 17-jul y siguen en el 14-mar, así que no se comparan.", ""]
    k = ["corporacion", "circunscripcion", "partido_cod", "candidato_cod"]
    q = lambda e: pd.read_parquet(CANON / f"{e}.parquet", columns=k + ["dane_mun", "partido_norm", "candidato_nombre", "es_persona", "votos"]
                                  ).query("corporacion != 'citrep'").fillna({"partido_cod": "", "partido_norm": ""})
    jul, mar = q("congreso2026"), q("congreso2026_marzo")
    t = pd.concat([mar.groupby(k[:2]).votos.sum(), jul.groupby(k[:2]).votos.sum()], axis=1, keys=["14-mar", "17-jul"]).fillna(0).astype(int)
    for s, col in zip(SPECIAL.values(), ("dif blanco", "dif nulos", "dif no marcados")):
        f = lambda d: d[d.candidato_nombre == s].groupby(k[:2]).votos.sum()
        t[col] = f(jul).sub(f(mar), fill_value=0).reindex(t.index).fillna(0).astype(int)
    t = t.reset_index()
    t.loc[len(t)] = ["TOTAL", ""] + t.iloc[:, 2:].sum().tolist()
    t.insert(4, "dif", t["17-jul"] - t["14-mar"])
    t.insert(5, "dif_%", (100 * t.dif / t["14-mar"]).round(3))
    L += ["### Totales por corporación (Antioquia)", "", t.to_markdown(index=False, floatfmt=".3f"), ""]
    lab = lambda d: d.candidato_nombre.where(d.es_persona, d.candidato_nombre.str.replace(LISTA, "LISTA", regex=False) + " " + d.partido_norm)
    names = pd.concat([mar, jul]).assign(n=lambda d: lab(d)).groupby(k).agg(candidato=("n", "last"), partido=("partido_norm", "last"))
    c = pd.concat([mar.groupby(k).votos.sum(), jul.groupby(k).votos.sum()], axis=1, keys=["14-mar", "17-jul"]).fillna(0).astype(int)
    c = c[~c.index.get_level_values("candidato_cod").isin(["00996", "00997", "00998"])].join(names)
    c["dif"] = c["17-jul"] - c["14-mar"]
    top = c.reindex(c.dif.abs().sort_values(ascending=False).index).head(15).reset_index()
    L += ["### Top 15 candidatos y listas por cambio absoluto de votos (Antioquia)", "",
          top[["corporacion", "circunscripcion", "candidato", "partido", "14-mar", "17-jul", "dif"]].to_markdown(index=False), ""]
    mn = pd.read_csv(DIVIPOLE, dtype=str).query("cod1 == '01'").assign(d=lambda x: x.cod2.map(REG2DANE)).groupby("d").municipio.first()
    W = []
    for corp, circ in (("senado", "nacional"), ("camara", "territorial")):
        for what, g in (("candidato", lambda d: d[d.es_persona].assign(x=lab)), ("lista", lambda d: d[d.candidato_nombre.isin([LISTA]) | d.es_persona].assign(x=lambda d: d.partido_norm))):
            win = lambda d: g(d[(d.corporacion == corp) & (d.circunscripcion == circ)]).groupby(["dane_mun", "x"]).votos.sum().sort_values().groupby("dane_mun").tail(1).reset_index().set_index("dane_mun")
            a, b = win(mar), win(jul)
            for m in a.index.union(b.index):
                if a.x.get(m) != b.x.get(m):
                    W.append({"corporacion": corp, "municipio": mn.get(m, m), "dane_mun": m, "ganador": what, "14-mar": f"{a.x.get(m)} ({a.votos.get(m)})",
                              "17-jul": f"{b.x.get(m)} ({b.votos.get(m)})"})
    L += ["### Cambios de ganador por municipio", "",
          "Candidato más votado (voto preferente) y lista más votada (preferente + voto por la lista) en Senado nacional y Cámara territorial.", ""]
    L += [pd.DataFrame(W).to_markdown(index=False) if W else "- Ningún municipio cambia de candidato ni de lista ganadora entre los dos cortes.", ""]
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
