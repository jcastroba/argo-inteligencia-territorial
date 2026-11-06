"""Shared pieces of the canonical electoral ETL (Antioquia).

Each loader builds a DuckDB table `raw` with RAW_COLS and calls finish(); finish() adds codes,
assigns pid (puesto crosswalk), normalizes parties, writes data/canon/<id>.parquet and the
frontend JSON (app/public/data/elecciones/<id>/...).
"""
import json, re, pathlib, unicodedata
import duckdb, pandas as pd
from rapidfuzz import fuzz
from unidecode import unidecode

T = pathlib.Path(r"D:/Personal/Todo")
P25, P26 = T / "Proyectos/Proyectos 2025", T / "Proyectos/Proyectos 2026"
PC = P26 / "PC"
CANON, WORK = PC / "data/canon", PC / "data/raw/_work"
APP = PC / "app/public/data"
for d in (CANON, WORK, APP, CANON / "validacion"):
    d.mkdir(parents=True, exist_ok=True)

REG2DANE = {k[3:]: v for k, v in json.load(open(P26 / "DashboardAnAGain/public/data/reg-to-divipola.json")).items()}
DANE2REG = {v: k for k, v in REG2DANE.items()}
assert len(REG2DANE) == 125 and len(DANE2REG) == 125
DIVIPOLE = P26 / "GeoCamara/Datos/divipole_2026_antioquia.csv"

# Catalog. corps = (slug, label) in display order; only the ones present in the parquet are published.
CORP_N = {"presidente": "Presidencia", "senado": "Senado", "camara": "Cámara", "consulta": "Consulta",
          "gobernador": "Gobernación", "alcalde": "Alcaldía", "asamblea": "Asamblea", "concejo": "Concejo",
          "jal": "JAL", "citrep": "CITREP"}
ELECCIONES = {
    "presidencia2018_1v": ("2018-05-27", "Presidencia 2018 · 1ª vuelta", "escrutinio", "municipio", "CEDE (Registraduría) por municipio"),
    "presidencia2018_2v": ("2018-06-17", "Presidencia 2018 · 2ª vuelta", "escrutinio", "municipio", "CEDE (Registraduría) por municipio"),
    "congreso2018": ("2018-03-11", "Congreso 2018", "escrutinio", "mesa", "Registraduría vía datos.gov.co (vkjr-c6fe, 75f2-fe2s)"),
    "territoriales2019": ("2019-10-27", "Territoriales 2019", "escrutinio", "mesa", "Registraduría MMV 2019 Antioquia"),
    "territoriales2019_cede": ("2019-10-27", "Territoriales 2019 (CEDE)", "escrutinio", "municipio", "CEDE (Registraduría) por municipio"),
    "congreso2022": ("2022-03-13", "Congreso 2022", "escrutinio", "mesa", "Registraduría MMV Congreso 2022"),
    "consultaph2022": ("2022-03-13", "Consulta Pacto Histórico 2022", "preconteo", "puesto", "Registraduría preconteo (API) por puesto"),
    "presidencia2022_1v": ("2022-05-29", "Presidencia 2022 · 1ª vuelta", "escrutinio", "mesa", "Registraduría MMV Presidente 2022 1V"),
    "presidencia2022_2v": ("2022-06-19", "Presidencia 2022 · 2ª vuelta", "escrutinio", "mesa", "Registraduría MMV Presidente 2022 2V"),
    "territoriales2023": ("2023-10-29", "Territoriales 2023", "escrutinio", "mesa", "Registraduría MMV 2023-11-06"),
    "consultasph2025": ("2025-10-26", "Consultas Pacto Histórico 2025", "preconteo", "mesa", "Registraduría MMV preconteo consultas 2025"),
    "congreso2026": ("2026-03-08", "Congreso 2026", "escrutinio", "mesa", "Registraduría MMV escrutinio 2026-07-17"),
    "consultas2026": ("2026-03-08", "Consultas interpartidistas 2026", "escrutinio", "mesa", "Registraduría MMV 2026-03-14"),  # not in the 2026-07-17 cut
    "congreso2026_marzo": ("2026-03-08", "Congreso 2026 (corte 2026-03-14)", "escrutinio", "mesa", "Registraduría MMV 2026-03-14"),
    "presidencia2026_1v": ("2026-05-31", "Presidencia 2026 · 1ª vuelta", "escrutinio", "mesa", "Registraduría MMV escrutinio Presidente 1V 2026 (observatorio)"),
    "presidencia2026_2v": ("2026-06-21", "Presidencia 2026 · 2ª vuelta", "escrutinio", "mesa", "Registraduría MMV escrutinio Presidente 2V 2026 (observatorio)"),
    "presidencia2026_1v_preconteo": ("2026-05-31", "Presidencia 2026 · 1ª vuelta (preconteo)", "preconteo", "mesa", "Registraduría MMV preconteo Presidente 1V 2026 (observatorio)"),
    "presidencia2026_2v_preconteo": ("2026-06-21", "Presidencia 2026 · 2ª vuelta (preconteo)", "preconteo", "mesa", "Registraduría MMV preconteo Presidente 2V 2026 (observatorio)"),
}
# Per-corporation source when it differs from the election's (the 2026-07-17 Congreso cut has only Senado/Cámara).
FUENTE_CORP = {("congreso2026", "citrep"): "Registraduría MMV 2026-03-14 (CITREP no viene en el corte de escrutinio 2026-07-17)"}
HIDDEN = {"territoriales2019_cede", "presidencia2026_1v_preconteo", "presidencia2026_2v_preconteo", "congreso2026_marzo"}  # parquet only (cross-check), not in the frontend catalog

