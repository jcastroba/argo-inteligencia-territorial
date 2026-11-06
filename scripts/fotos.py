"""Fotos y logos de la red: primero Wikidata + Wikimedia Commons (licencia libre, autor citado); a quien
le falte, retratos oficiales (Senado, Cámara, Asamblea de Antioquia) y logos de las webs de los partidos,
con la fuente citada en fotos.json (uso académico).

Dos consultas SPARQL traen a todos los políticos colombianos con foto (ciudadanía colombiana y partido,
cargo u ocupación de político) y a las organizaciones colombianas con logo o escudo; el cruce con los
nombres de la red es local. Un nombre que empata con dos personas distintas se descarta (homónimos).
Salida: app/public/fotos/<id>.<ext> y app/public/data/fotos.json {id: {src, autor, licencia, pagina, qid}}.
Uso: python -I scripts/fotos.py
"""
import io, json, re, time, unicodedata
from html import unescape
from pathlib import Path
from urllib.parse import unquote
import requests
from rapidfuzz import fuzz
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / 'app/public/fotos'
OUT = ROOT / 'app/public/data/fotos.json'
S = requests.Session()
NAVEGADOR = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36'  # gov.co sites reject bot agents
S.headers['User-Agent'] = 'Argo-inteligencia-territorial/0.1 (uso interno; investigacion electoral)'

PERSONAS = '''SELECT ?q ?img (GROUP_CONCAT(DISTINCT ?n; separator="|") AS ?ns) WHERE {
  ?q wdt:P31 wd:Q5; wdt:P27 wd:Q739; wdt:P18 ?img.
  FILTER EXISTS { { ?q wdt:P102 [] } UNION { ?q wdt:P39 [] } UNION { ?q wdt:P106 wd:Q82955 } }
  { ?q rdfs:label ?n FILTER(LANG(?n) IN ("es","en")) } UNION { ?q skos:altLabel ?n FILTER(LANG(?n) = "es") }
} GROUP BY ?q ?img'''
ORGS = '''SELECT ?q ?img (GROUP_CONCAT(DISTINCT ?n; separator="|") AS ?ns) WHERE {
  ?q wdt:P17 wd:Q739; wdt:P154|wdt:P94|wdt:P158 ?img.
  { ?q rdfs:label ?n FILTER(LANG(?n) = "es") } UNION { ?q skos:altLabel ?n FILTER(LANG(?n) = "es") }
} GROUP BY ?q ?img'''


def slug(s):  # same as Tablero2027.jsx
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn').lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def get(url, **kw):
    for i in range(6):
        r = S.get(url, timeout=120, **kw)
        if r.status_code == 429:
            time.sleep(int(r.headers.get('retry-after', 0) or 0) or 10 * (i + 1)); continue
        r.raise_for_status(); time.sleep(1)  # Wikimedia pide tráfico lento y serial a clientes sin cuenta
        return r
    raise RuntimeError(f'429 persistente en {url}')


def sparql(q):
    rows = get('https://query.wikidata.org/sparql', params={'query': q}, headers={'Accept': 'application/sparql-results+json'}).json()['results']['bindings']
    out = {}
    for r in rows:  # one image per item is enough
        qid = r['q']['value'].rsplit('/', 1)[1]
        out.setdefault(qid, {'archivo': unquote(r['img']['value'].rsplit('/', 1)[1]), 'nombres': r['ns']['value'].split('|')})
    return out


STOP = {'de', 'del', 'la', 'las', 'los', 'el', 'y', 'e', 's', 'a', 'sas', 'sa'}
COMPUESTO = re.compile(r'\by\b|/|familia|madre|padre|herman|espos|hij[oa]|alias', re.I)
PREFIJO = re.compile(r'^(alcaldia( municipal)?|gobernacion|municipio|departamento) (de )?')


def tok(s):
    s = slug(re.sub(r'\(.*?\)', ' ', s)).replace('-', ' ')
    return [t for t in s.split() if t not in STOP]


