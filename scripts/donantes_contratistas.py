"""Cruce donantes de campaña 2019 (Cuentas Claras, jgra-rz2t) x contratos públicos desde 2020 (SECOP II jbjy-vk9h,
SECOP Integrado rpmr-utcd). Antioquia, todas las corporaciones. Salida = alertas para revisar, no acusaciones.

  python scripts/donantes_contratistas.py            # todo (usa caché en data/raw/_work/donantes)
Escribe data/out/donantes_2019_antioquia.csv, data/out/donante_contratista_2019.csv y actualiza data/actores/*.json.
"""
import json, re, time, pathlib, urllib.parse, urllib.request, urllib.error, hashlib
import duckdb, pandas as pd
from unidecode import unidecode
from rapidfuzz import fuzz

PC = pathlib.Path(__file__).resolve().parents[1]
OUT, CACHE = PC / "data/out", PC / "data/raw/_work/donantes"
CACHE.mkdir(parents=True, exist_ok=True)
B = "https://www.datos.gov.co/resource"
CC_URL = "https://www.datos.gov.co/Estad-sticas-Nacionales/Base-ingresos-cuentas-claras-2019/jgra-rz2t"
ESCALA = 100  # ing_valor viene x100 (centavos): ver research/06_donantes_contratistas.md, "Escala"
DESDE = "2020-01-01"


def norm(s):
    return re.sub(r"\s+", " ", unidecode(str(s or "")).upper()).strip()


def get(ds, params, tries=6):
    """GET SODA con caché en disco y reintento con espera exponencial en 429/5xx."""
    url = f"{B}/{ds}.json?" + urllib.parse.urlencode(params)
    f = CACHE / f"{ds}_{hashlib.md5(url.encode()).hexdigest()}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "pc-transparencia"}), timeout=120) as r:
                data = json.load(r)
            f.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            time.sleep(1.0)
            return data
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504):
                raise
            wait = int(e.headers.get("Retry-After") or 0) or 5 * 2 ** i
        except (urllib.error.URLError, TimeoutError):
            wait = 5 * 2 ** i
        print(f"  reintento {i + 1} en {wait}s")
        time.sleep(wait)
    raise RuntimeError(url)


def get_all(ds, where, select=None, order=":id"):
    rows, off = [], 0
    while True:
        p = {"$where": where, "$limit": 50000, "$offset": off, "$order": order}
        if select:
            p["$select"] = select
        page = get(ds, p)
        rows += page
        if len(page) < 50000:
            return rows
        off += 50000


def dv(nit):
    """Dígito de verificación DIAN."""
    w = [3, 7, 13, 17, 19, 23, 29, 37, 41, 43, 47, 53, 59, 67, 71]
    s = sum(int(c) * w[i] for i, c in enumerate(reversed(nit))) % 11
    return str(s if s < 2 else 11 - s)


def base_doc(doc, tipo):
    doc = re.sub(r"\D", "", str(doc or ""))
    if tipo == "Nit" and len(doc) == 10 and dv(doc[:9]) == doc[9]:
        return doc[:9]
    return doc


# ---------------------------------------------------------------- 1. donantes 2019
cc = pd.DataFrame(get_all("jgra-rz2t", "dep_nombre='ANTIOQUIA'")).fillna("")
cc["valor_cop"] = cc.ing_valor.astype(float) / ESCALA
cc["documento"] = [base_doc(d, t) for d, t in zip(cc.ing_identificacion, cc.tid_nombre)]
cc["es_autoaporte"] = cc.ing_identificacion == cc.can_identificacion
for c in ("nombre_persona", "nombre_candidato", "org_nombre", "mun_nombre"):
    cc[c] = cc[c].map(lambda s: re.sub(r"\s+", " ", s).strip())

# ganadores uninominales 2019 (MMV Registraduría, data/canon); corporaciones: no determinado (cifra repartidora)
mun = pd.read_csv(PC / "data/out/codigos_municipios_antioquia.csv", dtype=str)
MUN2DANE = {norm(m.replace("-", " ")): d for m, d in zip(mun.municipio, mun.dane)}
MUN2DANE.update({norm(m): d for m, d in zip(mun.nombre_dane, mun.dane)})
DANE2MUN = dict(zip(mun.dane, mun.nombre_dane))
cc["dane_mun"] = cc.mun_nombre.map(lambda m: MUN2DANE.get(norm(m), ""))
q = "select corporacion, {g} k, candidato_nombre, sum(votos) v from '{p}' where es_persona and corporacion='{c}' group by all"
p = (PC / "data/canon/territoriales2019.parquet").as_posix()
con = duckdb.connect()
win = {}
for corp, g in (("alcalde", "dane_mun"), ("gobernador", "'05'")):
    df = con.sql(q.format(g=g, p=p, c=corp)).df().sort_values("v").drop_duplicates("k", keep="last")
    win.update({(corp, k): set(norm(n).split()) for k, n in zip(df.k, df.candidato_nombre)})
