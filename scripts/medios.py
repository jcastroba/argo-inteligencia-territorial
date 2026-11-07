"""Media monitoring: Google News RSS -> app/public/data/medios.json.

Usage: python -I scripts/medios.py [--budget-min 25] [--max-age-h 20]

Queries (Google News RSS, hl=es-419&gl=CO&ceid=CO:es-419, when:30d):
  actor:     "<full name>"                        (actores.json + aspirantes2027.json)
  municipio: "<municipio>" Antioquia (alcalde OR concejo OR gobernación OR elecciones OR contrato)
Order: all actors, then municipios by potencial_2026 desc; stops when the time budget runs out.
Raw XML cached in data/raw/_medios_cache/ (reused if younger than --max-age-h). ~1 req/s.

Classification (transparent rules, all on accent-free lowercase title). Google News returns loose
matches for a query, so which query returned an item is NOT used; the title must name the target:
  tema    = TEMAS key with most keyword hits (ties: dict order); none -> "otros".
  actores = every actor whose full name or strict form (first name + first surname, see formas())
            appears in the title as whole words; HOMONIMOS also need local political context.
  mun     = first municipio (potencial order) named in the title; names in AMBIGUO also need
            "Antioquia"/"antioqueño" in the title. Items with no actor and no municipio are dropped.
  medio   = domain of the <source url> element.
  tono    = HEURISTIC: (#POS words - #NEG words) > 0 positivo, < 0 negativo, else neutral.
Summaries (resumen_mun, resumen_actor) use every deduped item; `items` keeps the 40 newest
per municipio and per actor.
"""
import argparse
import csv
import email.utils
import hashlib
import json
import re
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
OUT = DATA / "medios.json"
CAP = 40
DAYS = 30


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

# Municipio names that are also common words/places elsewhere; need Antioquia context in the title.
AMBIGUO = {"antioquia", "armenia", "barbosa", "betania", "bolivar", "caldas", "granada", "argelia", "concordia",
           "guadalupe", "andes", "toledo", "narino", "venecia", "san luis", "san carlos", "san rafael",
           "san francisco", "san andres", "san pedro", "san vicente", "la union", "santa barbara",
           "santo domingo", "carolina", "concepcion", "salgar", "olaya", "giraldo", "caicedo", "betulia",
           "hispania", "jardin", "campamento", "maceo", "montebello", "sabanalarga", "valparaiso",
           "la estrella", "retiro", "el retiro", "remedios", "cisneros", "frontino", "yali", "tarso", "peque",
           "bello", "turbo", "segovia", "zaragoza", "caceres", "jerico", "amalfi", "copacabana", "alejandria",
           "valdivia", "tamesis", "angostura", "briceno", "belmira", "la ceja", "sabaneta", "fredonia",
           "canasgordas"}
ANTIOQUIA_RX = re.compile(r"\bantioque|\bantioquia\b")
# Actors sharing their name with someone famous elsewhere (singer, psychiatrist, CEO...): the title also
# needs local political context. ponytail: hand-kept list, extend when a new homonym shows up in medios.json.
HOMONIMOS = {"diego-torres", "jose-luis-marin", "ricardo-jaramillo", "daniel-carvalho"}
CONTEXTO_RX = re.compile(r"\b(?:antioqu|medellin|itagui|alcald|concejal|concejo|gobernac|gobernador"
                         r"|secretari|senador|representante|camara|congres|candidat|precandidat|partido)")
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


def formas(nombre, nombres_pila):
    """Full name plus strict forms: first name + first surname (and first + second name + surname).
    nombres_pila: tokens known to be given names, to tell 'Daniel Quintero Calle' from 'José Luis Marín'."""
    full = norm(nombre)
    t = [w for w in full.split() if w not in PARTICULAS]
    f = {full}
    if len(t) >= 4:
        f |= {f"{t[0]} {t[2]}", f"{t[0]} {t[1]} {t[2]}"}
    elif len(t) == 3:
        f.add(f"{t[0]} {t[2]}" if t[1] in nombres_pila else f"{t[0]} {t[1]}")
    return f