def emparejar(nodos, items, persona):
    """Persona: same first name and every token of the Wikidata name (2+) inside the network name.
    Organization: near-identical full name ("Alcaldía de X" ~ X). Ties are dropped as namesake risk."""
    nombres = [(qid, tok(n)) for qid, it in items.items() for n in it['nombres']]
    res = {}
    for nd in nodos:
        if persona and COMPUESTO.search(nd['label']): continue
        if not persona and re.fullmatch(r'empresa:\d+', nd['id']): continue  # cédula: a natural person, not a company
        tn = tok(nd['label']) if persona else tok(PREFIJO.sub('', ' '.join(tok(nd['label']))))
        if len(tn) < (2 if persona else 1): continue
        if persona:  # a nickname in parentheses ("Jonathan Pulido ('Jota Pe Hernández')") counts as a second name
            variantes = [tn] + [tok(x) for x in re.findall(r"\(['\"‘“]?(.+?)['\"’”]?\)", nd['label'])]
            cand = [(len(tw), q) for q, tw in nombres for tv in variantes if len(tw) >= 2 and tv and tw[0] == tv[0] and set(tw) <= set(tv)]
        else:
            cand = [(fuzz.token_sort_ratio(' '.join(tn), ' '.join(tw)), q) for q, tw in nombres if tw]
            cand = [c for c in cand if c[0] >= 92]
        if not cand: continue
        top = max(c[0] for c in cand)
        qids = {q for sc, q in cand if sc == top}
        if len(qids) == 1: res[nd['id']] = qids.pop()
    return res


def archivo_de(nid, url):  # "partido:x" is not a valid Windows file name
    return re.sub(r'[^a-z0-9-]+', '_', nid) + (Path(url.split('?')[0]).suffix.lower() or '.jpg')


def miniatura(datos, destino):
    im = Image.open(io.BytesIO(datos)).convert('RGB')
    im.thumbnail((250, 250))
    im.save(destino, 'JPEG', quality=85)


def html(url):
    return get(url, headers={'User-Agent': NAVEGADOR}).content.decode('utf8', 'ignore')


SENADO = 'https://www.senado.gov.co/index.php/el-senado/senadores'
CAMARA = 'https://www.camara.gov.co/representantes'
ASAMBLEA = 'https://asambleadeantioquia.gov.co/diputados/'
LOGOS = {  # party websites (Wikimedia has no logo for these)
    'partido:centro-democratico': {'img': 'https://www.centrodemocratico.com/wp-content/uploads/2023/02/favicon.jpg', 'autor': 'Partido Centro Democrático', 'pagina': 'https://www.centrodemocratico.com'},
    'partido:pacto-historico': {'img': 'https://pactohistorico.co/wp-content/uploads/2025/06/favicon-300x300.webp', 'autor': 'Pacto Histórico', 'pagina': 'https://pactohistorico.co'},
}


def senado():  # <img src=".../Fotos_Senadores_.../x.jpg" alt="Apellidos Nombres" class="modazdirectory__image">
    return [{'nombre': unescape(m[1]), 'img': m[0], 'autor': 'Senado de la República', 'pagina': SENADO}
            for m in re.findall(r'<img src="([^"]+)" alt="([^"]+)" class="modazdirectory__image"', html(SENADO))]


def camara():  # embedded JSON: departamentosInfo = {"Antioquia": [{"Nombre", "Imagen", ...}], ...}
    t = html(CAMARA)
    m = re.search(r'departamentosInfo\s*=\s*(?=\{)', t)
    if not m: return []
    datos, _ = json.JSONDecoder().raw_decode(t[m.end():])
    return [{'nombre': r['Nombre'], 'img': r['Imagen'], 'autor': 'Cámara de Representantes', 'pagina': CAMARA}
            for reps in datos.values() for r in reps if r.get('Imagen')]


def asamblea():  # portrait <img> followed by the deputy's name in the next text node
    t = re.sub(r'\s+', ' ', html(ASAMBLEA))
    out = []
    for m in re.finditer(r'<img[^>]+src="(https://[^"]+/uploads/[^"]+\.(?:jpe?g|png|webp))"[^>]*>', t):
        nombre = unescape(next((x.strip() for x in re.sub(r'<[^>]+>', '|', t[m.end():m.end() + 400]).split('|') if x.strip()), ''))
        if re.fullmatch(r"[A-ZÁÉÍÓÚÑ' ]{8,60}", nombre):
            out.append({'nombre': nombre, 'img': m.group(1), 'autor': 'Asamblea de Antioquia', 'pagina': ASAMBLEA})
    return out