COLS = ["eleccion_id", "fecha", "tipo", "corporacion", "circunscripcion", "dane_mun", "reg_mun", "zona", "puesto_reg",
        "puesto_nombre", "pid", "mesa", "comuna_cod", "comuna_nombre", "partido_cod", "partido_nombre", "partido_norm",
        "candidato_cod", "candidato_nombre", "es_persona", "votos"]
# What a loader's `raw` table must have (mun = 3-digit Registraduría code, or dane_mun for CEDE).
RAW_COLS = ["corporacion", "circunscripcion", "mun", "zona", "puesto", "puesto_nombre", "mesa", "comuna_cod",
            "comuna_nombre", "partido_cod", "partido_nombre", "candidato_cod", "candidato_nombre", "votos"]
SPECIAL = {996: "VOTOS EN BLANCO", 997: "VOTOS NULOS", 998: "VOTOS NO MARCADOS"}
LISTA = "VOTOS POR LA LISTA"


def connect():
    return duckdb.connect(config={"memory_limit": "6GB", "preserve_insertion_order": False})


# ---------------------------------------------------------------- text
def norm(s):
    if s is None or (isinstance(s, float) and s != s):
        return ""
    s = unidecode(str(s).replace("\ufffd", "")).upper()
    return re.sub(r"\s+", " ", s).strip()


_PUESTO_SUBS = [  # applied on the punctuation-free string, word-bounded
    (r"^(PUESTO|PTO|P) ", ""), (r"\bINSTITUCION EDUCATIVA\b", "IE"), (r"\bINST EDUC\b", "IE"), (r"\bINST EDU\b", "IE"),
    (r"\bI E\b", "IE"), (r"\bCENTRO EDUCATIVO RURAL\b", "CER"), (r"\bC E R\b", "CER"), (r"\bCENTRO EDUCATIVO\b", "CE"),
    (r"\bC E\b", "CE"), (r"\bSECCION ESCUELA\b", "SEC ESC"), (r"\bSECC?\b", "SEC"), (r"\bESCUELA\b", "ESC"),
    (r"\bCOLEGIO\b", "COL"), (r"\bCORREGIMIENTO\b", "CORR"), (r"\bNUMERO\b", "NO"), (r"\bN(O|RO)? (?=\d)", ""),
]


def normalize_puesto_name(name):
    """GeoCamara's normalize_puesto_name, extended: also drops punctuation and unifies IE/CE/ESC variants."""
    s = re.sub(r"[^A-Z0-9 ]", " ", norm(name))
    s = re.sub(r"\s+", " ", s).strip()
    for a, b in _PUESTO_SUBS:
        s = re.sub(a, b, s)
    return re.sub(r"\s+", " ", s).strip()


GENERIC = {"IE", "IER", "CER", "CE", "ESC", "SEC", "COL", "SEDE", "SD", "RURAL", "URBANA", "PRINCIPAL", "CENTRAL",
           "CENTRO", "EDUCATIVO", "EDUCATIVA", "INSTITUCION", "INST", "EDU", "EDUC", "IEDU", "DE", "LA", "EL", "LOS", "LAS", "DEL"}


