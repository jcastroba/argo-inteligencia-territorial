"""Presidencia 2022 1V/2V, MMV nacional por mesa (';', latin-1, padded names), DEP=01."""
from common import *

for v in ("1v", "2v"):
    src = P25 / f"IvanCepedaDatos/Presidencia 2022/MMV_NACIONAL_PRESIDENTE_2022_{v}.csv"
    con = connect()
    con.execute(f"""create table src as select * from read_csv('{src.as_posix()}', delim=';', header=true, all_varchar=true,
                    encoding='latin-1') where DEP='01'""")
    con.execute("""create table raw as select 'presidente' corporacion, 'nacional' circunscripcion, MUN mun, ZONA zona, PUESTO puesto,
      trim(PUESNOMBRE) puesto_nombre, MESA mesa, null comuna_cod, null comuna_nombre, PAR partido_cod, trim(PARNOMBRE) partido_nombre,
      CAN candidato_cod, trim(CANNOMBRE) candidato_nombre, cast(VOTOS as integer) votos from src""")
    tot = con.execute("select sum(VOTOS::bigint) from src").fetchall()[0][0]
    finish(con, f"presidencia2022_{v}", {f"MMV_NACIONAL_PRESIDENTE_2022_{v} DEP=01": int(tot)})