def emparejar_oficial(nodos, oficiales):
    """Official lists order names "Apellidos Nombres" and vary spelling (Nadia/Nadya, Scaf/Scaff): count
    network-name tokens that fuzzily appear in the official name; need 3 (or both of a 2-word name) incl. the first name."""
    res = {}
    lista = [(o, tok(o['nombre'])) for o in oficiales]
    for nd in nodos:
        if COMPUESTO.search(nd['label']): continue
        tn = tok(nd['label'])
        if len(tn) < 2: continue
        cand = []
        for o, tw in lista:
            k = sum(any(fuzz.ratio(x, y) >= 80 for y in tw) for x in tn)
            # both names keep an unmatched word (Cano Martínez vs Cano Ramírez): different people
            choque = k < len(tn) and any(all(fuzz.ratio(y, x) < 80 for x in tn) for y in tw)
            if not choque and k >= min(3, len(tn)) and any(fuzz.ratio(tn[0], y) >= 80 for y in tw): cand.append((k, o['img'], o))
        if not cand: continue
        top = max(c[0] for c in cand)
        mejores = {c[1]: c[2] for c in cand if c[0] == top}
        if len(mejores) == 1: res[nd['id']] = next(iter(mejores.values()))
    return res


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    nodos = json.loads((ROOT / 'app/public/data/red.json').read_text(encoding='utf8'))['nodes']
    vistos = {n['id'] for n in nodos}
    for a in json.loads((ROOT / 'app/public/data/aspirantes2027.json').read_text(encoding='utf8')):
        nid = slug(a['nombre'])
        if nid not in vistos: vistos.add(nid); nodos.append({'id': nid, 'label': a['nombre'], 'tipo': 'persona'})

    personas, orgs = sparql(PERSONAS), sparql(ORGS)
    print('wikidata: personas', len(personas), 'organizaciones', len(orgs), flush=True)
    items = {**personas, **orgs}
    match = {**emparejar([n for n in nodos if n['tipo'] == 'persona'], personas, True),
             **emparejar([n for n in nodos if n['tipo'] != 'persona'], orgs, False)}

    previas = json.loads(OUT.read_text(encoding='utf8')) if OUT.exists() else {}
    fotos = {}
    for nid, qid in list(match.items()):  # already downloaded with the same item: no Commons call
        f = previas.get(nid)
        if f and f.get('qid') == qid and (OUT_DIR / f['src'].rsplit('/', 1)[1]).exists(): fotos[nid] = f; del match[nid]

    # License and author for every new file, 50 titles per request.
    archivos = sorted({items[q]['archivo'] for q in match.values()})
    info = {}
    for i in range(0, len(archivos), 50):
        p = get('https://commons.wikimedia.org/w/api.php', params={'action': 'query', 'format': 'json', 'prop': 'imageinfo', 'iiprop': 'url|extmetadata',
                'iiurlwidth': 250, 'titles': '|'.join('File:' + a for a in archivos[i:i + 50])}).json()['query']
        norm = {x['to']: x['from'] for x in p.get('normalized', [])}
        for pg in p['pages'].values():
            if pg.get('imageinfo'): info[norm.get(pg['title'], pg['title'])[5:]] = pg['imageinfo'][0]

    limpiar = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s or '')).strip()
    for nid, qid in match.items():
        ii = info.get(items[qid]['archivo'])
        if not ii or not ii.get('thumburl'): continue
        nombre = archivo_de(nid, ii['thumburl'])
        if not (OUT_DIR / nombre).exists(): (OUT_DIR / nombre).write_bytes(get(ii['thumburl']).content)
        meta = ii.get('extmetadata', {})
        fotos[nid] = {'src': f'/fotos/{nombre}', 'autor': limpiar(meta.get('Artist', {}).get('value'))[:120],
                      'licencia': limpiar(meta.get('LicenseShortName', {}).get('value')), 'pagina': ii.get('descriptionurl'), 'qid': qid}

    # Official portraits and party logos for whoever is still missing. Not free-licensed: used for academic
    # purposes with the source cited (Ley 23 de 1982, arts. 31-32); rights belong to each institution.
    ids = {n['id'] for n in nodos}
    faltan = [n for n in nodos if n['id'] not in fotos]
    oficiales = senado() + camara() + asamblea()
    print('oficiales:', len(oficiales), flush=True)
    for nid, o in {**emparejar_oficial([n for n in faltan if n['tipo'] == 'persona'], oficiales), **LOGOS}.items():
        if nid in fotos or nid not in ids: continue
        nombre = archivo_de(nid, '.jpg')
        try:
            if not (OUT_DIR / nombre).exists(): miniatura(get(o['img'], headers={'User-Agent': NAVEGADOR}).content, OUT_DIR / nombre)
        except Exception as ex:
            print('sin imagen', nid, ex); continue
        fotos[nid] = {'src': f'/fotos/{nombre}', 'autor': o['autor'], 'licencia': 'Uso académico con cita de fuente; © ' + o['autor'],
                      'pagina': o['pagina'], 'fuente': o['img']}
    OUT.write_text(json.dumps(fotos, ensure_ascii=False, indent=0), encoding='utf8')
    por = {}
    for n in nodos: por.setdefault(n['tipo'], [0, 0]); por[n['tipo']][1] += 1; por[n['tipo']][0] += n['id'] in fotos
    print('fotos', len(fotos), {k: f'{a}/{b}' for k, (a, b) in por.items()})


if __name__ == '__main__':
    main()
