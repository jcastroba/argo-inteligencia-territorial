"""Territoriales 2023 (Gobernador, Asamblea, Alcalde, Concejo, JAL), mesa level, MMV escrutinio 2023-11-06.
DuckDB's quote-aware reader parses every row (0 rejects); the 'unquoted commas' only break naive split(',') readers.
Cross-check: IvanCepedaDatos/Regionales 2023/Regionales2023.csv (same layout without Cédula; = observatorio file of 2024-05)."""
from common import *

SRC = T / "Tecnicas/Prediccion Politica/Resultados/Regionales Antioquia 2023/MMV20231106.csv"
ALT = P25 / "IvanCepedaDatos/Regionales 2023/Regionales2023.csv"
N = "dep,depn,mun,munn,zona,puesto,puesn,mesa,com,comn,corp,corpn,circ,par,parn,can,ced,cann,votos".split(",")
CORP = {"001": "gobernador", "002": "asamblea", "003": "alcalde", "004": "concejo", "005": "jal"}
CIRC = {"001": "departamental", "002": "departamental", "003": "municipal", "004": "municipal", "005": "jal"}

con = connect()
con.execute(f"""create table src as select * from read_csv('{SRC.as_posix()}', header=true, names={N}, all_varchar=true,
                store_rejects=true) where dep='01'""")
rej = con.execute("select count(*) from reject_errors").fetchall()[0][0]
con.execute(f"""create table raw as select case corp {' '.join(f"when '{k}' then '{v}'" for k, v in CORP.items())} end corporacion,
  case corp {' '.join(f"when '{k}' then '{v}'" for k, v in CIRC.items())} end circunscripcion,
  mun, zona, puesto, puesn puesto_nombre, mesa, com comuna_cod, comn comuna_nombre, par partido_cod, parn partido_nombre,
  can candidato_cod, cann candidato_nombre, cast(votos as integer) votos from src""")
src = dict(con.execute("select corp, sum(votos::bigint) from src group by 1").fetchall())
alt = dict(con.execute(f"""select column10, sum(column17::bigint) from read_csv('{ALT.as_posix()}', header=false, skip=1, all_varchar=true)
                          where column00='01' group by 1""").fetchall())
check = {f"MMV20231106 {CORP[k]}": int(v) for k, v in sorted(src.items())}
check.update({f"Regionales2023.csv {CORP[k]}": int(v) for k, v in sorted(alt.items())})
finish(con, "territoriales2023", check, [f"CSV rejects (DuckDB quote-aware parser): {rej}",
       "Regionales2023.csv (observatorio, 2024) differs slightly from MMV20231106 in Asamblea (+29) and Concejo (-203): later escrutinio updates."])
