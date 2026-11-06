"""Presidencia 2026 (1V, 2V) from the observatorio MMV zips in data/raw/registraduria/presidencia2026:
  escrutinio  _ficheros_MMV_4_MMV_9999_ESCRUTINIO.csv  (';'-separated)  -> presidencia2026_{1v,2v}
  preconteo   PRE{1v,2v}_MMV_9999_PRECONTEO.txt         (fixed width)    -> presidencia2026_{1v,2v}_preconteo (hidden)
Layouts: 'Estructuras Basicas (1808).pdf' inside the zip. Candidate, party and puesto names come from the
ARCHIVOSBASICOS zip (CANDIDATOS, PARTIDOS, DIVIPOL). Both cuts share the official candidate codes."""
import hashlib, io, zipfile
from common import *

RAW = PC / "data/raw/registraduria/presidencia2026"
OUT = WORK / "presidencia2026"


def member(z, suffix, v):
    """Extract (once) the zip member ending in `suffix` into data/raw/_work/presidencia2026/<v>; return its path."""
    name = next(n for n in z.namelist() if n.endswith(suffix))
    p = OUT / v / name
    if not p.exists():
        z.extract(name, OUT / v)
    return p


def basicos(z):
    """{kind: latin-1 lines} for CANDIDATOS / PARTIDOS / DIVIPOL from the nested auditor zip."""
    b = zipfile.ZipFile(io.BytesIO(z.read(next(n for n in z.namelist() if "AUDITORES" in n.upper() and n.endswith(".zip")))))
    get = lambda k: b.read(next(n for n in b.namelist() if n.rsplit("/", 1)[-1].startswith(k))).decode("latin-1").splitlines()
    return {k: [l for l in get(k) if l.strip()] for k in ("CANDIDATOS", "PARTIDOS", "DIVIPOL")}


def md5_ok(z, path):
    """The zip's HASH_*ESCRUTINIO.txt / HASH_PRE*.txt (UTF-16) carries the MD5 of each data file."""
    hashes = [z.read(n).decode("utf-16") for n in z.namelist() if n.rsplit("/", 1)[-1].startswith("HASH_")]
    md5 = hashlib.md5(path.read_bytes()).hexdigest()
    assert any(md5 in h for h in hashes), f"MD5 mismatch: {path.name}"


notes2v = ["Nulos/no marcados: el escrutinio trae nulos 30.970 y no marcados 4.983; el preconteo oficial PRE2v trae 30.969 / 5.080. "
           "La versión anterior (xlsx detalle_nacional_presidencia_mesas, columnas Pre_) los traía invertidos (5.080 / 30.969)."]
for v in ("1v", "2v"):
    z = zipfile.ZipFile(RAW / f"MMV_Presidente{v.upper()}_2026.zip")
    B = basicos(z)
    par = {l[:5]: l[5:205].strip() for l in B["PARTIDOS"]}
    cand = pd.DataFrame([{"cc": int(l[16:19]), "pc": l[11:16], "cn": f"{l[20:70].strip()} {l[70:120].strip()}", "pn": par[l[11:16]]}
                         for l in B["CANDIDATOS"] if l[:3] == "001"])
    cand = pd.concat([cand, pd.DataFrame({"cc": list(SPECIAL), "pc": None, "cn": "", "pn": None})])
    pue = pd.DataFrame([{"mun": l[2:5], "zona": l[5:7], "puesto": l[7:9], "puesto_nombre": l[51:91].strip()} for l in B["DIVIPOL"] if l[:2] == "01"])
    esc, pre = member(z, "/_ficheros_MMV_4_MMV_9999_ESCRUTINIO.csv", v), member(z, f"/PRE{v}_MMV_9999_PRECONTEO.txt", v)
    for p in (esc, pre):
        md5_ok(z, p)
    con = connect()
    con.register("cand", cand)
    con.register("pue", pue)
    cols = ", ".join(f"'{c}': 'VARCHAR'" for c in ["fx", "dep", "mun", "zona", "puesto", "mesa", "comuna", "corp", "circ", "par", "cand", "votos", "x"])
    con.execute(f"""create table esc as select mun, right(zona, 2) zona, puesto, mesa, lpad(par, 5, '0') par, cand::int cc, votos::int votos
        from read_csv('{esc.as_posix()}', delim=';', header=false, quote='', columns={{{cols}}}) where dep = '01'""")
    con.execute(f"""create table pre as select l[3:5] mun, l[6:7] zona, l[8:9] puesto, l[10:15] mesa, l[23:27] par, l[28:30]::int cc, l[31:38]::int votos
        from read_csv('{pre.as_posix()}', header=false, delim='\x01', quote='', columns={{'l': 'VARCHAR'}}) where l[1:2] = '01'""")
    for t in ("esc", "pre"):
        # every row's (party, candidate) must be in CANDIDATOS (specials carry party 0)
        bad = con.execute(f"select distinct par, cc from {t} anti join cand on cand.cc = {t}.cc and coalesce(cand.pc, par) = par").fetchall()
        assert not bad and con.execute(f"select count(*) from {t} anti join pue using (mun, zona, puesto)").fetchall()[0][0] == 0, (t, bad)
    for t, eid in (("esc", f"presidencia2026_{v}"), ("pre", f"presidencia2026_{v}_preconteo")):
        tot = int(con.execute(f"select sum(votos) from {t}").fetchall()[0][0])
        con.execute(f"""create or replace table raw as select 'presidente' corporacion, 'nacional' circunscripcion, mun, zona, puesto,
              puesto_nombre, mesa, null comuna_cod, null comuna_nombre, pc partido_cod, pn partido_nombre, cc::varchar candidato_cod,
              cn candidato_nombre, votos from {t} join cand using (cc) join pue using (mun, zona, puesto)""")
        label = f"{'Escrutinio' if t == 'esc' else 'Preconteo'} MMV {v.upper()} (dep 01)"
        notes = [f"Fuente: {RAW.name}/MMV_Presidente{v.upper()}_2026.zip :: {(esc if t == 'esc' else pre).name} (MD5 verificado con el HASH del zip)."]
        if v == "1v":
            notes.append("Carlos Caicedo y Luis Gilberto Murillo tienen 0 votos en el escrutinio (sí suman en el preconteo).")
        finish(con, eid, {label: tot}, notes + (notes2v if v == "2v" else []))
