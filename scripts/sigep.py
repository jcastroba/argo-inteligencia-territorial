"""Public posts and sanctions by cédula, from datos.gov.co (method: research/11_sigep_perfil_tecnico.md).

- SIGEP PEP (3qxn-uc22): current/recent post with start date.
- Ley 2013 declarations (83qu-fqy5): post history since 2020 (INGRESO/RETIRO dates are publication dates).
- Procuraduría SIRI (iaeu-rcn6): recorded disciplinary sanctions -> controversias.
Only actors with cédula are queried (identity = document). Profiles without one go to data/out/sigep_revision.csv
with the PEP rows that share their full name, for manual review; nothing is written for them.
Adds, never deletes: timeline entries are deduplicated by (cargo, entidad, year).

Usage: python -I scripts/sigep.py [--dry]
"""
import csv, datetime, json, re, sys, unicodedata, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACT = ROOT / 'data/actores'
CACHE = ROOT / 'data/raw/sigep'
SODA = 'https://www.datos.gov.co/resource/{}.json'
HOY = datetime.date.today().isoformat()
ELECTO = re.compile(r'^(SENADOR|REPRESENTANTE A LA C|ALCALDE|GOBERNADOR|CONCEJAL|DIPUTADO|EDIL)', re.I)


def norm(s):
    s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().upper()
    return re.sub(r'\s+', ' ', re.sub(r'[^A-Z ]', ' ', s)).strip()


def reparar(s):
    """83qu-fqy5 ships double-encoded UTF-8 (PERIÃ“DICO)."""
    for enc in ('cp1252', 'latin-1'):  # mojibake may come from either code page
        try:
            return s.encode(enc).decode('utf-8')
        except (UnicodeError, AttributeError):
            pass
    return s


def fecha(s):
    """Text dates: 'aaaa-mm-dd...' or 'dd/mm/aaaa'. Out-of-range values (1912, 2999) are discarded."""
    s = str(s or '')
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})', s) or re.match(r'(\d{2})/(\d{2})/(\d{4})', s)
    if not m:
        return ''
    y, mo, d = (m[1], m[2], m[3]) if len(m[1]) == 4 else (m[3], m[2], m[1])
    iso = f'{y}-{mo}-{d}'
    return iso if '1950-01-01' <= iso <= HOY else ''


TILDES = {'republica': 'República', 'camara': 'Cámara', 'gobernacion': 'Gobernación', 'alcaldia': 'Alcaldía', 'medellin': 'Medellín',
          'educacion': 'Educación', 'planeacion': 'Planeación', 'informacion': 'Información', 'publica': 'Pública', 'publico': 'Público',
          'politica': 'Política', 'tecnico': 'Técnico', 'administracion': 'Administración', 'direccion': 'Dirección', 'gestion': 'Gestión',
          'nacion': 'Nación', 'comision': 'Comisión', 'region': 'Región', 'energia': 'Energía', 'economico': 'Económico', 'bogota': 'Bogotá'}
PART = {'de', 'del', 'la', 'las', 'los', 'y', 'e', 'en', 'para', 'por', 'a', 'al', 'el'}


def legible(s, titulo=False):
    """Readable text from ALL-CAPS registry values: entities in title case, posts in sentence case, accents restored."""
    s = reparar(str(s or '')).strip()
    if s.isupper():
        s = ' '.join(w.lower() if i and w.lower() in PART else w.capitalize() for i, w in enumerate(s.split())) if titulo else s[:1] + s[1:].lower()
    return re.sub(r'\b\w+\b', lambda m: (TILDES[m.group().lower()] if m.group()[0].isupper() else TILDES[m.group().lower()].lower())
                  if m.group().lower() in TILDES else m.group(), s)


def soda(ds, where, select=None, group=None):
    q = {'$where': where, '$limit': 5000}
    if select: q['$select'] = select
    if group: q['$group'] = group
    url = SODA.format(ds) + '?' + urllib.parse.urlencode(q)
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (re.sub(r'\W+', '_', ds + where + (group or ''))[:150] + '.json')
    if f.exists():
        return json.loads(f.read_text(encoding='utf-8'))
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'argo-academico'}), timeout=120) as r:
        data = json.loads(r.read().decode('utf-8'))
    f.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
    return data