def core(k):
    """Puesto name without type words (IE/CER/ESC/...): 'IER PORCESITO' -> 'PORCESITO'. Used for fuzzy scores."""
    return " ".join(t for t in k.split() if t not in GENERIC) or k


def clean_comuna(s):
    """'01COMUNA 1 POPULAR' / 'COMUNA 1 POPULAR' -> 'POPULAR'; 'CORR.  SAN ANTONIO DE PRADO' -> 'CORREGIMIENTO SAN ANTONIO DE PRADO'."""
    s = re.sub(r"^\d+\s*", "", norm(s)).replace("CORREGIMIENT O", "CORREGIMIENTO")
    s = re.sub(r"^COMUNA\s*\d*\s*-?\s*", "", s)
    s = re.sub(r"^CORR\.?\s+", "CORREGIMIENTO ", s)
    return s or None


# ---------------------------------------------------------------- parties
# partido_norm: first matching regex (on the normalized, accent-free name) wins; otherwise the cleaned raw name.
# Coalitions keep their own name unless one party clearly brands it (e.g. "COALICION PACTO HISTORICO").
PARTY_RULES = [
    (r"PACTO HISTORICO", "PACTO HISTÓRICO"),
    (r"CENTRO DEMOCRATICO", "CENTRO DEMOCRÁTICO"),
    (r"NUEVO LIBERALISMO", "NUEVO LIBERALISMO"),
    (r"^(PARTIDO )?LIBERAL( COLOMBIANO)?$", "PARTIDO LIBERAL"),
    (r"^(PARTIDO )?CONSERVADOR( COLOMBIANO)?$", "PARTIDO CONSERVADOR"),
    (r"UNION POR LA GENTE|PARTIDO DE LA U\b|SOCIAL DE UNIDAD NACIONAL|^PARTIDO DE LA U$", "PARTIDO DE LA U"),
    (r"^(PARTIDO )?CAMBIO RADICAL$", "CAMBIO RADICAL"),
    (r"^(PARTIDO )?ALIANZA VERDE$", "ALIANZA VERDE"),
    (r"POLO DEMOCRATICO", "POLO DEMOCRÁTICO"),
    (r"COLOMBIA HUMANA", "COLOMBIA HUMANA"),
    (r"^(PARTIDO )?COMUNES$|FUERZA ALTERNATIVA REVOLUCIONARIA", "COMUNES"),
    (r"\bMIRA\b", "MIRA"),
    (r"COLOMBIA JUSTA LIBRES", "COLOMBIA JUSTA LIBRES"),
    (r"^(PARTIDO |MOVIMIENTO )?CREEMOS$|^CREEMOS\b", "CREEMOS"),
    (r"SALVACION NACIONAL", "SALVACIÓN NACIONAL"),
    (r"LIGA DE GOBERNANTES ANTICORRUPCION", "LIGA DE GOBERNANTES ANTICORRUPCIÓN"),
    (r"^DIGNIDAD( Y)?( COMPROMISO)?$", "DIGNIDAD Y COMPROMISO"),
    (r"^EN MARCHA$", "EN MARCHA"),
    (r"ALIANZA DEMOCRATICA AMPLIA", "ALIANZA DEMOCRÁTICA AMPLIA"),
    (r"ALIANZA SOCIAL INDEPENDIENTE|^ASI\b|\bASI$", "ALIANZA SOCIAL INDEPENDIENTE (ASI)"),
    (r"AUTORIDADES INDIGENAS DE COLOMBIA|\bAICO\b", "AICO"),
    (r"MOVIMIENTO ALTERNATIVO INDIGENA|\bMAIS\b", "MAIS"),
    (r"CENTRO ESPERANZA", "COALICIÓN CENTRO ESPERANZA"),
    (r"FUERZA CIUDADANA", "FUERZA CIUDADANA"),
    (r"ESTAMOS LISTAS", "ESTAMOS LISTAS COLOMBIA"),
    (r"GENTE EN MOVIMIENTO", "GENTE EN MOVIMIENTO"),
    (r"^(PARTIDO )?(POLITICO )?LA FUERZA( DE LA PAZ)?$", "LA FUERZA DE LA PAZ"),  # renamed 'PARTIDO POLÍTICO LA FUERZA' in 2026
    (r"INDEPENDIENTES", "INDEPENDIENTES"),
    (r"ALIANZA POR COLOMBIA", "ALIANZA POR COLOMBIA"),
    (r"AHORA COLOMBIA", "AHORA COLOMBIA"),
    (r"PARTIDO (ECOLOGISTA )?COLOMBIA RENACIENTE", "COLOMBIA RENACIENTE"),
    (r"^(PARTIDO )?(SOMOS|SOMOS COLOMBIA)$", "SOMOS"),
]


