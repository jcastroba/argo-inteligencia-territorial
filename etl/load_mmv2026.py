"""congreso2026_marzo (hidden comparison cut; congreso2026 itself now comes from load_congreso2026_escrutinio.py, cut
2026-07-17) and consultas2026 (not in the 2026-07-17 cut) from the national MMV escrutinio (2026-03-14), filtered to departamentoCodigo='01'. The MMV comuna field is not a real comuna (it repeats the
circunscripción), so comuna comes from Divipole 2026 through the pid."""
from common import *

SRC = P26 / "EscrutinioPH/Nuevo Reporte/Mmv20260314.csv"
CORP = {"001": "senado", "002": "camara", "006": "consulta", "007": "citrep"}
CIRC = {"NACIONAL": "nacional", "INDIGENAS": "indigena", "TERRITORIAL": "territorial", "AFRO-DESCENDIENTES": "afro", "CITREP": "citrep"}

con = connect()
con.execute(f"""create table src as select * from read_csv('{SRC.as_posix()}', delim=';', header=true, all_varchar=true, quote='')
                where departamentoCodigo='01'""")
con.execute(f"""create table allraw as select corporacionCodigo cc, case corporacionCodigo {' '.join(f"when '{k}' then '{v}'" for k, v in CORP.items())} end corporacion,
  case trim(circunscripcionNombre) {' '.join(f"when '{k}' then '{v}'" for k, v in CIRC.items())} end circunscripcion,
  municipioCodigo mun, zonaCodigo zona, puestoCodigo puesto, puestoNombre puesto_nombre, mesa, null comuna_cod, null comuna_nombre,
  partidoCodigo partido_cod, partidoNombre partido_nombre, candidatoCodigo candidato_cod, candidatoNombre candidato_nombre,
  cast(totalVotos as integer) votos from src""")
assert con.execute("select count(*) from allraw where corporacion is null or circunscripcion is null").fetchall()[0][0] == 0
src = {f"MMV2026 {c}": int(v) for c, v in con.execute("select corporacion, sum(votos::bigint) from allraw group by 1 order by 1").fetchall()}
note = ["Consultas: corporación 'consulta', partido = nombre de la consulta. Las 3 consultas se votaron en tarjetas separadas."]
for eid, where in [("congreso2026_marzo", "cc <> '006'"), ("consultas2026", "cc = '006'")]:
    con.execute(f"create or replace table raw as select * exclude (cc) from allraw where {where}")
    finish(con, eid, {k: v for k, v in src.items() if ("consulta" in k) == (eid == "consultas2026")}, note if eid == "consultas2026" else [])
