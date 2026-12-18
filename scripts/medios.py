"""Media monitoring: retrieval + full-text index + entity linking -> app/public/data/medios.json.

Usage:
  python -I scripts/medios.py [--budget-min 25] [--max-age-h 20]   fetch, index, link, write medios.json
  python -I scripts/medios.py --anotar                             candidate links for the gold sample (CSV)
  python -I scripts/medios.py --evaluar                            precision/recall of the linker on the gold CSV

Method (research/10_metodologia_medios.md): the classic entity-linking pipeline (Bunescu & Pasca 2006;
Cucerzan 2007; Milne & Witten 2008; Shen, Wang & Han 2015 survey) on a keyword index:
  1. Retrieval (recall). Google News RSS with query expansion per actor (full name + short form with
     political/Antioquia context) and per municipio, plus the RSS feeds of local and national outlets (FEEDS),
     which carry a summary. Everything accumulates in a SQLite corpus (data/raw/medios.sqlite).
  2. Indexing. SQLite FTS5 (BM25, unicode61 without diacritics) over title + summary.
  3. Candidate generation. Per actor, an FTS query with its alias dictionary (full name, strict forms,
     hand aliases, first surname for the cargo pattern) returns the candidate items.
  4. Disambiguation (precision). Score = mention strength (full 1.0 > alias/strict 0.8 > cargo+surname 0.7;
     summary-only x0.8) + actor-specific context (party, territory, role words, Antioquia: +0.15) + local
     outlet (+0.1). Surnames shared by several actors never link on the cargo pattern (ambiguity, the
     'commonness' idea); HOMONIMOS need context. Link if score >= UMBRAL, calibrated on the gold sample.
  Municipios: name in title/summary; names in AMBIGUO need Antioquia context (word or local outlet).
  tema / tono: keyword rules on the title (tono is heuristic).
"""
import argparse
import csv
import email.utils
import hashlib
import html
import json
import random
import re
import sqlite3
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "app" / "public" / "data"
CACHE = ROOT / "data" / "raw" / "_medios_cache"
DB = ROOT / "data" / "raw" / "medios.sqlite"
GOLD = ROOT / "data" / "out" / "medios_gold.csv"
OUT = DATA / "medios.json"
CAP = 40
DAYS = 30
UMBRAL = 0.8

# Outlet RSS with summaries (checked 2026-11-07). Local outlets imply Antioquia context.
FEEDS = ["https://www.elcolombiano.com/rss/antioquia.xml", "https://www.minuto30.com/feed/",
         "https://telemedellin.tv/feed/", "https://www.lasillavacia.com/feed/",
         "https://www.eltiempo.com/rss/colombia_medellin.xml",
         "https://caracol.com.co/arc/outboundfeeds/rss/?outputType=xml",
         "https://www.infobae.com/arc/outboundfeeds/rss/category/colombia/",
         "https://www.semana.com/arc/outboundfeeds/rss/?outputType=xml"]
LOCALES = {"elcolombiano.com", "minuto30.com", "telemedellin.tv", "teleantioquia.co", "qhubomedellin.com",
           "elmundo.com", "vivirenelpoblado.com", "hora13noticias.tv", "noticiasantioquia.com",
           "caracol.com.co/medellin", "bluradio.com/regiones/antioquia"}


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", s).strip()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", norm(s)).strip("-")