# Unanchored probes, only to detect multi-party coalitions ("COALICION CAMBIO RADICAL - MIRA").
LOOSE = [(r"CAMBIO RADICAL", "CAMBIO RADICAL"), (r"CONSERVADOR", "PARTIDO CONSERVADOR"), (r"(?<!NUEVO )LIBERAL(?!ISMO)", "PARTIDO LIBERAL"),
         (r"\bVERDE\b", "ALIANZA VERDE"), (r"\bPOLO\b", "POLO DEMOCRÁTICO"), (r"\bLA U\b", "PARTIDO DE LA U"), (r"CREEMOS", "CREEMOS"),
         (r"EN MARCHA", "EN MARCHA"), (r"\bASI\b", "ALIANZA SOCIAL INDEPENDIENTE (ASI)")]


def partido_norm(raw):
    s = norm(raw)
    if not s or s in ("N/A", "CANDIDATOS TOTALES", "NAN", "NONE"):
        return None
    k = re.sub(r"[^A-Z0-9 ]", " ", s)
    k = re.sub(r"\s+", " ", k).strip()
    k = re.sub(r"^(PARTIDO POLITICO|PARTIDO|MOVIMIENTO POLITICO|MOVIMIENTO|AGRUPACION POLITICA|GSC|G S C) ", "", k)
    hits = {name for pat, name in PARTY_RULES if re.search(pat, k)}
    loose = hits | {name for pat, name in LOOSE if re.search(pat, k)}
    if len(loose) > 1:
        hits = loose
    if len(hits) == 1:  # 2+ hits = multi-party coalition ("ASI - MIRA"): keep its own name
        return hits.pop()
    return re.sub(r'\s*"\s*', '"', s).replace('""', '"').strip(' "')


# ---------------------------------------------------------------- puestos registry / crosswalk
REG_PATH, XW_PATH = CANON / "puestos.parquet", CANON / "puesto_crosswalk.csv"


def _anchor():
    d = pd.read_csv(DIVIPOLE, dtype=str)
    d = d[d.cod1 == "01"].copy()
    d["dane_mun"] = d.cod2.map(REG2DANE)
    assert d.dane_mun.notna().all() and d.dane_mun.nunique() == 125
    d = d.sort_values(["dane_mun", "cod3", "cod4"])
    d["pid"] = "ANT-" + d.dane_mun + "-" + (d.groupby("dane_mun").cumcount() + 1).map("{:04d}".format)
    com = d.comuna.fillna("")
    return pd.DataFrame({"pid": d.pid, "dane_mun": d.dane_mun, "nombre": d.puesto, "comuna": com.str[:2].where(com != "", None),
                         "comuna_nombre": com.map(clean_comuna), "zona": d.cod3, "puesto": d.cod4,
                         "lat": d.lat.astype(float), "lng": d.lng.astype(float), "fuente": "divipole2026",
                         "potencial": d.total.str.replace(".", "", regex=False).astype(int)})


def load_registry():
    return pd.read_parquet(REG_PATH) if REG_PATH.exists() else _anchor()