def actor_rx(actores):
    toks = [[w for w in norm(n).split() if w not in PARTICULAS] for n in actores.values()]
    pila = {t[0] for t in toks} | {t[1] for t in toks if len(t) >= 4}
    return {s: re.compile(r"\b(?:" + "|".join(map(re.escape, formas(n, pila))) + r")\b") for s, n in actores.items()}


def mun_de(t, mun_rx):
    return next((d for d, rx, amb in mun_rx if rx.search(t) and (not amb or ANTIOQUIA_RX.search(t))), None)


def cargar_actores():
    act = {}
    for a in json.loads((DATA / "actores.json").read_text(encoding="utf-8")):
        act[a["id"]] = limpia_nombre(a["nombre"])
    for a in json.loads((DATA / "aspirantes2027.json").read_text(encoding="utf-8")):
        n = limpia_nombre(a["nombre"])
        act.setdefault(slug(n), n)
    return act


def cargar_municipios():
    with open(ROOT / "data" / "out" / "codigos_municipios_antioquia.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda r: -int(r["potencial_2026"] or 0))
    return [(r["dane"], NOMBRE_FIX.get(r["dane"], r["nombre_dane"])) for r in rows]


_last = [0.0]


def fetch(q, max_age_h):
    url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
        {"q": f"{q} when:{DAYS}d", "hl": "es-419", "gl": "CO", "ceid": "CO:es-419"})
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
            print(f"  ! {q!r}: {e} (intento {intento + 1})", file=sys.stderr)
            time.sleep(15 * (intento + 1))
    return None