TEMAS = {  # regex stems, matched at word start on norm(title)
    "seguridad": ["homicid", "asesin", "sicari", "extorsi", "hurto", "robo", "captur", "policia", "masacre",
                  "crimen", "criminal", "violencia", "secuestr", "banda", "combo", "seguridad", "muert"],
    "orden público": [r"eln\b", "clan del golfo", "disidencia", "farc", "grupo armado", "armad", "desplazamiento",
                      "confinamiento", "paro armado", "hostigamiento", "explosivo", "dron", "ejercito", "combate",
                      "orden publico", "minas antipersonal"],
    "salud": ["salud", "hospital", r"eps\b", "clinica", "medic", "vacun", "dengue", "pacient", "savia salud"],
    "vías/infraestructura": [r"vias?\b", "vial", "carretera", "tunel", "toyo", "puente", "4g", "pavimen", "obra",
                             "infraestructura", "metro", "aeropuerto", "derrumbe", "valorizacion", "movilidad",
                             "transito", "autopista", "puerto antioquia"],
    "educación": ["educacion", "colegio", "escuela", "universidad", "estudiant", "docente", "maestr", r"pae\b",
                  "icfes", "becas"],
    "corrupción/contratos": ["corrupci", "contrat", "licitaci", "contralori", "procuradur", "fiscalia",
                             "investigaci", "sobrecost", "peculado", "detrimento", "irregularidad", "sancion",
                             "destituc", "suspendid", "imputa"],
    "medio ambiente/minería": ["miner", r"oro\b", "mercurio", "ambiental", "ambiente", "deforest", "rio cauca",
                               "hidroituango", "corantioquia", "cornare", "inundaci", "lluvia", "emergencia",
                               "clima", "fauna", "bosque"],
    "servicios públicos": ["epm", "agua", "acueducto", "energia", "electric", r"gas\b", "alcantarillado",
                           "tarifa", "apagon", "racionamiento", "servicios publicos", "basura", "residuos"],
    "elecciones 2027": ["eleccion", "electoral", "candidat", "precandidat", "campana", "2027", "registraduria",
                        "aval", "consulta", "votacion", "votos", "coalicion", "partido", "aspira"],
    "economía/empleo": ["empleo", "desempleo", "econom", "empresa", "inversion", "comercio", "export",
                        "turismo", "cafe", "agro", "presupuesto", "impuesto", "finanzas", "deuda", "credito"],
}
NEG = ["asesin", "homicid", "masacre", "muert", "crisis", "denunci", "corrupci", "captur", "investig",
       "escandal", "polemic", "critic", "amenaz", "ataque", "violencia", "alerta", "emergencia", "tragedia",
       "fraude", "irregular", "sancion", "destitu", "renuncia", "retras", "incumpl", "rechaz", "protesta",
       r"paro\b", "extorsi", "victima", "derrumbe", "falla", "colapso", "pelea", "choque", "acusa"]
POS = ["inaugur", "entreg", "logro", "avanza", "avance", "beneficia", "mejora", "record", "exito", r"gana\b",
       "celebra", "premio", "reconocimiento", "apoyo", "respaldo", "inversion", "crece",
       "aprueba", "acuerdo", "recupera", "lidera", "impulsa", "fortalece", "oportunidad"]

# Municipio names that are also common words/places elsewhere; need Antioquia context.
AMBIGUO = {"antioquia", "armenia", "barbosa", "betania", "bolivar", "caldas", "granada", "argelia", "concordia",
           "guadalupe", "andes", "toledo", "narino", "venecia", "san luis", "san carlos", "san rafael",
           "san francisco", "san andres", "san pedro", "san vicente", "la union", "santa barbara",
           "santo domingo", "carolina", "concepcion", "salgar", "olaya", "giraldo", "caicedo", "betulia",
           "hispania", "jardin", "campamento", "maceo", "montebello", "sabanalarga", "valparaiso",
           "la estrella", "retiro", "el retiro", "remedios", "cisneros", "frontino", "yali", "tarso", "peque",
           "bello", "turbo", "segovia", "zaragoza", "caceres", "jerico", "amalfi", "copacabana", "alejandria",
           "valdivia", "tamesis", "angostura", "briceno", "belmira", "la ceja", "sabaneta", "fredonia",
           "canasgordas"}
ANTIOQUIA_RX = re.compile(r"\bantioque|\bantioquia\b|\bmedellin\b|\bvalle de aburra\b")
# Actors sharing their name with someone famous elsewhere (singer, psychiatrist, CEO...): they need context.
# ponytail: hand-kept list, extend when a new homonym shows up in the gold sample.
HOMONIMOS = {"diego-torres", "jose-luis-marin", "ricardo-jaramillo", "daniel-carvalho"}
# Nicknames the press uses (hand-kept, public figures only).
ALIAS = {"federico-gutierrez-zuluaga": ["fico gutierrez", "fico"], "andres-felipe-rodriguez": ["el gury"],
         "abelardo-de-la-espriella": ["abelardo"], "alvaro-uribe-velez": ["expresidente uribe"]}
POLITICA_RX = re.compile(r"\b(?:alcald|concejal|concejo|gobernac|gobernador|secretari|senador|senado|representante"
                         r"|camara|congres|candidat|precandidat|partido|diputad|asamblea|ministr|president"
                         r"|eleccion|campana|aval|curul|uribis|petris|pacto historico|centro democratico)")