unmatched_mun = sorted(set(cc.mun_nombre[(cc.dane_mun == "") & (cc.cla_nombre == "Municipal")]))


def elegido(r):
    corp = {"Alcaldía": "alcalde"}.get(r.cnd_nombre) or ("gobernador" if r.cnd_nombre.startswith("Gobern") else None)
    if not corp:
        return "no_determinado"
    w = win.get((corp, "05" if corp == "gobernador" else r.dane_mun))
    return "" if w is None else ("si" if w <= set(norm(r.nombre_candidato).split()) else "no")


cands = cc.drop_duplicates(["can_identificacion", "cnd_nombre", "mun_nombre"]).copy()
cands["elegido"] = cands.apply(elegido, axis=1)
cc = cc.merge(cands[["can_identificacion", "cnd_nombre", "mun_nombre", "elegido"]], how="left")
cargo = cc.cnd_nombre.map(lambda s: "Gobernación" if s.startswith("Gobern") else s)
don = pd.DataFrame({
    "aportante": cc.nombre_persona, "documento": cc.documento, "documento_original": cc.ing_identificacion,
    "tipo_documento": cc.tid_nombre, "tipo_persona": cc.tpe_nombre, "valor_cop": cc.valor_cop, "ing_valor_dataset": cc.ing_valor,
    "tipo_ingreso": cc.tdo_nombre, "concepto": cc.ing_concepto, "fecha_comprobante": cc.ing_fecha_comprobante.str[:10],
    "candidato": cc.nombre_candidato, "documento_candidato": cc.can_identificacion, "cargo": cargo,
    "municipio": cc.mun_nombre, "dane_mun": cc.dane_mun, "partido": cc.org_nombre, "elegido": cc.elegido,
    "es_autoaporte": cc.es_autoaporte})
don.to_csv(OUT / "donantes_2019_antioquia.csv", index=False, encoding="utf-8")
print("filas donantes", len(don), "| municipios sin código:", unmatched_mun)

# ---------------------------------------------------------------- 2. SECOP
# Se cruzan aportes de terceros (no autoaportes), con documento numérico, excepto créditos y partidos/fondos de partido.
PARTIDO = re.compile(r"PARTIDO|MOVIMIENTO|FONDO NACIONAL ECONOMICO|COLOMBIA HUMANA|ALIANZA VERDE|CAMBIO RADICAL|CENTRO DEMOCRATICO|POLO DEMOCRATICO|COALICION")
cruz = don[~don.es_autoaporte & don.documento.str.fullmatch(r"\d{5,}") & ~don.tipo_ingreso.isin(["Crédito", "NO APLICA"])
           & ~don.aportante.map(norm).str.contains(PARTIDO)]
docs = sorted(set(cruz.documento))
nits = set(cruz.documento[cruz.tipo_documento == "Nit"])
vals = sorted(set(docs) | {d + dv(d) for d in nits if len(d) == 9})
print("documentos a consultar", len(docs), "valores (con DV)", len(vals))

S2 = ("nombre_entidad,nit_entidad,departamento,ciudad,orden,id_contrato,referencia_del_contrato,descripcion_del_proceso,objeto_del_contrato,"
      "tipo_de_contrato,modalidad_de_contratacion,fecha_de_firma,documento_proveedor,proveedor_adjudicado,valor_del_contrato,urlproceso,estado_contrato")
SI = ("nombre_de_la_entidad,nit_de_la_entidad,departamento_entidad,municipio_entidad,nivel_entidad,numero_del_contrato,objeto_a_contratar,"
      "tipo_de_contrato,modalidad_de_contrataci_n,fecha_de_firma_del_contrato,documento_proveedor,nom_raz_social_contratista,valor_contrato,url_contrato,origen,estado_del_proceso")
c2, ci = [], []
for i in range(0, len(vals), 50):
    lst = ",".join(f"'{v}'" for v in vals[i:i + 50])
    c2 += get_all("jbjy-vk9h", f"documento_proveedor in ({lst}) AND fecha_de_firma>='{DESDE}'", S2)
    ci += get_all("rpmr-utcd", f"documento_proveedor in ({lst}) AND fecha_de_firma_del_contrato>='{DESDE}'", SI)
    print(f"  lote {i // 50 + 1}/{-(-len(vals) // 50)}: SECOP II {len(c2)} | Integrado {len(ci)}")

