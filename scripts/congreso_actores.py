"""Congreso 2026 (escrutinio, corte 2026-07-17) -> people list + profile stubs in data/actores.

Scope: every elected senator (national) and representative for Antioquia, plus non-elected candidates with
>= MIN_ANT votes in Antioquia (cut to avoid hundreds of near-empty profiles; change it here). Elected = cifra repartidora over the escrutinio (Senado 100 seats, umbral 3 % of valid
votes; Cámara 17 seats, umbral 50 % of the quotient), then overridden by the official roster in
data/out/congreso2026_electos_oficiales.csv when it exists (columns: corporacion, nombre, cedula).
Closed lists: candidates take seats in list order.

Existing profiles (matched by cédula, then by normalized name) only get their congreso2026 entry refreshed.
New people get a stub with an empty vida_digital, to be filled later.

Usage: python -I scripts/congreso_actores.py [--dry]   (--dry: write the CSV only, touch no profile)
"""
import csv, heapq, json, re, sys, unicodedata
from difflib import SequenceMatcher
from collections import defaultdict
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
W = ROOT / 'data/raw/_work/congreso2026'
ACT = ROOT / 'data/actores'
OUT = ROOT / 'data/out/congreso2026_personas.csv'
OFICIAL = ROOT / 'data/out/congreso2026_electos_oficiales.csv'
MIN_ANT = 2600  # non-elected candidates below this are left out
FUENTE = {'url': 'https://observatorio.registraduria.gov.co/views/electoral/historicos-resultados.php',
          'medio': 'Registraduría, escrutinio Congreso 2026 (MMV, corte 2026-07-17)', 'fecha': '2026-07-17'}


def norm(s):
    s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().upper()
    return re.sub(r'\s+', ' ', re.sub(r'[^A-Z ]', ' ', s)).strip()


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', norm(s).lower()).strip('-')


def dhondt(listas, validos, seats, umbral):
    ok = {p: v for p, v in listas.items() if v >= umbral}
    cur = defaultdict(int)
    for _, p in heapq.nlargest(seats, [(v / d, p) for p, v in ok.items() for d in range(1, seats + 1)]):
        cur[p] += 1
    return cur


def corporacion(c, corp, circ, dep, seats, umbral_fn, nombre):
    dfilter = f"and dep = '{dep}'" if dep else ''
    rows = c.execute(f"""select cast(par as int) p, cast(cand as int) k, sum(votos) v, sum(votos) filter (where dep = '01') va
        from read_parquet('{W / 'MMV_9999_nacional_agg.parquet'}') where corp = '{corp}' and circ = '{circ}' {dfilter} group by all""").fetchall()
    blancos = sum(v for p, k, v, _ in rows if p == 0 and k == 996)
    listas = defaultdict(int)
    for p, k, v, _ in rows:
        if p: listas[p] += v
    validos = sum(listas.values()) + blancos
    cur = dhondt(listas, validos, seats, umbral_fn(validos, seats))
    votos = {(p, k): (v, va or 0) for p, k, v, va in rows}
    dk = f"and dkey = '{dep}'" if dep else ''
    cands = c.execute(f"""select cast(par as int) p, cast(cand as int) k, trim(nombre), cedula, trim(partido_nombre)
        from read_csv('{W / 'candidatos.csv'}', all_varchar = true) where corp = '{corp}' and circ = '{circ}' {dk} and cand <> '0'""").fetchall()
    por_lista = defaultdict(list)
    for p, k, n, ced, part in cands:
        v, va = votos.get((p, k), (0, 0))
        por_lista[p].append(dict(corporacion=nombre, partido=part, nombre=n, cedula=ced or '', votos=v, votos_antioquia=va, k=k))
    out = []
    for p, xs in por_lista.items():
        cerrada = sum(x['votos'] for x in xs) == 0
        xs.sort(key=lambda x: x['k'] if cerrada else -x['votos'])
        for i, x in enumerate(xs, 1):
            x.update(lista_cerrada=cerrada, rank_en_lista=i, curules_lista=cur.get(p, 0), votos_lista=listas.get(p, 0), elegido=i <= cur.get(p, 0))
            out.append(x)
    print(f"{nombre}: {sum(cur.values())} curules, {len(out)} candidatos, umbral {umbral_fn(validos, seats):,.0f}")
    return out