CARGOS = {"senador": "senador|senadora|exsenador|exsenadora|congresista",
          "representante": "representante|exrepresentante|congresista",
          "concejal": "concejal|concejala|exconcejal", "gobernador": "gobernador|gobernadora|exgobernador",
          "alcald": "alcalde|alcaldesa|exalcalde", "ministr": "ministro|ministra|exministro|exministra|mindeporte",
          "diputad": "diputado|diputada|exdiputado", "president": "presidente|expresidente|presidenta",
          "precandidat": "precandidato|precandidata|aspirante|candidato|candidata"}
PARTICULAS = {"de", "del", "la", "las", "los"}
NOMBRE_FIX = {"05150": "Carolina del Príncipe", "05107": "Briceño", "05138": "Cañasgordas", "05483": "Nariño",
              "05541": "El Peñol", "05658": "San José de la Montaña", "05607": "El Retiro", "05237": "Donmatías"}


def pat(words):
    return re.compile(r"\b(?:" + "|".join(words) + r")")


TEMA_RX = {k: pat(v) for k, v in TEMAS.items()}
NEG_RX, POS_RX = pat(NEG), pat(POS)


def clasificar_tema(t):
    hits = {k: len(rx.findall(t)) for k, rx in TEMA_RX.items()}
    best = max(hits, key=hits.get)  # max keeps first key on ties -> dict order
    return best if hits[best] else "otros"


def tono(t):
    d = len(POS_RX.findall(t)) - len(NEG_RX.findall(t))
    return "positivo" if d > 0 else "negativo" if d < 0 else "neutral"


def limpia_nombre(n):
    return re.sub(r"\s+", " ", re.sub(r"\(.*?\)|'[^']*'|\"[^\"]*\"", "", n)).strip()


def tokens(nombre):
    return [w for w in norm(nombre).split() if w not in PARTICULAS]


def formas(nombre, nombres_pila):
    """Full name plus strict forms: first name + first surname (and first + second name + surname).
    nombres_pila: tokens known to be given names, to tell 'Daniel Quintero Calle' from 'José Luis Marín'."""
    t = tokens(nombre)
    f = {norm(nombre)}
    if len(t) >= 4:
        f |= {f"{t[0]} {t[2]}", f"{t[0]} {t[1]} {t[2]}"}
    elif len(t) == 3:
        f.add(f"{t[0]} {t[2]}" if t[1] in nombres_pila else f"{t[0]} {t[1]}")
    return f


def apellido(nombre, nombres_pila):
    t = tokens(nombre)
    return t[2] if len(t) >= 4 or (len(t) == 3 and t[1] in nombres_pila) else t[1] if len(t) >= 2 else None


def wrx(words):
    return re.compile(r"\b(?:" + "|".join(map(re.escape, sorted(words, key=len, reverse=True))) + r")\b")


class Enlazador:
    """Alias dictionary + context model per actor; puntuar() returns (score, mention kind)."""

    def __init__(self, actores):
        self.actores = actores  # slug -> {"nombre", "rol", "partido", "territorio"}
        toks = [tokens(a["nombre"]) for a in actores.values()]
        pila = {t[0] for t in toks if t} | {t[1] for t in toks if len(t) >= 4}
        ape = {s: apellido(a["nombre"], pila) for s, a in actores.items()}
        comunes = {x for x, n in Counter(ape.values()).items() if n > 1}
        self.m = {}
        for s, a in actores.items():
            full, estrictas = norm(a["nombre"]), formas(a["nombre"], pila) - {norm(a["nombre"])}
            rol = norm(a.get("rol", ""))
            cargos = [v for k, v in CARGOS.items() if re.search(r"\b" + k, rol)]
            ctx = {w for w in tokens(a.get("partido", "")) if len(w) > 4} | \
                  {w for w in tokens(a.get("territorio", "")) if len(w) > 4}
            self.m[s] = {
                "completo": wrx([full]), "estricto": wrx(estrictas) if estrictas else None,
                "alias": wrx(ALIAS[s]) if s in ALIAS else None,
                "cargo": re.compile(r"\b(?:" + "|".join(cargos) + r")\s+(?:\w+\s+){0,2}?" + re.escape(ape[s]) + r"\b")
                if cargos and ape[s] and ape[s] not in comunes else None,
                "ctx": wrx(ctx) if ctx else None,
                "fts": sorted({full, *estrictas, *ALIAS.get(s, []), *([ape[s]] if cargos and ape[s] else [])}),
            }

    PESO = {"completo": 1.0, "alias": 0.8, "estricto": 0.8, "cargo": 0.7}

    def mencion(self, s, txt):
        m = self.m[s]
        return next(((k, w) for k, w in self.PESO.items() if m[k] is not None and m[k].search(txt)), (None, 0))

    def puntuar(self, s, t, d, dom):
        """t, d: norm() title and summary; dom: outlet domain. Returns (score, kind)."""
        k, w = self.mencion(s, t)
        if not k:
            k, w = self.mencion(s, d)
            w *= 0.8
            k = k and k + "-resumen"
        if not k:
            return 0.0, None
        txt = t + " " + d
        m, local = self.m[s], es_local(dom)
        ctx = bool(POLITICA_RX.search(txt) or ANTIOQUIA_RX.search(txt) or local or (m["ctx"] and m["ctx"].search(txt)))
        if s in HOMONIMOS and not ctx:
            return 0.0, k
        return round(w + 0.15 * ctx + 0.1 * local, 3), k