def parse(body, desde):
    for it in ET.fromstring(body).iter("item"):
        src = it.find("source")
        medio_nombre = src.text if src is not None else ""
        title = it.findtext("title") or ""
        if medio_nombre and title.endswith(" - " + medio_nombre):
            title = title[: -len(medio_nombre) - 3]
        dom = urllib.parse.urlparse(src.get("url", "") if src is not None else "").netloc
        try:
            dt = email.utils.parsedate_to_datetime(it.findtext("pubDate"))
        except Exception:
            continue
        if dt < desde:
            continue
        yield {"t": title.strip(), "u": it.findtext("link"), "m": dom.removeprefix("www.") or medio_nombre,
               "f": dt.date().isoformat()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget-min", type=float, default=25)
    ap.add_argument("--max-age-h", type=float, default=20)
    args = ap.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    t0, desde = time.time(), datetime.now(timezone.utc) - timedelta(days=DAYS)

    actores, municipios = cargar_actores(), cargar_municipios()
    act_rx = actor_rx(actores)
    mun_rx = [(d, re.compile(r"\b" + re.escape(norm(n)) + r"\b"), norm(n) in AMBIGUO) for d, n in municipios]
    tareas = [("actor", s, f'"{n}"') for s, n in actores.items()] + [
        ("mun", d, f'"{n}" Antioquia (alcalde OR concejo OR gobernación OR elecciones OR contrato)')
        for d, n in municipios]

    items, hechos = {}, Counter()
    for i, (tipo, key, q) in enumerate(tareas):
        if time.time() - t0 > args.budget_min * 60:
            print(f"Presupuesto agotado tras {i}/{len(tareas)} consultas", file=sys.stderr)
            break
        body = fetch(q, args.max_age_h)
        if body is None:
            continue
        hechos[tipo] += 1
        try:
            nuevos = list(parse(body, desde))
        except ET.ParseError as e:
            print(f"  ! XML {q!r}: {e}", file=sys.stderr)
            continue
        for x in nuevos:
            items.setdefault(x["u"], x)
        if i % 20 == 0:
            print(f"[{i}/{len(tareas)}] {time.time() - t0:.0f}s, {len(items)} items", file=sys.stderr)

    for it in items.values():
        t = norm(it["t"])
        it["tema"], it["tono"] = clasificar_tema(t), tono(t)
        t = re.sub(r" \| [^|]*$", "", t)  # drop trailing " | Medio" (e.g. "| Q'HUBO Medellín") before matching
        it["actores"] = sorted(s for s, rx in act_rx.items()
                               if rx.search(t) and (s not in HOMONIMOS or CONTEXTO_RX.search(t)))
        it["mun"] = mun_de(t, mun_rx)
    items = {u: it for u, it in items.items() if it["mun"] or it["actores"]}

    todos = sorted(items.values(), key=lambda x: x["f"], reverse=True)
    rm, ra = defaultdict(list), defaultdict(list)
    for it in todos:
        if it["mun"]:
            rm[it["mun"]].append(it)
        for s in it["actores"]:
            ra[s].append(it)

    keep = {it["u"] for g in (*rm.values(), *ra.values()) for it in g[:CAP]}
    out = {
        "generado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "nota": "tema y tono por reglas de palabras clave (scripts/medios.py); tono es heurístico. "
                "Resúmenes sobre todos los ítems; items limitado a 40 por municipio y por actor.",
        "consultas": dict(hechos),
        "items": [{k: it[k] for k in ("t", "u", "m", "f", "mun", "tema", "actores", "tono")}
                  for it in todos if it["u"] in keep],
        "resumen_mun": {d: {"n": len(g), "temas": dict(Counter(x["tema"] for x in g).most_common()),
                            "top_medios": [m for m, _ in Counter(x["m"] for x in g).most_common(5)]}
                        for d, g in sorted(rm.items())},
        "resumen_actor": {s: {"nombre": actores[s], "n": len(g),
                              "tono": {k: sum(x["tono"] == k for x in g) for k in ("negativo", "neutral", "positivo")},
                              "temas": dict(Counter(x["tema"] for x in g).most_common())}
                          for s, g in sorted(ra.items(), key=lambda kv: -len(kv[1]))},
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(items)} únicos, {len(out['items'])} en items, {len(rm)} municipios, {len(ra)} actores, "
          f"{OUT.stat().st_size / 1e6:.2f} MB, {time.time() - t0:.0f}s", file=sys.stderr)


def _check():
    assert clasificar_tema(norm("Capturan a sicario por homicidio en Bello")) == "seguridad"
    assert clasificar_tema(norm("Contraloría revisa contrato de la Alcaldía")) == "corrupción/contratos"
    assert clasificar_tema(norm("Hoy es jueves")) == "otros" == clasificar_tema("viaje a la playa")
    assert clasificar_tema(norm("Cierre de la vía al mar")) == "vías/infraestructura"
    assert tono(norm("Masacre en Segovia")) == "negativo" and tono(norm("Inauguran colegio")) == "positivo"
    assert limpia_nombre("Andrés Felipe Rodríguez 'El Gury'") == "Andrés Felipe Rodríguez"
    rx = actor_rx({"t": "David Alejandro Toro Ramírez", "q": "Daniel Quintero Calle", "m": "José Luis Marín", "l": "Luis Pérez Gutiérrez"})
    hit = lambda s: sorted(k for k, r in rx.items() if r.search(norm(s)))
    assert hit("Siria: explosión en Idlib; Toro herido") == [] == hit("Alejandro Toro habla") == hit("José Luis dijo")
    assert hit("David Toro, senador") == ["t"] and hit("Daniel Quintero y José Marín") == ["m", "q"]
    mrx = [("g", re.compile(r"\bgranada\b"), True), ("e", re.compile(r"\benvigado\b"), False)]
    assert mun_de(norm("Alcalde de Granada, Meta"), mrx) is None and mun_de("granada, antioquia", mrx) == "g"
    assert mun_de(norm("Obras en Envigado"), mrx) == "e"


if __name__ == "__main__":
    _check()
    main()