def lotes(xs, n=40):
    for i in range(0, len(xs), n):
        yield xs[i:i + n]


def en(campo, docs):
    return f"{campo} in({','.join(repr(d) for d in docs)})"


def entradas(doc, pep, ley):
    """timeline candidates for one document."""
    out = []
    for r in pep.get(doc, []):
        out.append({'desde': fecha(r.get('fecha_vinculacion')), 'hasta': fecha(r.get('fecha_desvinculacion')),
                    'cargo': legible(r.get('denominacion_cargo')), 'entidad': legible(r.get('nombre_entidad'), True),
                    'fuentes': [{'url': 'https://www.datos.gov.co/d/3qxn-uc22', 'medio': 'SIGEP, Personas Expuestas Políticamente (Función Pública)', 'fecha': HOY}]})
    grupos = {}
    for r in ley.get(doc, []):
        k = (legible(r.get('nombre_entidad'), True), legible(r.get('cargo_declarante')))
        g = grupos.setdefault(k, {'ingreso': '', 'retiro': '', 'min': ''})
        t, d = norm(reparar(r.get('tipo_declaracion'))), fecha(r.get('d1'))
        if 'INGRESO' in t: g['ingreso'] = d
        if 'RETIRO' in t: g['retiro'] = fecha(r.get('d2'))
        g['min'] = min(filter(None, [g['min'], d])) if d or g['min'] else ''
    for (ent, cargo), g in grupos.items():
        out.append({'desde': g['ingreso'] or g['min'], 'hasta': g['retiro'], 'cargo': cargo, 'entidad': ent,
                    'nota': 'Fecha aproximada: publicación de la declaración de la Ley 2013',
                    'fuentes': [{'url': 'https://www.datos.gov.co/d/83qu-fqy5', 'medio': 'Declaraciones Ley 2013 de 2019 (Función Pública)', 'fecha': HOY}]})
    for e in out:
        c = norm(e['cargo'])
        posesion = e['desde'][5:10] in ('01-01', '01-02') or '07-1' <= e['desde'][5:10] <= '08-20' or 'nota' in e  # Ley 2013 dates are publication dates
        # Congress seats are always elected; mayor/governor only on an inauguration date (otherwise it is an interim post)
        e['tipo'] = 'electo' if re.match(r'SENADOR|REPRESENTANTE A LA C', c) or (ELECTO.match(c) and posesion) else 'designado'
    return [e for e in out if e['cargo'] and e['entidad']]


def mismo_periodo(e, t):
    """Same post (first word of the post, >= 2 shared words of the entity) and the new start falls inside the known spell."""
    ent = lambda x: set(norm(x.get('entidad')).split()) - {'DE', 'DEL', 'LA', 'LOS', 'Y'}
    if norm(e['cargo'])[:6] != norm(t.get('cargo'))[:6] or len(ent(e) & ent(t)) < min(2, len(ent(e))):
        return False
    d0, d1, x = str(t.get('desde') or '0000'), str(t.get('hasta') or HOY), str(e['desde'] or '')
    return not x or (str(int(d0[:4]) - 1) + d0[4:]) <= x <= d1


def fusionar(a, nuevas, sanciones):
    tl = a.setdefault('timeline', [])
    n = 0
    for e in sorted(nuevas, key=lambda e: 'nota' in e):  # PEP (real start dates) before Ley 2013 (publication dates)
        if not any(mismo_periodo(e, t) for t in tl):
            tl.append(e); n += 1
    tl.sort(key=lambda t: str(t.get('desde') or '9999'))
    cs = a.setdefault('controversias', [])
    hechas = {c.get('titulo') for c in cs}
    for s in sanciones:
        titulo = f"Sanción disciplinaria registrada: {legible(s.get('sanciones'))}" + (f" ({legible(s.get('entidad_sancionado'))})" if s.get('entidad_sancionado') else '')
        if titulo not in hechas:
            cs.append({'titulo': titulo, 'estado': 'registrada en SIRI', 'fecha': fecha(s.get('fecha_efectos_juridicos')),
                       'fuentes': [{'url': 'https://www.datos.gov.co/d/iaeu-rcn6', 'medio': 'Procuraduría, SIRI', 'fecha': HOY}]})
            n += 1
    return n