def es_local(dom):
    return any(dom == l or dom.startswith(l) for l in LOCALES)


def mun_de(t, mun_rx, local=False):
    return next((d for d, rx, amb in mun_rx if rx.search(t) and (not amb or local or ANTIOQUIA_RX.search(t))), None)


def cargar_actores():
    act = {}
    for a in json.loads((DATA / "actores.json").read_text(encoding="utf-8")):
        if a.get("tipo", "persona") == "persona":
            act[a["id"]] = {"nombre": limpia_nombre(a["nombre"]), "rol": a.get("rol_actual", ""),
                            "partido": a.get("partido", ""), "territorio": a.get("rol_actual", "")}
    # Aspirantes: merge into an existing actor when one name contains the other's tokens (e.g. 'Isabel Zuleta'
    # = 'Isabel Cristina Zuleta López'); else a new actor.
    for a in json.loads((DATA / "aspirantes2027.json").read_text(encoding="utf-8")):
        n = limpia_nombre(a["nombre"])
        t = tokens(n)
        dup = next((s for s, x in act.items() if set(t) <= set(tokens(x["nombre"])) or set(tokens(x["nombre"])) <= set(t)), None)
        info = {"rol": f'{a.get("cargo_actual_o_ultimo", "")} {a.get("aspiracion_cargo", "")}',
                "partido": a.get("partido_movimiento", ""), "territorio": a.get("aspiracion_municipio", "")}
        if dup:
            for k, v in info.items():
                act[dup][k] = f"{act[dup][k]} {v}"
        else:
            act[slug(n)] = {"nombre": n, **info}
    return act


def cargar_municipios():
    with open(ROOT / "data" / "out" / "codigos_municipios_antioquia.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda r: -int(r["potencial_2026"] or 0))
    return [(r["dane"], NOMBRE_FIX.get(r["dane"], r["nombre_dane"])) for r in rows]


_last = [0.0]


def fetch(url, max_age_h):
    f = CACHE / (hashlib.sha1(url.encode()).hexdigest() + ".xml")
    if f.exists() and time.time() - f.stat().st_mtime < max_age_h * 3600:
        return f.read_bytes()
    for intento in range(3):
        time.sleep(max(0, 1.1 - (time.time() - _last[0])))
        _last[0] = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (argo-medios)"})
            with urllib.request.urlopen(req, timeout=20) as r:
                body = r.read()
            f.write_bytes(body)
            return body
        except Exception as e:
            print(f"  ! {url[:90]}: {e} (intento {intento + 1})", file=sys.stderr)
            time.sleep(15 * (intento + 1))
    return None


def gnews(q):
    return "https://news.google.com/rss/search?" + urllib.parse.urlencode(
        {"q": f"{q} when:{DAYS}d", "hl": "es-419", "gl": "CO", "ceid": "CO:es-419"})


def texto(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h or ""))).strip()


