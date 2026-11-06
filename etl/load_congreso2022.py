"""Congreso 2022 MMV Antioquia (UTF-16 LE -> converted once to data/raw/_work), mesa + comuna.
Also: Consulta Pacto Histórico 2022 (preconteo, puesto level; blank/null/unmarked come as per-puesto columns)."""
import shutil
from common import *

SRC = P25 / "IvanCepedaDatos/Congreso 2022/MMV_2022_01_ANTIOQUIA.csv"
UTF8 = WORK / "MMV_2022_01_ANTIOQUIA.utf8.csv"
if not UTF8.exists():
    with open(SRC, encoding="utf-16") as f, open(UTF8, "w", encoding="utf-8", newline="") as g:
        shutil.copyfileobj(f, g, 1 << 24)
N = "dep,depn,mun,munn,zona,puesto,puesn,mesa,com,comn,corp,corpn,circ,circn,citrep,citrepn,par,parn,can,cann,votos".split(",")
CIRC = {"01": "nacional", "02": "territorial", "05": "afro", "06": "indigena", "07": "citrep"}

con = connect()
con.execute(f"create table src as select * from read_csv('{UTF8.as_posix()}', header=true, names={N}, all_varchar=true, store_rejects=true)")
rej = con.execute("select count(*) from reject_errors").fetchall()[0][0]
con.execute(f"""create table raw as select case when circ='07' then 'citrep' when corp='01' then 'senado' else 'camara' end corporacion,
  case circ {' '.join(f"when '{k}' then '{v}'" for k, v in CIRC.items())} end circunscripcion, mun, zona, puesto, puesn puesto_nombre,
  mesa, com comuna_cod, comn comuna_nombre, par partido_cod, parn partido_nombre, can candidato_cod, cann candidato_nombre,
  cast(votos as integer) votos from src where dep='01'""")
src = {f"MMV_2022_01 {a}": int(b) for a, b in con.execute("""select case when circ='07' then 'citrep' when corp='01' then 'senado' else 'camara' end,
       sum(votos::bigint) from src group by 1 order by 1""").fetchall()}
finish(con, "congreso2022", src, [f"CSV rejects: {rej}"])

# ---- Consulta PH 2022 (preconteo API, por puesto). puesto_code = mun(7) + zona(2) + puesto(4)
F = P25 / "IvanCepedaDatos/Consulta PH 2022/antioquia_pacto_historico_2022_puestos.csv"
d = pd.read_csv(F, dtype=str)
d["mun"], d["zona"], d["puesto"] = d.municipality_code.str[-3:], d.puesto_code.str[7:9], d.puesto_code.str[-2:]
base = d[["mun", "zona", "puesto", "puesto_name"]].rename(columns={"puesto_name": "puesto_nombre"})
cand = base.assign(candidato_cod=d.candidate_code, candidato_nombre=(d.candidate_name + " " + d.candidate_lastname), votos=d.votes.astype(int))
p = d.drop_duplicates("puesto_code")
spec = [base.loc[p.index].assign(candidato_cod=c, candidato_nombre="", votos=p[col].astype(int))
        for c, col in (("996", "votbla"), ("997", "votnul"), ("998", "votnma"))]
raw = pd.concat([cand] + spec).assign(corporacion="consulta", circunscripcion="nacional", mesa=None, comuna_cod=None,
                                       comuna_nombre=None, partido_cod=None, partido_nombre="PACTO HISTÓRICO")
con = connect()
con.register("rawdf", raw[RAW_COLS])
con.execute("create table raw as select * from rawdf")
finish(con, "consultaph2022", {"votant (suma por puesto)": int(p.votant.astype(int).sum())},
       ["Preconteo por puesto (sin mesa). Municipios pequeños vienen agregados en 'PUESTO CABECERA MUNICIPAL'."])