def match_puestos(eid, P):
    """P: one row per election puesto [puesto_reg, dane_mun, zona, puesto, nombre, comuna_cod].
    Order: exact normalized name in municipio -> token_set_ratio>=90 in municipio(+comuna) -> same zona-puesto
    code with score>=70 -> new pid. One election puesto per pid (greedy by score). Returns crosswalk df."""
    reg = load_registry()
    xw = pd.read_csv(XW_PATH, dtype=str) if XW_PATH.exists() else pd.DataFrame(columns=["eleccion_id", "pid"])
    xw = xw[xw.eleccion_id != eid]
    reg = reg[(reg.fuente != eid) | reg.pid.isin(xw.pid)]  # re-run safe: drop pids this election created
    reg = reg.assign(k=reg.nombre.map(normalize_puesto_name))
    reg["c"] = reg.k.map(core)
    P = P.assign(k=P.nombre.map(normalize_puesto_name)).reset_index(drop=True)
    P["c"] = P.k.map(core)
    res, taken = {}, set()

    def greedy(pairs, metodo):
        for score, i, pid in sorted(pairs, key=lambda x: (-x[0], x[1])):
            if i not in res and pid not in taken:
                res[i] = (pid, metodo, score)
                taken.add(pid)

    by_mun = {m: g for m, g in reg.groupby("dane_mun")}
    for step in ("exacto", "fuzzy", "codigo"):
        pairs = []
        for i, p in P.iterrows():
            if i in res:
                continue
            g = by_mun.get(p.dane_mun)
            if g is None:
                continue
            for r in g.itertuples():
                if r.pid in taken:
                    continue
                same_code = r.zona == p.zona and r.puesto == p.puesto
                if step == "exacto":
                    if r.k == p.k:
                        pairs.append((100 + same_code, i, r.pid))
                    continue
                if step == "fuzzy" and p.comuna_cod and r.comuna and p.comuna_cod != r.comuna:
                    continue
                if step == "codigo" and not same_code:
                    continue
                sc = max(fuzz.token_set_ratio(p.k, r.k), fuzz.ratio(p.c, r.c))
                if step == "codigo" and "CABECERA MUNICIPAL" in p.k:  # aggregated urban puesto of small municipios
                    sc = max(sc, 70)
                if sc >= (90 if step == "fuzzy" else 70):
                    pairs.append((sc, i, r.pid))
        greedy(pairs, step)
    # new pids for the rest
    nxt = reg.pid.str[-4:].astype(int).groupby(reg.dane_mun).max().to_dict()
    new = []
    for i, p in P.iterrows():
        if i in res:
            continue
        n = nxt.get(p.dane_mun, 0) + 1
        nxt[p.dane_mun] = n
        pid = f"ANT-{p.dane_mun}-{n:04d}"
        res[i] = (pid, "nuevo", 0)
        new.append({"pid": pid, "dane_mun": p.dane_mun, "nombre": p.nombre, "comuna": p.comuna_cod,
                    "comuna_nombre": p.get("comuna_nombre"), "zona": p.zona, "puesto": p.puesto,
                    "lat": None, "lng": None, "fuente": eid, "potencial": None})
    reg = pd.concat([reg.drop(columns="k"), pd.DataFrame(new)], ignore_index=True)
    reg["lat"], reg["lng"] = reg.lat.astype(float), reg.lng.astype(float)
    reg.to_parquet(REG_PATH, index=False)
    out = pd.DataFrame([{"eleccion_id": eid, "puesto_reg": P.puesto_reg[i], "puesto_nombre": P.nombre[i],
                         "pid": v[0], "metodo": v[1], "score": int(v[2])} for i, v in res.items()])
    pd.concat([xw, out], ignore_index=True).to_csv(XW_PATH, index=False)
    out[out.metodo == "nuevo"].to_csv(CANON / f"unmatched_{eid}.csv", index=False)
    return out