def parse(body, fuente):
    """RSS items -> dicts. Google News 'description' only repeats the title, so it is dropped there."""
    for it in ET.fromstring(body).iter("item"):
        src = it.find("source")
        medio = src.text if src is not None else ""
        title = texto(it.findtext("title"))
        if medio and title.endswith(" - " + medio):
            title = title[: -len(medio) - 3]
        link = (it.findtext("link") or "").strip()
        dom = urllib.parse.urlparse(src.get("url", "") if src is not None else link).netloc.removeprefix("www.")
        if fuente != "gnews":  # keep the section path so LOCALES can match 'caracol.com.co/medellin'
            p = urllib.parse.urlparse(link)
            dom = (p.netloc.removeprefix("www.") + "/" + p.path.strip("/").split("/")[0]).rstrip("/")
        try:
            dt = email.utils.parsedate_to_datetime(it.findtext("pubDate"))
        except Exception:
            continue
        d = "" if fuente == "gnews" else texto(it.findtext("description"))[:600]
        if title and link:
            yield (link, title, d, dom or medio, dt.date().isoformat(), fuente)


def corpus():
    c = sqlite3.connect(DB)
    c.executescript("""
      CREATE TABLE IF NOT EXISTS items(u TEXT PRIMARY KEY, t TEXT, d TEXT, m TEXT, f TEXT, fuente TEXT);
      CREATE VIRTUAL TABLE IF NOT EXISTS idx USING fts5(t, d, content='items', tokenize='unicode61 remove_diacritics 2');
    """)
    return c


def recolectar(c, actores, municipios, args):
    """Retrieval: outlet feeds first (cheap, with summaries), then Google News with query expansion."""
    t0, est = time.time(), Enlazador(actores)
    tareas = [("feed", u) for u in FEEDS]
    for s, a in actores.items():
        tareas.append(("gnews", gnews(f'"{a["nombre"]}"')))
        cortas = [f for f in est.m[s]["fts"] if f != norm(a["nombre"]) and " " in f]
        if cortas:  # expansion: short form, restricted to political/Antioquia context
            tareas.append(("gnews", gnews(f'"{cortas[0]}" (Antioquia OR Medellín OR Senado OR Cámara OR concejo OR alcalde)')))
    tareas += [("gnews", gnews(f'"{n}" Antioquia (alcalde OR concejo OR gobernación OR elecciones OR contrato)'))
               for _, n in municipios]
    hechos = Counter()
    for i, (fuente, url) in enumerate(tareas):
        if time.time() - t0 > args.budget_min * 60:
            print(f"Presupuesto agotado tras {i}/{len(tareas)} consultas", file=sys.stderr)
            break
        body = fetch(url, args.max_age_h)
        if body is None:
            continue
        try:
            filas = list(parse(body, fuente))
        except ET.ParseError as e:
            print(f"  ! XML {url[:90]}: {e}", file=sys.stderr)
            continue
        hechos[fuente] += 1
        c.executemany("INSERT OR IGNORE INTO items VALUES (?,?,?,?,?,?)", filas)
        if i % 40 == 0:
            print(f"[{i}/{len(tareas)}] {time.time() - t0:.0f}s", file=sys.stderr)
    c.execute("INSERT INTO idx(idx) VALUES('rebuild')")
    c.commit()
    return dict(hechos)


def candidatos(c, est, s, desde):
    """FTS5 candidate generation: any alias-dictionary form as a phrase, BM25 order."""
    q = " OR ".join(f'"{f}"' for f in est.m[s]["fts"])
    return c.execute("SELECT i.u, i.t, i.d, i.m, i.f FROM idx JOIN items i ON i.rowid = idx.rowid "
                     "WHERE idx MATCH ? AND i.f >= ? ORDER BY bm25(idx)", (q, desde)).fetchall()


def enlazar(c, actores, municipios, desde, umbral=UMBRAL):
    est = Enlazador(actores)
    mun_rx = [(d, re.compile(r"\b" + re.escape(norm(n)) + r"\b"), norm(n) in AMBIGUO) for d, n in municipios]
    items = {}
    for u, t, d, m, f in c.execute("SELECT u, t, d, m, f FROM items WHERE f >= ?", (desde,)):
        tn = re.sub(r" \| [^|]*$", "", norm(t))  # drop trailing " | Medio" (e.g. "| Q'HUBO Medellín")
        items[u] = {"t": t, "u": u, "m": m, "f": f, "tema": clasificar_tema(tn), "tono": tono(tn), "actores": [],
                    "mun": mun_de(tn, mun_rx, es_local(m)) or mun_de(norm(d), mun_rx, es_local(m)),
                    "_n": (tn, norm(d))}
    for s in actores:
        for u, *_ in candidatos(c, est, s, desde):
            it = items[u]
            sc, _k = est.puntuar(s, *it["_n"], it["m"])
            if sc >= umbral:
                it["actores"].append(s)
    return {u: it for u, it in items.items() if it["mun"] or it["actores"]}


