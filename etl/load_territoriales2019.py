"""Territoriales 2019 (Gobernador, Asamblea, Alcalde, Concejo, JAL), mesa level: official observatorio ZIP
data/raw/registraduria/territoriales_2019_antioquia/MMV_TERRITORIALES2019_ANTIOQUIA.zip (extracted to data/raw/_work).
Same layout as 2023 without Cédula. Cross-check: CEDE 2019 municipal files (see load_cede.py)."""
import zipfile
from common import *

Z = PC / "data/raw/registraduria/territoriales_2019_antioquia/MMV_TERRITORIALES2019_ANTIOQUIA.zip"
SRC = WORK / "territoriales2019/MMV_2019_01_ANTIOQUIA.csv"
if not SRC.exists():
    zipfile.ZipFile(Z).extract("MMV_2019_01_ANTIOQUIA.csv", SRC.parent)
N = "dep,depn,mun,munn,zona,puesto,puesn,mesa,com,comn,corp,corpn,circ,par,parn,can,cann,votos".split(",")
CORP = {"001": "gobernador", "002": "asamblea", "003": "alcalde", "004": "concejo", "005": "jal"}
CIRC = {"001": "departamental", "002": "departamental", "003": "municipal", "004": "municipal", "005": "jal"}

con = connect()
con.execute(f"create table src as select * from read_csv('{SRC.as_posix()}', header=true, names={N}, all_varchar=true, store_rejects=true) where dep='01'")
rej = con.execute("select count(*) from reject_errors").fetchall()[0][0]
con.execute(f"""create table raw as select case corp {' '.join(f"when '{k}' then '{v}'" for k, v in CORP.items())} end corporacion,
  case corp {' '.join(f"when '{k}' then '{v}'" for k, v in CIRC.items())} end circunscripcion,
  mun, zona, puesto, puesn puesto_nombre, mesa, com comuna_cod, comn comuna_nombre, par partido_cod, parn partido_nombre,
  can candidato_cod, cann candidato_nombre, cast(votos as integer) votos from src""")
check = {f"MMV_2019_01 {CORP[k]}": int(v) for k, v in con.execute("select corp, sum(votos::bigint) from src group by 1 order by 1").fetchall()}
finish(con, "territoriales2019", check, [f"CSV rejects: {rej}"])