c2 = pd.DataFrame(c2).fillna("")
ci = pd.DataFrame(ci).fillna("")
k2 = pd.DataFrame({
    "fuente_secop": "SECOP II (jbjy-vk9h)", "entidad_contratante": c2.nombre_entidad, "nit_entidad": c2.nit_entidad,
    "departamento_entidad": c2.departamento, "municipio_entidad": c2.ciudad, "contrato_id": c2.id_contrato,
    "objeto": c2.objeto_del_contrato.where(c2.objeto_del_contrato != "", c2.descripcion_del_proceso),
    "valor": pd.to_numeric(c2.valor_del_contrato, errors="coerce"), "fecha_firma": c2.fecha_de_firma.str[:10],
    "modalidad": c2.modalidad_de_contratacion, "estado": c2.estado_contrato, "proveedor": c2.proveedor_adjudicado,
    "documento_proveedor": c2.documento_proveedor, "url": c2.urlproceso.map(lambda u: u.get("url", "") if isinstance(u, dict) else u)})
# Integrado: solo SECOP I (lo de SECOP II ya viene completo de jbjy-vk9h)
ci = ci[ci.origen == "SECOPI"]
ki = pd.DataFrame({
    "fuente_secop": "SECOP I vía Integrado (rpmr-utcd)", "entidad_contratante": ci.nombre_de_la_entidad, "nit_entidad": ci.nit_de_la_entidad,
    "departamento_entidad": ci.departamento_entidad, "municipio_entidad": ci.municipio_entidad, "contrato_id": ci.numero_del_contrato,
    "objeto": ci.objeto_a_contratar, "valor": pd.to_numeric(ci.valor_contrato, errors="coerce"), "fecha_firma": ci.fecha_de_firma_del_contrato.str[:10],
    "modalidad": ci.modalidad_de_contrataci_n, "estado": ci.estado_del_proceso, "proveedor": ci.nom_raz_social_contratista,
    "documento_proveedor": ci.documento_proveedor, "url": ci.url_contrato})
k = pd.concat([k2, ki], ignore_index=True)
k["documento"] = [d[:9] if len(d) == 10 and d[:9] in nits and dv(d[:9]) == d[9] else d for d in k.documento_proveedor.str.replace(r"\D", "", regex=True)]
k = k.drop_duplicates(["contrato_id", "documento"])

# aportes agregados por donante-candidato
ag = (cruz.groupby(["documento", "candidato", "documento_candidato", "cargo", "municipio", "dane_mun", "partido", "elegido"], as_index=False)
      .agg(donante=("aportante", "first"), tipo_persona=("tipo_persona", "first"), aporte_cop=("valor_cop", "sum"),
           tipos_ingreso=("tipo_ingreso", lambda s: "; ".join(sorted(set(s))))))
m = ag.merge(k, on="documento")

# ponytail: "misma entidad" = administración central (alcaldía/municipio o gobernación/departamento) + lista corta de
# descentralizadas departamentales; no incluye descentralizadas municipales (EPM, EDU, ESE...). Ampliar con lista de NITs.
GOB = re.compile(r"DEPARTAMENTO DE ANTIOQUIA|GOBERNACION DE ANTIOQUIA|ANTIOQUIA - GOBERNACION|INDEPORTES ANTIOQUIA|"
                 r"INSTITUTO PARA EL DESARROLLO DE ANTIOQUIA|TELEANTIOQUIA|FABRICA DE LICORES|EMPRESA DE VIVIENDA DE ANTIOQUIA|"
                 r"TECNOLOGICO DE ANTIOQUIA|POLITECNICO COLOMBIANO JAIME ISAZA|SAVIA SALUD|INSTITUTO DE CULTURA Y PATRIMONIO DE ANTIOQUIA")


def misma(r):  # además exige firma dentro del periodo de gobierno 2020-2023
    if r.elegido != "si" or not ("2020-01-01" <= r.fecha_firma <= "2023-12-31"):
        return False
    e = norm(r.entidad_contratante)
    if r.cargo == "Gobernación":
        return bool(GOB.search(e)) or r.nit_entidad == "890900286" and "ASAMBLEA" not in e
    if r.cargo == "Alcaldía":
        mm = norm(DANE2MUN.get(r.dane_mun, r.municipio))
        same_city = norm(r.municipio_entidad) == mm or mm in e
        return same_city and bool(re.search(r"ALCALDIA|MUNICIPIO DE|DISTRITO", e)) and "CONCEJO" not in e and "PERSONERIA" not in e
    return False


