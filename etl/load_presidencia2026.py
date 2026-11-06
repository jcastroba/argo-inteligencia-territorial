"""Presidencia 2026, preconteo por mesa.
1V: PRECONTEO_MESAS_1VA2026.csv is wide and its candidate headers are MISLABELED (positional shift). The real
    names come from matching every column against MUNICIPIOS_1VA2026.csv (asserted below for all 125 municipios).
    Claudia López has no column: her votes = total_votos_urna - sum(all other columns) (matches MUNICIPIOS exactly).
2V: detalle_nacional_presidencia_mesas.xlsx, Pre_* columns, municipio by name (-> Divipole 2026 code)."""
from common import *

D1 = P25 / "IvanCepedaDatos/Presidencia2026"
F2 = P26 / "Resultados2daVuelta2026/detalle_nacional_presidencia_mesas.xlsx"
PARTY = {  # candidate -> party/coalition as registered (Registraduría 2026 tarjetón)
    "IVAN CEPEDA CASTRO": "PACTO HISTÓRICO", "ABELARDO DE LA ESPRIELLA": "DEFENSORES DE LA PATRIA",
    "PALOMA VALENCIA LASERNA": "CENTRO DEMOCRÁTICO", "SERGIO FAJARDO VALDERRAMA": "DIGNIDAD Y COMPROMISO",
    "SANTIAGO BOTERO": "GRUPO SIGNIFICATIVO SANTIAGO BOTERO", "MAURICIO LIZCANO": "GRUPO SIGNIFICATIVO MAURICIO LIZCANO",
    "MIGUEL URIBE LONDOÑO": "GRUPO SIGNIFICATIVO MIGUEL URIBE LONDOÑO", "SONDRA MACOLLINS": "GRUPO SIGNIFICATIVO SONDRA MACOLLINS",
    "ROY BARRERAS": "LA FUERZA DE LA PAZ", "CARLOS CAICEDO": "FUERZA CIUDADANA", "GUSTAVO MATAMOROS": "GRUPO SIGNIFICATIVO GUSTAVO MATAMOROS",
    "GILBERTO MURILLO": "GRUPO SIGNIFICATIVO GILBERTO MURILLO", "CLAUDIA LOPEZ": "GRUPO SIGNIFICATIVO CLAUDIA LÓPEZ",
}
FULL = {"Ivan Cepeda": "IVAN CEPEDA CASTRO", "Abelardo De La Espriella": "ABELARDO DE LA ESPRIELLA", "Paloma Valencia": "PALOMA VALENCIA LASERNA",
        "Sergio Fajardo": "SERGIO FAJARDO VALDERRAMA", "Santiago Botero": "SANTIAGO BOTERO", "Mauricio Lizcano": "MAURICIO LIZCANO",
        "Miguel Uribe": "MIGUEL URIBE LONDOÑO", "Sondra Macollins": "SONDRA MACOLLINS", "Roy Barreras": "ROY BARRERAS",
        "Carlos Caicedo": "CARLOS CAICEDO", "Gustavo Matamoros": "GUSTAVO MATAMOROS", "Gilberto Murillo": "GILBERTO MURILLO",
        "Claudia Lopez": "CLAUDIA LOPEZ"}
dv = pd.read_csv(DIVIPOLE, dtype=str).query("cod1 == '01'")
names = {(r.cod2, r.cod3, r.cod4): r.puesto for r in dv.itertuples()}


def long(df, cols, eid, check, notes):
    """df has mun, zona, puesto, puesto_nombre, mesa + one column per candidate/special in `cols` {col: (code, name)}."""
    rows = []
    for col, (code, name) in cols.items():
        x = df[["mun", "zona", "puesto", "puesto_nombre", "mesa"]].copy()
        x["candidato_cod"], x["candidato_nombre"], x["votos"] = code, name, df[col].astype(int)
        x["partido_nombre"] = PARTY.get(name)
        rows.append(x)
    raw = pd.concat(rows)
    raw = raw.assign(corporacion="presidente", circunscripcion="nacional", comuna_cod=None, comuna_nombre=None, partido_cod=None)
    con = connect()
    con.register("rawdf", raw[RAW_COLS])
    con.execute("create table raw as select * from rawdf")
    finish(con, eid, check, notes)