def main(dry):
    c = duckdb.connect()
    gente = corporacion(c, '001', '0', None, 100, lambda v, s: .03 * v, 'SENADO')
    gente += corporacion(c, '002', '1', '01', 17, lambda v, s: .5 * v / s, 'CAMARA')
    if OFICIAL.exists():  # official roster wins over our seat estimate
        # Official names come as "Apellidos Nombres" without cédula: match by word set, order-free. The official
        # name may drop a second name/surname, so subset counts if it has >= 3 words (2-word subsets collide).
        of = [(r['corporacion'].upper(), r.get('cedula') or '', frozenset(norm(r['nombre']).split()), r['nombre'])
              for r in csv.DictReader(OFICIAL.open(encoding='utf-8'))]
        usados = set()
        for x in gente:
            t = frozenset(norm(x['nombre']).split())
            hit = [o for o in of if o[0] == x['corporacion'] and ((o[1] and o[1] == x['cedula']) or o[2] == t or (len(o[2]) >= 3 and o[2] <= t)
                   or SequenceMatcher(None, ' '.join(sorted(o[2])), ' '.join(sorted(t))).ratio() >= .95)]  # one-letter spelling gaps (Scaf/Scaff)
            x['elegido'] = bool(hit)
            usados.update(o[3] for o in hit)
        sin = [r for r in csv.DictReader(OFICIAL.open(encoding='utf-8')) if r['nombre'] not in usados]
        print(f"lista oficial aplicada: {len(usados)} de {len(of)} emparejados; agregados desde la lista oficial: {[r['nombre'] for r in sin]}")
        # special seats (oposición, indígenas, CITREP) are not in the lists processed above: add them as elected, votes unknown
        orden = lambda r: ' '.join(r['nombre'].split()[2:] + r['nombre'].split()[:2]) if r['corporacion'].upper() == 'SENADO' else r['nombre']
        gente += [dict(corporacion=r['corporacion'].upper(), partido=r['partido'], nombre=orden(r), cedula=r.get('cedula') or '', votos=None,
                       votos_antioquia=0, elegido=True, circunscripcion=r['circunscripcion']) for r in sin]
    gente = [x for x in gente if x['elegido'] or x['votos_antioquia'] >= MIN_ANT]
    cols = ['corporacion', 'partido', 'nombre', 'cedula', 'votos', 'votos_antioquia', 'votos_lista', 'lista_cerrada', 'rank_en_lista', 'curules_lista', 'elegido']
    with OUT.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, cols, extrasaction='ignore'); w.writeheader(); w.writerows(gente)
    print(f"{len(gente)} personas -> {OUT.relative_to(ROOT)}")
    if dry: return

    existentes = {}
    for f in ACT.glob('*.json'):
        a = json.loads(f.read_text(encoding='utf-8'))
        if a.get('cedula'): existentes[a['cedula']] = f
        existentes[norm(a.get('nombre'))] = f
    nuevos = actualizados = 0
    for x in gente:
        e = {'eleccion': 'congreso2026', 'corporacion': x['corporacion'], 'votos': x['votos'], 'votos_antioquia': x['votos_antioquia'],
             'elegido': x['elegido'], 'partido': x['partido'], 'fuentes': [FUENTE]}
        f = (x['cedula'] and existentes.get(x['cedula'])) or existentes.get(norm(x['nombre']))  # empty cédula must never match
        if f:
            a = json.loads(f.read_text(encoding='utf-8'))
            a['electoral'] = [y for y in a.get('electoral', []) if not (y.get('eleccion') == 'congreso2026' and y.get('corporacion') == x['corporacion'])] + [e]
            a.setdefault('cedula', x['cedula']) or a.update(cedula=a['cedula'] or x['cedula'])
            actualizados += 1
        else:
            f = ACT / f"{slug(x['nombre'])}.json"
            cargo = ('Senador' if x['corporacion'] == 'SENADO' else 'Representante a la Cámara por Antioquia') + ' 2026-2030'
            a = {'id': f.stem, 'nombre': x['nombre'].title(), 'cedula': x['cedula'], 'tipo': 'persona',
                 'rol_actual': cargo if x['elegido'] else f"Candidato no electo al {'Senado' if x['corporacion'] == 'SENADO' else 'Cámara (Antioquia)'} 2026",
                 'partido': x['partido'], 'familia_politica': '', 'territorio_base': ['05'],
                 'redes': {}, 'vida_digital': {'cuentas': [], 'actividad': [], 'publicaciones_destacadas': []},
                 'resumen': '', 'perfil_tecnico': {'formacion': [], 'profesion': ''}, 'timeline': [], 'electoral': [e],
                 'legislativo': [], 'posturas': [], 'contratos': [], 'financiacion': [], 'relaciones': [], 'alertas': [], 'controversias': [],
                 'origen': 'congreso_actores.py (perfil base; falta investigación)'}
            existentes[norm(x['nombre'])] = f
            if x['cedula']: existentes[x['cedula']] = f
            nuevos += 1
        f.write_text(json.dumps(a, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"perfiles: {nuevos} nuevos, {actualizados} actualizados")


if __name__ == '__main__':
    main('--dry' in sys.argv)