m["patron"] = ["donante_contratista_misma_entidad" if misma(r) else "donante_contratista_otra_entidad" for r in m.itertuples()]
# control de homónimos / errores de digitación: nombre del donante vs. nombre del proveedor en SECOP
m["similitud_nombre"] = [round(fuzz.token_set_ratio(norm(a), norm(b))) for a, b in zip(m.donante, m.proveedor)]
m["n_candidatos_apoyados"] = m.documento.map(ag.groupby("documento").candidato.nunique())
m["ratio_contrato_aporte"] = (m.valor / m.aporte_cop.where(m.aporte_cop > 0)).round(1)
m = m.rename(columns={"candidato": "candidato_apoyado", "municipio": "municipio_campana"})
m["municipio_campana"] = m.municipio_campana.replace("NO APLICA", "Antioquia")  # campañas departamentales
COLS = ["donante", "documento", "tipo_persona", "aporte_cop", "tipos_ingreso", "candidato_apoyado", "documento_candidato", "cargo",
        "municipio_campana", "partido", "elegido", "entidad_contratante", "nit_entidad", "departamento_entidad", "municipio_entidad",
        "contrato_id", "objeto", "valor", "fecha_firma", "modalidad", "estado", "proveedor", "fuente_secop", "url", "patron", "ratio_contrato_aporte", "n_candidatos_apoyados", "similitud_nombre"]
m = m[COLS].sort_values(["patron", "valor"], ascending=[True, False])
m.to_csv(OUT / "donante_contratista_2019.csv", index=False, encoding="utf-8")
print("cruces", len(m), "| donantes con contrato", m.documento.nunique(), "|", m.patron.value_counts().to_dict())

# ---------------------------------------------------------------- 4. perfiles de actores
cop = lambda x: f"{x:,.0f}".replace(",", ".")
FUENTE_CC = "Cuentas Claras 2019 (datos.gov.co jgra-rz2t)"
n_act = 0
for f in sorted((PC / "data/actores").glob("*.json")):
    a = json.loads(f.read_text(encoding="utf-8"))
    toks = set(norm(a["nombre"]).split())
    ced = re.sub(r"\D", "", str(a.get("cedula") or ""))
    hit = cands[cands.can_identificacion == ced] if ced else cands.iloc[0:0]
    if hit.empty and len(toks) >= 3:
        hit = cands[cands.nombre_candidato.map(lambda n: toks <= set(norm(n).split()))]
    if hit.empty:
        continue
    ids = set(hit.can_identificacion)
    mine = don[don.documento_candidato.isin(ids) & ~don.es_autoaporte]
    al = m[m.documento_candidato.isin(ids) & (m.similitud_nombre >= 60)]  # sin alertas cuando el nombre no cuadra
    # idempotente: se reemplazan solo las entradas que generó este script
    a["financiacion"] = [x for x in a.get("financiacion", []) if x.get("fuente") != FUENTE_CC] + [
        {"campana": "2019", "donante": r.aportante, "tipo": "empresa" if r.tipo_persona == "Persona Jurídica" else "persona",
         "valor": round(r.valor_cop), "fuente": FUENTE_CC, "url": CC_URL,
         "documento": r.documento, "tipo_ingreso": r.tipo_ingreso, "cargo": f"{r.cargo} {r.municipio.replace('NO APLICA', 'Antioquia')}"}
        for r in mine.itertuples()]
    a["alertas"] = [x for x in a.get("alertas", []) if x.get("origen") != "donantes_contratistas"]
    for (doc, pat), g in al.groupby(["documento", "patron"]):
        r0 = g.iloc[0]
        top = g.sort_values("valor", ascending=False)
        desc = (f"{r0.donante} (doc. {doc}) registró aportes por ${cop(r0.aporte_cop)} a la campaña de {r0.candidato_apoyado} "
                f"({r0.cargo} {r0.municipio_campana.replace('NO APLICA', 'Antioquia')}, 2019; elegido: {r0.elegido}). Desde 2020 figura como contratista en {len(g)} "
                f"contrato(s) por ${cop(g.valor.sum())} en total; el mayor: {top.iloc[0].entidad_contratante}, "
                f"{top.iloc[0].contrato_id}, ${cop(top.iloc[0].valor)}, firmado {top.iloc[0].fecha_firma}. "
                f"Coincidencia por número de documento; alerta para revisar, no implica irregularidad.")
        a["alertas"].append({"patron": "donante_contratista", "descripcion": desc,
                             "severidad": "alta" if pat.endswith("misma_entidad") else "media",
                             "fuentes": [{"url": u, "medio": "SECOP", "fecha": ""} for u in top.url.head(5) if u]
                             + [{"url": CC_URL, "medio": FUENTE_CC, "fecha": "2019"}],
                             "origen": "donantes_contratistas", "subpatron": pat})
    a["actualizado"] = "2026-11-06"
    f.write_text(json.dumps(a, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    n_act += 1
    print(f"  actor {a['id']}: {len(mine)} aportes, {al.documento.nunique()} donantes-contratistas")
print("actores actualizados", n_act)