# ---------------------------------------------------------------- finish
def finish(con, eid, source_check=None, notes=()):
    """`raw` table -> canonical parquet + JSON. source_check: {label: votes} totals read straight from the source."""
    fecha, nombre, tipo, nivel, fuente = ELECCIONES[eid]
    con.register("m", pd.DataFrame({"mun": list(REG2DANE), "dane": list(REG2DANE.values())}))
    has_dane = "dane_mun" in [r[0] for r in con.execute("describe raw").fetchall()]
    if has_dane:
        con.register("m", pd.DataFrame({"mun": list(REG2DANE), "dane": list(REG2DANE.values())}))
        con.execute("create or replace table r2 as select raw.*, m.mun reg3, raw.dane_mun dane from raw left join m on m.dane=raw.dane_mun")
    else:
        con.execute("create or replace table r2 as select raw.*, m.mun reg3, m.dane from raw left join m using (mun)")
    bad = con.execute("select count(*), sum(votos) from r2 where reg3 is null").fetchall()[0]
    nmun = con.execute("select count(distinct dane) from r2 where reg3 is not null").fetchall()[0][0]
    con.execute("delete from r2 where reg3 is null")
    # puestos -> pid
    xw = None
    if nivel != "municipio":
        P = con.execute("""select '01-'||reg3||'-'||zona||'-'||puesto puesto_reg, any_value(dane) dane_mun, any_value(zona) zona,
              any_value(puesto) puesto, mode(puesto_nombre) nombre, mode(nullif(comuna_cod,'00')) comuna_cod,
              mode(comuna_nombre) filter (where nullif(comuna_cod,'00') is not null) comuna_nombre
            from r2 group by 1""").df()
        P["nombre"] = P.nombre.fillna("").str.strip()
        P["comuna_nombre"] = P.comuna_nombre.map(lambda s: clean_comuna(s) if s else None)
        xw = match_puestos(eid, P)
        reg = load_registry()
        con.register("xw", xw[["puesto_reg", "pid"]])
        con.register("reg", reg[["pid", "comuna", "comuna_nombre"]])
    else:
        con.register("xw", pd.DataFrame({"puesto_reg": pd.Series(dtype=str), "pid": pd.Series(dtype=str)}))
        con.register("reg", pd.DataFrame({"pid": pd.Series(dtype=str), "comuna": pd.Series(dtype=str), "comuna_nombre": pd.Series(dtype=str)}))
    partidos = con.execute("select distinct partido_nombre from r2").df().partido_nombre
    con.register("pn", pd.DataFrame({"partido_nombre": partidos, "partido_norm": partidos.map(partido_norm)}))
    cns = con.execute("select distinct comuna_nombre from r2 where comuna_nombre is not null").df().comuna_nombre
    con.register("cn", pd.DataFrame({"comuna_nombre": cns, "cn": cns.map(clean_comuna)}))
    # comuna: source code when meaningful, else the registry's (divipole 2026 for anchored pids)
    sp = " ".join(f"when {k} then '{v}'" for k, v in SPECIAL.items())
    con.execute(f"""create or replace table canon as
      select '{eid}' eleccion_id, date '{fecha}' fecha, '{tipo}' tipo, corporacion, circunscripcion, dane dane_mun,
        '01-'||reg3 reg_mun, zona, case when zona is not null then '01-'||reg3||'-'||zona||'-'||puesto end puesto_reg,
        trim(puesto_nombre) puesto_nombre, xw.pid, try_cast(mesa as integer) mesa,
        {_med_sql("coalesce(nullif(comuna_cod,'00'), reg.comuna)")} comuna_cod,
        case when nullif(comuna_cod,'00') is not null then cn.cn else reg.comuna_nombre end comuna_nombre,
        case when cc in (996,997,998) then null else partido_cod end partido_cod,
        case when cc in (996,997,998) then null else trim(r2.partido_nombre) end partido_nombre,
        case when cc in (996,997,998) then null else pn.partido_norm end partido_norm,
        candidato_cod,
        case cc {sp} when 0 then '{LISTA}' else regexp_replace(trim(candidato_nombre), '\\s+', ' ', 'g') end candidato_nombre,
        coalesce(cc not in (0,996,997,998), true) es_persona, cast(votos as integer) votos
      from (select *, try_cast(candidato_cod as integer) cc from r2) r2
      left join xw on xw.puesto_reg = '01-'||reg3||'-'||zona||'-'||puesto
      left join reg using (pid) left join pn using (partido_nombre) left join cn on cn.comuna_nombre = r2.comuna_nombre
      where votos <> 0""")
    con.execute(f"copy (select {', '.join(COLS)} from canon order by corporacion, circunscripcion, dane_mun, pid, mesa) to '{CANON / (eid + '.parquet')}' (format parquet, compression zstd)")
    # validation
    tot = con.execute("select corporacion, circunscripcion, count(*) n, sum(votos) v from canon group by all order by 1, 2").df()
    val = {"eleccion_id": eid, "filas": int(tot.n.sum()), "votos": int(tot.v.sum()), "municipios": nmun,
           "filas_sin_municipio": int(bad[0]), "votos_sin_municipio": int(bad[1] or 0),
           "por_corp": tot.astype({"n": int, "v": int}).to_dict("records"), "fuente": source_check or {}, "notas": list(notes)}
    if xw is not None:
        val["puestos"] = int(len(xw))
        val["metodo"] = xw.metodo.value_counts().to_dict()
        val["match_rate"] = round(float((xw.metodo != "nuevo").mean()), 4)
    json.dump(val, open(CANON / "validacion" / f"{eid}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=int)
    print(json.dumps({k: v for k, v in val.items() if k != "por_corp"}, ensure_ascii=False, default=int))
    print(tot.to_string())
    build_json(con, eid)
    write_catalog()


# Medellín corregimientos: Registraduría 17-21 -> the 50..90 codes used by the comunas map (by name, same in 2022-2026).
MED_CORR = {"17": "70", "18": "80", "19": "50", "20": "60", "21": "90"}


def _med_sql(c):
    w = " ".join(f"when '{a}' then '{b}'" for a, b in MED_CORR.items())
    return f"case when dane='05001' then (case {c} {w} else {c} end) else {c} end"


# ---------------------------------------------------------------- JSON for the frontend
LOCAL = {"alcalde", "concejo", "jal"}
SKIP_CIRC = {"indigena", "afro"}  # special circunscripciones stay in the parquet only


def _pot():
    reg = load_registry()
    a = reg[reg.fuente == "divipole2026"]
    return a.groupby("dane_mun").potencial.sum().astype(int).to_dict()


def build_json(con, eid):
    fecha, nombre, tipo, nivel, fuente = ELECCIONES[eid]
    if eid in HIDDEN:
        return
    pot = _pot() if fecha >= "2026" else {}
    reg = load_registry().set_index("pid")
    corps = [r[0] for r in con.execute("select distinct corporacion from canon").fetchall()]
    for corp in corps:
        d = con.execute(f"""select dane_mun, pid, comuna_cod, any_value(comuna_nombre) comuna_nombre,
              case when es_persona then candidato_nombre when candidato_nombre='{LISTA}' then 'LISTA '||coalesce(partido_norm,'') else candidato_nombre end cand,
              coalesce(partido_norm, '') partido, es_persona or candidato_nombre='{LISTA}' as voto_cand, candidato_nombre, sum(votos)::bigint votos
            from canon where corporacion='{corp}' and circunscripcion not in ({','.join(repr(c) for c in SKIP_CIRC)})
            group by all""").df()
        if d.empty:
            continue
        out = APP / "elecciones" / eid / corp
        out.mkdir(parents=True, exist_ok=True)
        cv = d[d.voto_cand]
        # candidate selection
        cm = cv.groupby(["dane_mun", "cand", "partido"]).votos.sum().reset_index()
        cm["sh"] = cm.votos / cm.dane_mun.map(d.groupby("dane_mun").votos.sum())
        tot = cv.groupby(["cand", "partido"]).votos.sum().sort_values(ascending=False)
        if corp in LOCAL:
            cm["rk"] = cm.groupby("dane_mun").votos.rank(ascending=False, method="first")
            keep = set(map(tuple, cm[(cm.sh >= .005) & (cm.rk <= (15 if corp == "alcalde" else 10))][["cand", "partido"]].values))
            sel = [k for k in tot.index if k in keep]
        else:
            keep = set(map(tuple, cm[cm.sh >= .005][["cand", "partido"]].values))
            sel = [k for k in tot.index if k in keep][:150]
        ckey = {k: f"c{i + 1}" for i, k in enumerate(sel)}
        cands = [{"k": ckey[k], "n": k[0], "p": k[1]} for k in sel]
        has_otros = len(sel) < len(tot)
        if has_otros:
            cands.append({"k": "c0", "n": "OTROS", "p": ""})
        ptot = cv.groupby("partido").votos.sum().sort_values(ascending=False)
        pkey = {p: f"p{i + 1}" for i, p in enumerate(ptot.index)}
        parts = [{"k": pkey[p], "n": p or "SIN PARTIDO"} for p in ptot.index]
        d["ck"] = [ckey.get((c, p), "c0") if v else None for c, p, v in zip(d.cand, d.partido, d.voto_cand)]
        d["pk"] = [pkey.get(p) if v else None for p, v in zip(d.partido, d.voto_cand)]

        def row(g):
            r = {"vot": int(g.votos.sum()),
                 "b": int(g.votos[g.candidato_nombre == SPECIAL[996]].sum()),
                 "nu": int(g.votos[g.candidato_nombre == SPECIAL[997]].sum()),
                 "nm": int(g.votos[g.candidato_nombre == SPECIAL[998]].sum())}
            v = g[g.ck.notna()]
            r["v"] = {k: int(x) for k, x in v.groupby("ck").votos.sum().sort_values(ascending=False).items() if x}
            r["p"] = {k: int(x) for k, x in v.groupby("pk").votos.sum().sort_values(ascending=False).items() if x}
            return r

        mun = {}
        for m, g in d.groupby("dane_mun"):
            r = row(g)
            r["pot"] = pot.get(m)
            mun[m] = {k: r[k] for k in ("vot", "b", "nu", "nm", "pot", "v", "p")}
        _dump(out / "municipios.json", {"meta": {"eleccion": eid, "corp": corp, "fuente": FUENTE_CORP.get((eid, corp), fuente), "tipo": tipo},
                                        "cands": cands, "parts": parts, "mun": mun})
        if nivel == "municipio":
            continue
        (out / "puestos").mkdir(exist_ok=True)
        for m, g in d.groupby("dane_mun"):
            pue = []
            for pid, gp in g.groupby("pid"):
                rr = reg.loc[pid]
                r = row(gp)
                pue.append({"pid": pid, "n": rr.nombre, "lat": _f(rr.lat), "lng": _f(rr.lng),
                            "com": gp.comuna_cod.mode().iat[0] if gp.comuna_cod.notna().any() else None, **r})
            _dump(out / "puestos" / f"{m}.json", {"pue": pue})
        cg = d[d.comuna_cod.notna()]
        if not cg.empty:
            (out / "comunas").mkdir(exist_ok=True)
            for m, g in cg.groupby("dane_mun"):
                com = {}
                for c, gc in g.groupby("comuna_cod"):
                    n = gc.comuna_nombre.dropna()
                    com[c] = {"n": n.mode().iat[0] if len(n) else c, **row(gc)}
                _dump(out / "comunas" / f"{m}.json", {"com": dict(sorted(com.items()))})
    write_puestos_index()


def _f(x):
    return None if x is None or x != x else round(float(x), 6)


def _dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))


