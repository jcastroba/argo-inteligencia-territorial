"""Consultas Pacto Histórico 2025-10-26 (preconteo por mesa), xlsx sheet 'Table1', dep=1.
Corporaciones: consulta (presidencial), senado, camara (consultas internas para las listas de 2026)."""
from common import *

D = P25 / "IvanCepedaDatos/Consultas PH 2025"
FILES = {"consulta": "MMV-PRESIDENTE_CONSULTAS2025.xlsx", "senado": "MMV_PRECONTEO_CONGRESO_CONSULTAS2025.xlsx",
         "camara": "MMV_PRECONTEO_CAMARA_CONSULTAS2025.xlsx"}
parts, check = [], {}
for corp, f in FILES.items():
    x = pd.read_excel(D / f, sheet_name="Table1", engine="calamine")
    x = x[x.dep == 1]
    check[f] = int(x.votos.sum())
    parts.append(pd.DataFrame({
        "corporacion": corp, "circunscripcion": "territorial" if corp == "camara" else "nacional",
        "mun": x.mun.astype(int).map("{:03d}".format), "zona": x.zona.astype(int).map("{:02d}".format),
        "puesto": x.puesto.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(2), "puesto_nombre": x.nompue.astype(str).str.strip(),
        "mesa": x.mesa.astype(int).astype(str), "comuna_cod": None, "comuna_nombre": None,
        "partido_cod": x.codpar.astype(int).astype(str), "partido_nombre": x.partido.where(x.codpar != 0).map(lambda s: "PACTO HISTÓRICO" if isinstance(s, str) and "PACTO" in s.upper() else s),
        "candidato_cod": x.codcan.astype(int).astype(str), "candidato_nombre": x.nomcan.astype(str), "votos": x.votos.astype(int)}))
con = connect()
con.register("rawdf", pd.concat(parts))
con.execute("create table raw as select * from rawdf")
finish(con, "consultasph2025", check, ["Preconteo. Las tres consultas comparten partido PACTO HISTÓRICO (codpar 51-54 en la fuente)."])
