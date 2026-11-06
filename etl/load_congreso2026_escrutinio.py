"""Congreso 2026 Senado + Cámara from the observatorio zip
data/raw/registraduria/congreso2026/MMV_CONGRESO_2026.zip, escrutinio cut 2026-07-17:
  MMV_CONGRESO_2026/mmvESCRUTINIOCongreso2026.zip :: MMV_9999.csv (';'-separated, 9.75 GB, national)
The CSV is stream-filtered to departamento 01 into data/raw/_work/congreso2026 (MD5 of the whole stream checked
against HASH_MMV_9999.txt). Layout: 'Estructuras Basicas (1808).pdf'; names from ArchivosBasicos (CANDIDATOS,
PARTIDOS, DIVIPOL). The cut has no CITREP and no consultas: CITREP comes from the 2026-03-14 MMV and
consultas2026 stays in load_mmv2026.py. Codes are padded to the 5-digit form of the 2026-03-14 MMV so both cuts compare by code.
The MMV comuna field is not a real comuna, so comuna comes from Divipole 2026 through the pid."""
import hashlib, io, zipfile
from common import *

ZIP = PC / "data/raw/registraduria/congreso2026/MMV_CONGRESO_2026.zip"
OUT = WORK / "congreso2026" / "MMV_9999_dep01.csv"
CORP = {"001": "senado", "002": "camara"}
CIRC = {"0": "nacional", "1": "territorial", "4": "indigena", "5": "afro"}


def escrutinio(z):
    return zipfile.ZipFile(z.open("MMV_CONGRESO_2026/mmvESCRUTINIOCongreso2026.zip"))


def extract_dep01(z):
    """Stream MMV_9999.csv once: MD5 of every byte, keep only lines of departamento 01. Nothing is extracted to disk."""
    if OUT.exists():
        return
    e = escrutinio(z)
    want = re.search(r"MD5\s*:\s*([0-9a-f]{32})", e.read("HASH_MMV_9999.txt").decode("utf-16")).group(1)
    md5, tail, n = hashlib.md5(), b"", 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".part")
    with e.open("MMV_9999.csv") as f, open(tmp, "wb") as w:
        while chunk := f.read(1 << 24):
            md5.update(chunk)
            buf = tail + chunk
            cut = buf.rfind(b"\n") + 1
            buf, tail = buf[:cut], buf[cut:]
            if b"9999;01;" in buf:
                keep = [l for l in buf.split(b"\n") if l.startswith(b"9999;01;")]
                w.write(b"\n".join(keep) + b"\n")
                n += len(keep)
    assert not tail.strip(), "file does not end in newline"
    assert md5.hexdigest() == want, f"MD5 mismatch: {md5.hexdigest()} != {want}"
    tmp.replace(OUT)
    print(f"MD5 ok ({want}); {n} filas dep 01 -> {OUT}")


MMV_COLS = ["fx", "dep", "mun", "zona", "puesto", "mesa", "comuna", "corp", "circ", "par", "cand", "votos", "x"]


def extract_nacional(z):
    """Second stream pass: national totals by (dep, corp, circ, par, cand) -> NAC parquet. Used by
    data/etl_congreso2026.py for the national top 5 and the D'Hondt seat estimate (Senado is national)."""
    if NAC.exists():
        return
    import pyarrow as pa, pyarrow.csv as pc, pyarrow.parquet as pq
    keys = ["dep", "corp", "circ", "par", "cand"]
    ro = pc.ReadOptions(column_names=MMV_COLS)
    co = pc.ConvertOptions(column_types={c: pa.string() for c in keys} | {"votos": pa.int64()}, include_columns=keys + ["votos"])
    parts, tail = [], b""
    with escrutinio(z).open("MMV_9999.csv") as f:
        while chunk := f.read(1 << 26):
            buf = tail + chunk
            cut = buf.rfind(b"\n") + 1
            buf, tail = buf[:cut], buf[cut:]
            t = pc.read_csv(io.BytesIO(buf), read_options=ro, parse_options=pc.ParseOptions(delimiter=";"), convert_options=co)
            parts.append(t.group_by(keys).aggregate([("votos", "sum")]).rename_columns(keys + ["votos"]))
    t = pa.concat_tables(parts).group_by(keys).aggregate([("votos", "sum")]).rename_columns(keys + ["votos"])
    pq.write_table(t, NAC)
    print(f"nacional: {t.num_rows} filas, {pa.compute.sum(t['votos'])} votos -> {NAC}")


def basicos(z):
    b = zipfile.ZipFile(z.open("MMV_CONGRESO_2026/ArchivosBasicosDiaElectoralCOngreso2026.zip"))
    get = lambda k: b.read(next(n for n in b.namelist() if n.rsplit("/", 1)[-1].startswith(k))).decode("latin-1").splitlines()
    return {k: [l for l in get(k) if l.strip()] for k in ("CANDIDATOS", "PARTIDOS", "DIVIPOL")}


def candidatos(B):
    """CANDIDATOS (+ blanco/nulo/no marcado) keyed like the MMV: corp, circ, dkey (dep for Cámara territorial, else ''),
    par (5 digits), cand (int). Name: list header -> party name (PARTIDOS); person -> 'NOMBRE APELLIDO'."""
    par = {l[:5]: l[5:205].strip() for l in B["PARTIDOS"]}
    c = pd.DataFrame([{"corp": l[:3], "circ": l[3], "dkey": l[4:6] if l[:4] == "0021" else "", "par": l[11:16], "cand": int(l[16:19]),
                       "nombre": f"{l[20:70].strip()} {l[70:120].strip()}", "cedula": l[120:135].strip() or None} for l in B["CANDIDATOS"]])
    c["partido_nombre"] = c.par.map(par)
    assert c.partido_nombre.notna().all() and not c.duplicated(["corp", "circ", "dkey", "par", "cand"]).any()
    return c