def write_puestos_index():
    reg = load_registry()
    _dump(APP / "puestos_index.json", {r.pid: {"n": r.nombre, "mun": r.dane_mun, "lat": _f(r.lat), "lng": _f(r.lng),
                                               "com": (MED_CORR.get(r.comuna, r.comuna) if r.dane_mun == "05001" else r.comuna) if isinstance(r.comuna, str) else None} for r in reg.itertuples()})


def write_catalog():
    cat = []
    for eid, (fecha, nombre, tipo, nivel, fuente) in ELECCIONES.items():
        p = APP / "elecciones" / eid
        if eid in HIDDEN or not p.exists():
            continue
        have = {c.name for c in p.iterdir() if (c / "municipios.json").exists()}
        cat.append({"id": eid, "fecha": fecha, "nombre": nombre, "tipo": tipo, "fuente": fuente,
                    "corps": [{"id": c, "n": n} for c, n in CORP_N.items() if c in have], "nivel": nivel})
    cat.sort(key=lambda e: (e["fecha"], e["id"]))
    with open(APP / "elecciones.json", "w", encoding="utf-8") as f:
        json.dump(cat, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":  # self-check of the normalizers
    assert normalize_puesto_name("INST.EDUC. LA CANDELARIA") == normalize_puesto_name("I.E. La Candelaria") == "IE LA CANDELARIA"
    assert normalize_puesto_name("SEC. ESC. LA ESPERANZA No 2") == normalize_puesto_name("SEC ESC LA ESPERANZA NO 2")
    assert clean_comuna("01COMUNA 1 POPULAR") == "POPULAR" and clean_comuna("18CORR.  SAN ANTONIO DE PRADO") == "CORREGIMIENTO SAN ANTONIO DE PRADO"
    assert partido_norm('PARTIDO DE LA UNIÓN POR LA GENTE "PARTIDO DE LA U"') == "PARTIDO DE LA U"
    assert partido_norm("PARTIDO LIBERAL COLOMBIANO") == "PARTIDO LIBERAL" and partido_norm("COALICIÓN PACTO HISTÓRICO") == "PACTO HISTÓRICO"
    assert partido_norm("CANDIDATOS TOTALES") is None and partido_norm("ASI - MIRA") == "ASI - MIRA"
    assert partido_norm("PARTIDO POLÍTICO LA FUERZA") == partido_norm("PARTIDO POLÍTICO LA FUERZA DE LA PAZ") == "LA FUERZA DE LA PAZ"
    assert partido_norm("PARTIDO POLÍTICO CREEMOS") == "CREEMOS" and partido_norm("PARTIDO POLÍTICO DIGNIDAD & COMPROMISO") == "DIGNIDAD Y COMPROMISO"
    print("ok")
