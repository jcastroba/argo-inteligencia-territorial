"""CEDE municipal files (Registraduría, DANE codes, coddpto=5).
- presidencia2018_1v / _2v: only source available -> municipio level.
- territoriales2019_cede: hidden cross-check of the mesa-level territoriales2019.
- Also writes a per-municipio comparison of congreso2018 (datos.gov.co, mesa) vs CEDE 2018 to validacion/.
Specials by name (codes differ per file): VOTOS EN BLANCO=996, VOTOS NULOS=997, TARJETAS NO MARCADAS=998.
Party names: CEDE has only codigo_partido; names from list rows (codigo_lista=0) of all files + manual for 2018 presidency."""
from common import *

D = T / "Tecnicas/Prediccion Politica/Resultados/Resultados Registraduria"
FILES = {"presidencia2018_1v": {"presidente": "Presidencia/2018_presidencia_primera_vuelta.dta.csv"},
         "presidencia2018_2v": {"presidente": "Presidencia/2018_presidencia_segunda_vuelta.dta.csv"},
         "territoriales2019_cede": {"gobernador": "Gobernacion/2019_gobernacion.dta.csv", "asamblea": "Asamblea/2019_asamblea.dta.csv",
                                    "alcalde": "Alcaldias/2019_alcaldia.dta.csv", "concejo": "Concejo/2019_concejo.dta.csv"},
         "congreso2018_cede": {"senado": "Senado/2018_senado.dta.csv", "camara": "Camara/2018_camara.dta.csv"}}
PRES2018 = {20130001: "CENTRO DEMOCRÁTICO", 20180003: "COLOMBIA HUMANA", 20180001: "COALICIÓN COLOMBIA",
            20180002: "PARTIDO LIBERAL", 20180006: "CAMBIO RADICAL", 20170002: "TODOS SOMOS COLOMBIA",
            20180005: "PARTIDO SOMOS", 20180004: "PROMOTORES VOTO EN BLANCO"}
SPEC = {"VOTOS EN BLANCO": 996, "VOTOS NULOS": 997, "TARJETAS NO MARCADAS": 998, "VOTOS NO MARCADOS": 998}

data = {e: {c: pd.read_csv(D / f, low_memory=False).query("coddpto == 5") for c, f in fs.items()} for e, fs in FILES.items()}
pname = {}
for fs in data.values():
    for x in fs.values():
        l = x[(x.codigo_lista == 0) & x.codigo_partido.notna()]
        pname.update(dict(zip(l.codigo_partido.astype(int), l.nombres)))
pname.update(PRES2018)


def to_raw(corp, x):
    sp = x.primer_apellido.map(SPEC).where(x.codigo_partido.isna())
    nombre = (x.nombres.fillna("") + " " + x.primer_apellido.fillna("") + " " + x.segundo_apellido.fillna("")).str.strip()
    cod = sp.fillna(x.codigo_lista).astype(int).astype(str)
    return pd.DataFrame({"corporacion": corp, "circunscripcion": x.circunscripcion.map(norm).str.lower(),
        "dane_mun": x.codmpio.astype(int).map("{:05d}".format), "zona": None, "puesto": None, "puesto_nombre": None, "mesa": None,
        "comuna_cod": None, "comuna_nombre": None, "partido_cod": x.codigo_partido.astype("Int64").astype(str).where(sp.isna()),
        "partido_nombre": x.codigo_partido.map(lambda c: pname.get(int(c)) if c == c else None),
        "candidato_cod": cod, "candidato_nombre": nombre, "votos": x.votos.astype(int)})


for eid in ("presidencia2018_1v", "presidencia2018_2v", "territoriales2019_cede"):
    raw = pd.concat([to_raw(c, x) for c, x in data[eid].items()])
    con = connect()
    con.register("rawdf", raw)
    con.execute("create table raw as select * from rawdf")
    finish(con, eid, {f"CEDE {c}": int(x.votos.sum()) for c, x in data[eid].items()},
           ["Nivel municipio (CEDE). Lista con codigo_lista=0 -> voto por la lista."])

# per-municipio comparison: mesa-level loads vs CEDE
rows = []
for eid, cede in (("congreso2018", "congreso2018_cede"), ("territoriales2019", "territoriales2019_cede")):
    m = duckdb.sql(f"select corporacion, dane_mun, sum(votos)::bigint v from '{(CANON / (eid + '.parquet')).as_posix()}' group by all").df()
    c = pd.concat([to_raw(k, x) for k, x in data[cede].items()]).groupby(["corporacion", "dane_mun"]).votos.sum().rename("cede").reset_index()
    j = m.merge(c, on=["corporacion", "dane_mun"])
    j["diff"] = j.v - j.cede
    for corp, g in j.groupby("corporacion"):
        rows.append({"eleccion_id": eid, "corporacion": corp, "mesa_total": int(g.v.sum()), "cede_total": int(g.cede.sum()),
                     "municipios_igual": int((g["diff"] == 0).sum()), "municipios_|dif|>1%": int((g["diff"].abs() > .01 * g.cede).sum())})
pd.DataFrame(rows).to_csv(CANON / "validacion" / "mesa_vs_cede.csv", index=False)
print(pd.DataFrame(rows).to_string())