def escribir(items, actores, hechos):
    todos = sorted(items.values(), key=lambda x: x["f"], reverse=True)
    rm, ra = defaultdict(list), defaultdict(list)
    for it in todos:
        it["actores"].sort()
        if it["mun"]:
            rm[it["mun"]].append(it)
        for s in it["actores"]:
            ra[s].append(it)
    keep = {it["u"] for g in (*rm.values(), *ra.values()) for it in g[:CAP]}
    out = {
        "generado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "nota": "Vinculación por diccionario de alias + contexto con umbral calibrado (scripts/medios.py, "
                "research/10_metodologia_medios.md). Tema y tono por palabras clave; tono heurístico. "
                "Resúmenes sobre todos los ítems; items limitado a 40 por municipio y por actor.",
        "dias": DAYS,
        "fuentes": "Google News RSS y RSS de medios (El Colombiano, Minuto30, Telemedellín, La Silla Vacía, "
                   "El Tiempo, Caracol, Infobae, Semana)",
        "consultas": hechos,
        "items": [{k: it[k] for k in ("t", "u", "m", "f", "mun", "tema", "actores", "tono")}
                  for it in todos if it["u"] in keep],
        "resumen_mun": {d: {"n": len(g), "temas": dict(Counter(x["tema"] for x in g).most_common()),
                            "top_medios": [m for m, _ in Counter(x["m"] for x in g).most_common(5)]}
                        for d, g in sorted(rm.items())},
        "resumen_actor": {s: {"nombre": actores[s]["nombre"], "n": len(g),
                              "tono": {k: sum(x["tono"] == k for x in g) for k in ("negativo", "neutral", "positivo")},
                              "temas": dict(Counter(x["tema"] for x in g).most_common())}
                          for s, g in sorted(ra.items(), key=lambda kv: -len(kv[1]))},
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(items)} vinculados, {len(out['items'])} en items, {len(rm)} municipios, {len(ra)} actores, "
          f"{OUT.stat().st_size / 1e6:.2f} MB", file=sys.stderr)