def main(dry):
    actores = {f: json.loads(f.read_text(encoding='utf-8')) for f in sorted(ACT.glob('*.json'))}
    personas = {f: a for f, a in actores.items() if a.get('tipo', 'persona') == 'persona'}
    docs = sorted({a['cedula'] for a in personas.values() if a.get('cedula')})
    pep, ley, siri = {}, {}, {}
    for d in lotes(docs):
        for r in soda('3qxn-uc22', en('numero_documento', d)):
            pep.setdefault(r['numero_documento'], []).append(r)
        for r in soda('83qu-fqy5', en('numero_documento', d),
                      'numero_documento,nombre_entidad,cargo_declarante,tipo_declaracion,min(fecha_publicac_declarac) as d1,max(fecha_publicac_declarac) as d2',
                      'numero_documento,nombre_entidad,cargo_declarante,tipo_declaracion'):
            ley.setdefault(r['numero_documento'], []).append(r)
        for r in soda('iaeu-rcn6', en('numero_identificacion', d)):
            siri.setdefault(r['numero_identificacion'], []).append(r)
    print(f'{len(docs)} cédulas: PEP {len(pep)}, Ley 2013 {len(ley)}, SIRI {len(siri)}')

    cambios = 0
    for f, a in personas.items():
        d = a.get('cedula')
        if not d: continue
        n = fusionar(a, entradas(d, pep, ley), siri.get(d, []))
        if n:
            cambios += 1
            a['actualizado'] = HOY
            if not dry:
                f.write_text(json.dumps(a, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'perfiles con datos nuevos: {cambios}' + (' (simulación)' if dry else ''))

    # Without cédula: exact full name (>= 3 words) -> accepted only if it maps to ONE document and the PEP entity
    # matches the profile (timeline entity or current role): research/11 §4. Anything else goes to manual review.
    sig = lambda t: set(norm(t).split()) - {'DE', 'DEL', 'LA', 'LOS', 'Y', 'NACIONAL', 'REPUBLICA'}
    revisar, aceptados = [], 0
    for f, a in personas.items():
        nombre = norm(a.get('nombre'))
        if a.get('cedula') or len(nombre.split()) < 3:
            continue
        like = '%' + '%'.join(nombre.split()[-2:]) + '%'
        filas = [r for r in soda('3qxn-uc22', f"upper(nombre_pep) like '{like}'") if norm(r.get('nombre_pep')) == nombre]
        if not filas:
            continue
        docs = {r['numero_documento'] for r in filas}
        contexto = [t.get('entidad', '') for t in a.get('timeline', [])] + [a.get('rol_actual', '')]
        corrobora = any(len(sig(r.get('nombre_entidad')) & sig(c)) >= 1 and sig(r.get('nombre_entidad')) & sig(c) != set() for r in filas for c in contexto)
        if len(docs) == 1 and corrobora:
            a['cedula'] = docs.pop()  # internal key only; build_actores.py keeps it out of the public app
            fusionar(a, entradas(a['cedula'], {a['cedula']: filas}, {}), [])
            a['actualizado'] = HOY
            aceptados += 1
            if not dry:
                f.write_text(json.dumps(a, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        else:
            revisar += [{'actor_id': a['id'], 'nombre_pep': r.get('nombre_pep'), 'doc_3': str(r.get('numero_documento'))[:3] + '…',
                         'cargo': r.get('denominacion_cargo'), 'entidad': r.get('nombre_entidad'),
                         'motivo': 'varios documentos' if len(docs) > 1 else 'la entidad no coincide con el perfil'} for r in filas]
    with (ROOT / 'data/out/sigep_revision.csv').open('w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, ['actor_id', 'nombre_pep', 'doc_3', 'cargo', 'entidad', 'motivo']); w.writeheader(); w.writerows(revisar)
    print(f'sin cédula: {aceptados} emparejados por nombre completo + entidad; {len({r["actor_id"] for r in revisar})} a revisión manual (data/out/sigep_revision.csv)')


if __name__ == '__main__':
    assert norm('SIMÓN MOLINA GÓMEZ') == norm('SIMON MOLINA GOMEZ')
    assert fecha('2999-01-01') == '' and fecha('15/07/2026') == '2026-07-15' and fecha('2024-01-02T00:00:00') == '2024-01-02'
    assert reparar('PERIÃ“DICO') == 'PERIÓDICO'
    main('--dry' in sys.argv)