NAC = WORK / "congreso2026" / "MMV_9999_nacional_agg.parquet"
CAND_CSV = WORK / "congreso2026" / "candidatos.csv"
MARZO = P26 / "EscrutinioPH/Nuevo Reporte/Mmv20260314.csv"

if __name__ == "__main__":
    z = zipfile.ZipFile(ZIP)
    extract_dep01(z)
    extract_nacional(z)
    B = basicos(z)
    cand = candidatos(B)
    cand.to_csv(CAND_CSV, index=False, encoding="utf-8")
    pue = pd.DataFrame([{"mun": l[2:5], "zona": l[5:7], "puesto": l[7:9], "puesto_nombre": l[51:91].strip()} for l in B["DIVIPOL"] if l[:2] == "01"])
    con = connect()
    con.register("cand", cand)
    con.register("pue", pue)
    cols = ", ".join(f"'{c}': 'VARCHAR'" for c in MMV_COLS)
    con.execute(f"""create table esc as select mun, right(zona, 2) zona, puesto, mesa, corp, circ, lpad(par, 5, '0') par, cand::int cc,
          case when corp = '002' and circ = '1' then dep else '' end dkey, votos::int votos
        from read_csv('{OUT.as_posix()}', delim=';', header=false, quote='', columns={{{cols}}}) where dep = '01'""")
    assert con.execute("select count(*) from esc where corp not in ('001','002')").fetchall()[0][0] == 0
    # specials (996/997/998) carry party 0 and are not in CANDIDATOS; everything else must be
    bad = con.execute("""select corp, circ, par, cc, sum(votos) from esc where cc not in (996, 997, 998)
        and not exists (select 1 from cand where cand.corp = esc.corp and cand.circ = esc.circ and cand.dkey = esc.dkey and cand.par = esc.par and cand.cand = esc.cc)
        group by all""").fetchall()
    assert not bad, bad
    assert con.execute("select count(*) from esc anti join pue using (mun, zona, puesto)").fetchall()[0][0] == 0
    con.execute(f"""create table raw as select case esc.corp {' '.join(f"when '{k}' then '{v}'" for k, v in CORP.items())} end corporacion,
          case esc.circ {' '.join(f"when '{k}' then '{v}'" for k, v in CIRC.items())} end circunscripcion,
          mun, zona, puesto, puesto_nombre, mesa, null comuna_cod, null comuna_nombre,
          case when cc in (996, 997, 998) then null else esc.par end partido_cod, cand.partido_nombre,
          lpad(cc::varchar, 5, '0') candidato_cod, cand.nombre candidato_nombre, votos
        from esc join pue using (mun, zona, puesto)
        left join cand on cand.corp = esc.corp and cand.circ = esc.circ and cand.dkey = esc.dkey and cand.par = esc.par and cand.cand = esc.cc""")
    assert con.execute("select count(*) from raw where corporacion is null or circunscripcion is null").fetchall()[0][0] == 0
    src = {f"Escrutinio MMV 2026-07-17 {c} (dep 01)": int(v) for c, v in
           con.execute("select corporacion, sum(votos::bigint) from raw group by 1 order by 1").fetchall()}
    # independent stream pass (national aggregate) must give the same dep-01 totals per corporation
    nac = dict(con.execute(f"select corp, sum(votos) from '{NAC.as_posix()}' where dep = '01' group by 1").fetchall())
    assert nac == dict(con.execute("select corp, sum(votos::bigint) from esc group by 1").fetchall()), nac
    # The 2026-07-17 cut carries only Senado and Cámara: CITREP stays on the 2026-03-14 MMV (as in load_mmv2026.py).
    assert set(nac) == {"001", "002"}, nac
    con.execute(f"""insert into raw select 'citrep', 'citrep', municipioCodigo, zonaCodigo, puestoCodigo, puestoNombre, mesa, null, null,
          partidoCodigo, partidoNombre, candidatoCodigo, candidatoNombre, cast(totalVotos as integer)
        from read_csv('{MARZO.as_posix()}', delim=';', header=true, all_varchar=true, quote='')
        where departamentoCodigo = '01' and corporacionCodigo = '007'""")
    src["MMV 2026-03-14 citrep (dep 01)"] = int(con.execute("select sum(votos) from raw where corporacion = 'citrep'").fetchall()[0][0])
    finish(con, "congreso2026", src, [
        f"Senado y Cámara: {ZIP.parent.name}/{ZIP.name} :: mmvESCRUTINIOCongreso2026.zip/MMV_9999.csv (corte 2026-07-17; MD5 verificado "
        "con HASH_MMV_9999.txt). Nombres de ArchivosBasicos (CANDIDATOS, PARTIDOS, DIVIPOL).",
        "CITREP no viene en el corte 2026-07-17 (solo Senado y Cámara): sale del MMV 2026-03-14. Las consultas (consultas2026) tampoco.",
        "El corte 2026-03-14 de Senado/Cámara queda como congreso2026_marzo (oculto) para comparar."])