# --- Gold sample: loose candidates (any two name tokens or the surname alone) so recall can be measured ---
def anotar(c, actores, desde, n=300, seed=7):
    est = Enlazador(actores)
    filas = []
    for s, a in actores.items():
        t = tokens(a["nombre"])
        sueltas = {t[-1], *(f"{x} {y}" for i, x in enumerate(t) for y in t[i + 1:])} if len(t) > 1 else set(t)
        q = " OR ".join(f'"{f}"' for f in sueltas | set(est.m[s]["fts"]) if len(f) > 3)
        for u, tt, d, m, f in c.execute("SELECT i.u, i.t, i.d, i.m, i.f FROM idx JOIN items i ON i.rowid = idx.rowid "
                                        "WHERE idx MATCH ? AND i.f >= ?", (q, desde)):
            sc, k = est.puntuar(s, norm(tt), norm(d), m)
            filas.append({"actor": s, "nombre": a["nombre"], "t": tt, "d": d[:300], "m": m, "u": u,
                          "score": sc, "via": k or "suelta", "rel": ""})
    random.Random(seed).shuffle(filas)
    # stratified: half the sample among items the linker accepts, half among those it rejects
    si = [x for x in filas if x["score"] >= UMBRAL][: n // 2]
    no = [x for x in filas if x["score"] < UMBRAL][: n - len(si)]
    viejo = {(r["actor"], r["u"]): r["rel"] for r in leer_gold()} if GOLD.exists() else {}
    with open(GOLD, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        for x in si + no:
            x["rel"] = viejo.get((x["actor"], x["u"]), "")
            w.writerow(x)
    print(f"{len(filas)} candidatos sueltos; muestra {len(si)} aceptados + {len(no)} rechazados -> {GOLD}", file=sys.stderr)


def leer_gold():
    with open(GOLD, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def evaluar(actores):
    """Precision / recall / F1 of the current rule against the hand labels (rel = 1 relevant, 0 not).
    Rescores with the current code so changes to the linker are measured, and sweeps the threshold."""
    est, g = Enlazador(actores), [r for r in leer_gold() if r["rel"] in ("0", "1") and r["actor"] in actores]
    sc = [(est.puntuar(r["actor"], norm(r["t"]), norm(r["d"]), r["m"])[0], r["rel"] == "1") for r in g]
    print(f"{len(g)} anotados, {sum(y for _, y in sc)} relevantes")
    for u in (0.6, 0.7, 0.75, 0.8, 0.85, 0.9, 1.0):
        tp = sum(s >= u and y for s, y in sc)
        fp = sum(s >= u and not y for s, y in sc)
        fn = sum(s < u and y for s, y in sc)
        p, r = tp / max(tp + fp, 1), tp / max(tp + fn, 1)
        print(f"umbral {u:.2f}: precisión {p:.3f}  exhaustividad {r:.3f}  F1 {2 * p * r / max(p + r, 1e-9):.3f}"
              f"  (VP {tp}, FP {fp}, FN {fn}){'  <- en uso' if u == UMBRAL else ''}")
    for r, (s, y) in zip(g, sc):
        if (s >= UMBRAL) != y:
            print(f"  {'FP' if s >= UMBRAL else 'FN'} {s:.2f} {r['actor']}: {r['t'][:110]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget-min", type=float, default=25)
    ap.add_argument("--max-age-h", type=float, default=20)
    ap.add_argument("--anotar", action="store_true")
    ap.add_argument("--evaluar", action="store_true")
    ap.add_argument("--sin-red", action="store_true", help="no fetching: relink the stored corpus")
    args = ap.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    desde = (datetime.now(timezone.utc) - timedelta(days=DAYS)).date().isoformat()
    actores, municipios = cargar_actores(), cargar_municipios()
    if args.evaluar:
        return evaluar(actores)
    c = corpus()
    if args.anotar:
        return anotar(c, actores, desde)
    hechos = {} if args.sin_red else recolectar(c, actores, municipios, args)
    escribir(enlazar(c, actores, municipios, desde), actores, hechos)


def _check():
    assert clasificar_tema(norm("Capturan a sicario por homicidio en Bello")) == "seguridad"
    assert clasificar_tema(norm("Contraloría revisa contrato de la Alcaldía")) == "corrupción/contratos"
    assert clasificar_tema(norm("Hoy es jueves")) == "otros" == clasificar_tema("viaje a la playa")
    assert tono(norm("Masacre en Segovia")) == "negativo" and tono(norm("Inauguran colegio")) == "positivo"
    assert limpia_nombre("Andrés Felipe Rodríguez 'El Gury'") == "Andrés Felipe Rodríguez"
    act = {k: {"nombre": n, "rol": r, "partido": p, "territorio": ""} for k, n, r, p in [
        ("t", "David Alejandro Toro Ramírez", "Representante a la Cámara", "Pacto Histórico"),
        ("q", "Daniel Quintero Calle", "Exalcalde de Medellín", ""), ("m", "José Luis Marín", "", ""),
        ("l", "Luis Pérez Gutiérrez", "Exgobernador", ""),
        ("r", "Andrés Julián Rendón Cardona", "Gobernador de Antioquia", ""),
        ("d", "Daniel Restrepo Carmona", "Senador", ""), ("e", "Esteban Restrepo", "Alcalde", "")]}
    e = Enlazador(act)
    ok = lambda s, t, d="", m="x.com": e.puntuar(s, norm(t), norm(d), m)[0] >= UMBRAL
    assert not ok("t", "Siria: explosión en Idlib; Toro herido") and not ok("t", "Alejandro Toro habla")
    assert ok("t", "David Toro, senador") and ok("q", "Daniel Quintero y José Marín") and ok("m", "Daniel Quintero y José Marín")
    assert not ok("m", "José Luis dijo")
    assert ok("r", "El gobernador Rendón anunció peajes") and not ok("r", "Rendón anunció peajes")
    assert not ok("d", "El senador Restrepo votó")  # surname shared by two actors: never on the cargo pattern
    assert ok("t", "Debate en la Cámara", "El representante David Alejandro Toro Ramírez dijo...")
    mrx = [("g", re.compile(r"\bgranada\b"), True), ("e", re.compile(r"\benvigado\b"), False)]
    assert mun_de(norm("Alcalde de Granada, Meta"), mrx) is None and mun_de("granada, antioquia", mrx) == "g"
    assert mun_de("granada", mrx, local=True) == "g" and mun_de(norm("Obras en Envigado"), mrx) == "e"


if __name__ == "__main__":
    _check()
    main()