# ---- 1V
m = pd.read_csv(D1 / "PRECONTEO_MESAS_1VA2026.csv", dtype={c: str for c in ["cod_departamento", "cod_municipio", "zona", "puesto", "num_mesa"]})
m = m[m.cod_departamento == "01"].rename(columns={"cod_municipio": "mun", "num_mesa": "mesa"})
mun = pd.read_csv(D1 / "MUNICIPIOS_1VA2026.csv", dtype={"cod_departamento": str, "cod_municipio": str}).query("cod_departamento == '01'").set_index("cod_municipio")
labels = list(m.columns[5:18])  # the 13 mislabeled candidate columns
g = m.groupby("mun")[labels + ["total_votos_urna"]].sum()
m["CLAUDIA"] = m.total_votos_urna - m[labels + ["votos_blanco", "votos_nulos", "votos_no_marcados"]].sum(axis=1)
assert (m.CLAUDIA >= 0).all()
cols = {}
for col in labels:
    hit = [c for c in FULL if c != "Claudia Lopez" and (g[col] == mun.loc[g.index, c]).all()]
    if g[col].sum() == 0:
        continue  # empty column ('luis')
    assert len(hit) == 1, (col, hit)
    cols[col] = (str(list(FULL).index(hit[0]) + 1), FULL[hit[0]])
assert (m.groupby("mun").CLAUDIA.sum() == mun.loc[g.index, "Claudia Lopez"]).all()
cols["CLAUDIA"] = ("13", FULL["Claudia Lopez"])
cols.update({"votos_blanco": ("996", ""), "votos_nulos": ("997", ""), "votos_no_marcados": ("998", "")})
m["puesto_nombre"] = [names.get(k, "") for k in zip(m.mun, m.zona, m.puesto)]
print("1V mapping:", {k: v[1] for k, v in cols.items()})
long(m, cols, "presidencia2026_1v", {"MUNICIPIOS_1VA2026 total_votos_urna": int(mun.total_votos_urna.sum()),
                                     "DEPARTAMENTOS_1VA2026 (01)": 3209520},
     ["Encabezados de candidatos del CSV por mesa están desplazados; se reasignaron contra MUNICIPIOS_1VA2026 (coincidencia exacta en los 125 municipios).",
      "Claudia López no tiene columna: votos = total_votos_urna - suma del resto (cuadra exacto por municipio)."])

# ---- 2V
x = pd.read_excel(F2, engine="calamine")
x = x[x.Departamento == "ANTIOQUIA"].copy()
mname = dv.groupby("municipio").cod2.first().to_dict()
x["mun"] = x.Municipio.map(mname)
assert x.mun.notna().all()
x["zona"] = x.Zona.astype(int).map("{:02d}".format)
x["puesto"] = x.Cod_Puesto.astype(str).str.zfill(2)
x["mesa"], x["puesto_nombre"] = x.Mesa.astype(int).astype(str), x.Puesto
pre = [c for c in x.columns if c.startswith("Pre_")]
cols = {}
for c in pre:
    n = norm(c[4:])
    cols[c] = {"VOTOS EN BLANCO": ("996", ""), "VOTOS NULOS": ("997", ""), "VOTOS NO MARCADOS": ("998", "")}.get(n) or \
        (("1", "IVAN CEPEDA CASTRO") if "CEPEDA" in n else ("2", "ABELARDO DE LA ESPRIELLA"))
x[pre] = x[pre].fillna(0)
long(x, cols, "presidencia2026_2v", {"xlsx Pre_* (Antioquia)": int(x[pre].sum().sum())},
     ["Preconteo (columnas Pre_). Nulos (5.080) < no marcados (30.969): revisar si la fuente invierte esas dos columnas."])
