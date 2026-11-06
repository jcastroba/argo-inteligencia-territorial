"""Congreso 2018 (Senado, Cámara) por mesa, from datos.gov.co (Registraduría): vkjr-c6fe (Cámara), 75f2-fe2s (Senado).
Downloaded once (ndepto='ANTIOQUIA') to data/raw/_work/congreso2018/. No codes in the source: municipio by name
(-> 2019 MMV names), no party/candidate codes ('SOLO POR EL PARTIDO' = list vote)."""
import subprocess
from common import *

D = WORK / "congreso2018"
D.mkdir(exist_ok=True)
URL = "https://www.datos.gov.co/resource/{}.csv?$where=ndepto='ANTIOQUIA'&$limit=2000000"
FILES = {"camara": "vkjr-c6fe", "senado": "75f2-fe2s"}
for corp, rid in FILES.items():
    if not (D / f"{corp}2018_antioquia.csv").exists():
        subprocess.run(["curl", "-s", "-o", str(D / f"{corp}2018_antioquia.csv"), URL.format(rid)], check=True)

con = connect()
mm = con.execute(f"""select distinct mun, munn from read_csv('{(WORK / 'territoriales2019/MMV_2019_01_ANTIOQUIA.csv').as_posix()}', header=true,
    names={"dep,depn,mun,munn,a,b,c,d,e,f,g,h,i,j,k,l,m,n".split(",")}, all_varchar=true)""").df()
key = lambda s: re.sub(r"[^A-Z]", "", norm(re.sub("[ÑñÃ�]", "", s)))  # 2019 file dropped Ñ and hyphens
names = {key(r.munn): r.mun for r in mm.itertuples()}
CIRC = {"NACIONAL": "nacional", "INDIGENAS": "indigena", "TERRITORIAL DEPARTAMENTAL": "territorial", "AFRO-DESCENDIENTES": "afro"}
SPEC = {"VOTOS EN BLANCO": "996", "VOTOS NULOS": "997", "VOTOS NO MARCADOS": "998", "SOLO POR EL PARTIDO": "0"}
parts, check = [], {}
for corp in FILES:
    x = pd.read_csv(D / f"{corp}2018_antioquia.csv", dtype=str)
    check[f"datos.gov.co {FILES[corp]} ({corp})"] = int(x.votos.astype(int).sum())
    mun = x.nmpio.map(lambda s: names.get(key(s)))
    assert mun.notna().all(), set(x.nmpio[mun.isna()])
    parts.append(pd.DataFrame({"corporacion": corp, "circunscripcion": x.ncircunscripcion.map(CIRC), "mun": mun,
        "zona": x.zz.str.zfill(2), "puesto": x.pp.str.zfill(2), "puesto_nombre": x.npuesto, "mesa": x.mesa,
        "comuna_cod": None, "comuna_nombre": None, "partido_cod": None, "partido_nombre": x.partido,
        "candidato_cod": x.candidato.map(SPEC), "candidato_nombre": x.candidato, "votos": x.votos.astype(int)}))
raw = pd.concat(parts)
assert raw.circunscripcion.notna().all()
con.register("rawdf", raw)
con.execute("create table raw as select * from rawdf")
finish(con, "congreso2018", check, ["Sin códigos en la fuente: municipio por nombre; candidato_cod solo para especiales y lista (0).",
                                    "CEDE 2018 municipal (cross-check): Senado 2.088.271, Cámara 2.094.381."])
