"""Hitos territoriales 2018-2026 por municipio de Antioquia → app/public/data/hitos/<dane>.json.

Tipos: resultado (quién gana alcaldía/gobernación), giro (el ganador cambia de lado izquierda↔derecha entre
contiendas consecutivas), crecimiento/caida (familias y partidos frente a la elección anterior de la misma
corporación), electo_territorio (Cámara, Asamblea y Senado con base en el municipio), concejo (curules por
cifra repartidora), asamblea (representación propia) y tema (prensa).
Clasificación ideológica = la de la app (app/src/lib/ideologia.json + reglas de familias.js), con overrides
opcionales de data/out/clasificacion_firmas.csv (eleccion, corp, dane, partido, score, familia).
Uso: python -I scripts/hitos.py  |  python -I scripts/hitos.py --test
"""
import csv, json, re, sys, unicodedata
from collections import defaultdict
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'app/public/data'
OUT = DATA / 'hitos'
CANON = ROOT / 'data/canon'

FAMILIAS = {  # label, default eje (app/src/lib/familias.js)
    'progresista': ('progresista', -1), 'verde': ('verde / centroizquierda', -0.6), 'liberal': ('liberal', 0),
    'centro': ('centro / coaliciones', 0), 'centroderecha': ('centroderecha', 0.5), 'conservador': ('conservador', 0.7),
    'derecha': ('derecha', 1), 'independiente': ('independientes / firmas', 0), 'otros': ('otros', 0)}
# Fallback rules read from the app so both always agree: [/regex/i, 'familia'] lines in familias.js.
REGLAS = re.findall(r"^\s*\[/(.+)/i, '(\w+)'\],?$", (ROOT / 'app/src/lib/familias.js').read_text(encoding='utf8'), re.M)
IDEO = [dict(x, rx=re.compile(x['re'], re.I)) for x in json.loads((ROOT / 'app/src/lib/ideologia.json').read_text(encoding='utf8'))]
CORP = {'senado': 'Senado', 'camara': 'Cámara', 'presidente': 'Presidencia', 'alcalde': 'Alcaldía', 'gobernador': 'Gobernación',
        'asamblea': 'Asamblea', 'concejo': 'Concejo'}
VUELTA = {'presidencia2018_1v': '1ª vuelta', 'presidencia2018_2v': '2ª vuelta', 'presidencia2022_1v': '1ª vuelta',
          'presidencia2022_2v': '2ª vuelta', 'presidencia2026_1v': '1ª vuelta', 'presidencia2026_2v': '2ª vuelta'}
SEQ = [('congreso2018', 'senado'), ('presidencia2018_1v', 'presidente'), ('presidencia2018_2v', 'presidente'), ('territoriales2019', 'alcalde'),
       ('congreso2022', 'senado'), ('presidencia2022_1v', 'presidente'), ('presidencia2022_2v', 'presidente'), ('territoriales2023', 'alcalde'),
       ('congreso2026', 'senado'), ('presidencia2026_1v', 'presidente'), ('presidencia2026_2v', 'presidente')]
SEQ_GOB = [('territoriales2019', 'gobernador'), ('territoriales2023', 'gobernador')]
MISMA_CORP = [[('congreso2018', 'senado'), ('congreso2022', 'senado'), ('congreso2026', 'senado')],
              [('congreso2018', 'camara'), ('congreso2022', 'camara'), ('congreso2026', 'camara')],
              [('presidencia2018_1v', 'presidente'), ('presidencia2022_1v', 'presidente'), ('presidencia2026_1v', 'presidente')],
              [('presidencia2018_2v', 'presidente'), ('presidencia2022_2v', 'presidente'), ('presidencia2026_2v', 'presidente')]] +              [[('territoriales2019', c), ('territoriales2023', c)] for c in ('alcalde', 'gobernador', 'asamblea', 'concejo')]
CONCEJO_TAMANOS = (7, 9, 11, 13, 15, 17, 19, 21)  # Ley 136 de 1994 art. 22, por población
# Estatuto de la Oposición (Art. 112 C.P., Ley 1909 de 2018 art. 25): quien queda segundo a alcaldía/gobernación ocupa
# una de las curules del Concejo/Asamblea (no se suma: la cifra repartidora reparte N-1). Casos en que la rechazó:
RECHAZAN_SEGUNDO = {('territoriales2023', 'asamblea', '')}  # Luis Pérez, Gobernación 2023 (Valora Analitik, nov. 2023)

sin_tildes = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s or '') if unicodedata.category(c) != 'Mn')
norm = lambda s: re.sub(r'\s+', ' ', sin_tildes(s).upper()).strip()


def cargar_overrides():
    f = ROOT / 'data/out/clasificacion_firmas.csv'
    if not f.exists(): return {}
    out = {}
    for r in csv.DictReader(f.open(encoding='utf8')):
        try: sc = float(r['score']) if r.get('score') not in (None, '') else None
        except ValueError: sc = None
        out[(r.get('eleccion', ''), r.get('corp', ''), r.get('dane', ''), norm(r.get('partido', '')))] = (r.get('familia') or 'otros', sc)
    return out


OVR = cargar_overrides()


def clasif(partido, eleccion='', corp='', dane=''):
    """(familia, score) like familiaDe/scoreDe in the app; score None = unknown position."""
    p = partido or ''
    for k in ((eleccion, corp, dane, norm(p)), (eleccion, corp, '', norm(p)), ('', '', '', norm(p))):
        if k in OVR: return OVR[k]
    for x in IDEO:
        if x['rx'].search(sin_tildes(p)) or x['rx'].search(p):
            return (x['familia'] if x['familia'] in FAMILIAS else 'otros'), (x['score'] if isinstance(x['score'], (int, float)) else None)
    for rx, f in REGLAS:
        if re.search(rx, p, re.I): return f, (None if f in ('otros', 'independiente') else FAMILIAS[f][1])
    return 'otros', None


def miles(n):
    return f'{n:,}'.replace(',', '.')


def lado(score):
    return None if score is None else 'izquierda' if score <= -0.15 else 'derecha' if score >= 0.15 else 'centro'


def corto(p):  # "PARTIDO POLÍTICO CREEMOS" → "Creemos"
    p = re.sub(r'\(.*?\)|PARTIDO POL[IÍ]TICO|PARTIDO|MOVIMIENTO', '', p or '', flags=re.I).strip(' -')
    return p.title() if p.isupper() else p


def dhondt(votos, curules, blancos=0, umbral_frac=0.5):
    """Cifra repartidora (Art. 263 C.P.) with threshold = umbral_frac × quota; quota = valid votes (lists + blank) / seats.
    If no list passes the threshold, all lists take part."""
    if curules <= 0: return {}
    umbral = (sum(votos.values()) + blancos) / curules * umbral_frac
    pasan = {k: v for k, v in votos.items() if v >= umbral} or votos
    q = sorted(((v / d, k) for k, v in pasan.items() for d in range(1, curules + 1)), reverse=True)
    out = defaultdict(int)
    for _, k in q[:curules]: out[k] += 1
    return dict(out)


def tamano_concejo(max_lista):
    """Lists can't exceed the seats (Ley 1475 de 2011 art. 28), so the size is the smallest legal size >= the longest list.
    ponytail: misses councils where no party filled its list; DANE population (Ley 136 art. 22) is the upgrade path."""
    return next((t for t in CONCEJO_TAMANOS if t >= max_lista), CONCEJO_TAMANOS[-1])


# ---------- data ----------
ELEC = {e['id']: e for e in json.loads((DATA / 'elecciones.json').read_text(encoding='utf8'))}
_cache = {}


def mj(e, c):
    if (e, c) not in _cache:
        f = DATA / f'elecciones/{e}/{c}/municipios.json'
        _cache[(e, c)] = json.loads(f.read_text(encoding='utf8')) if f.exists() else None
    return _cache[(e, c)]


def fuente(e, c):
    d = mj(e, c)
    return (d or {}).get('meta', {}).get('fuente') or ELEC.get(e, {}).get('fuente') or 'Registraduría'


def anio(e): return ELEC[e]['fecha'][:4]


def nombre(e, c):
    return f"{CORP[c]} {anio(e)}" + (f" {VUELTA[e]}" if e in VUELTA else '')


def validos(r): return sum(r.get('v', {}).values()) + (r.get('b') or 0)


def segundo(e, c, dane=None):
    """Runner-up (name, party) of an executive race, in one municipio or the whole department; None if declined/absent."""
    corp = {'alcalde': 'concejo', 'gobernador': 'asamblea'}[c]
    if (e, corp, dane or '') in RECHAZAN_SEGUNDO: return None
    d = mj(e, c)
    if not d: return None
    tot = defaultdict(int)
    for r in (d['mun'].values() if dane is None else [d['mun'].get(dane) or {}]):
        for ck, v in (r.get('v') or {}).items():
            if ck != 'c0': tot[ck] += v
    top = sorted(tot.items(), key=lambda x: -x[1])
    if len(top) < 2: return None
    C = {x['k']: x for x in d['cands']}
    return C[top[1][0]]['n'].title(), C[top[1][0]]['p']


def ganador(e, c, dane):
    """Winner in the municipio: candidate for uninominal contests, top list otherwise."""
    d = mj(e, c)
    r = d and d['mun'].get(dane)
    if not r: return None
    val = validos(r) or 1
    if c in ('senado', 'camara', 'asamblea', 'concejo'):
        P = {p['k']: p['n'] for p in d['parts']}
        k, v = max(r['p'].items(), key=lambda x: x[1])
        quien, partido = corto(P[k]), P[k]
    else:
        C = {x['k']: x for x in d['cands']}
        k, v = max(((k, v) for k, v in r['v'].items() if k != 'c0'), key=lambda x: x[1])
        quien, partido = C[k]['n'].title(), C[k]['p']
    fam, sc = clasif(partido, e, c, dane)
    return {'quien': quien, 'partido': partido, 'familia': fam, 'score': sc, 'lado': lado(sc), 'pct': v / val, 'votos': v}


def shares(e, c, dane, por='familia'):
    d = mj(e, c)
    r = d and d['mun'].get(dane)
    if not r: return None
    val = validos(r) or 1
    P = {p['k']: p['n'] for p in d['parts']}
    out = defaultdict(int)
    for k, v in r['p'].items():
        fam, sc = clasif(P[k], e, c, dane)
        out[fam if por == 'familia' else (lado(sc) or 'otros') if por == 'lado' else corto(P[k])] += v
    return {k: (v, v / val) for k, v in out.items()}, r.get('vot') or 0


# ---------- hitos ----------
def h(e, tipo, titulo, detalle='', valor=None, c=None):
    return {'fecha': ELEC[e]['fecha'], 'eleccion': e, 'tipo': tipo, 'titulo': titulo, 'detalle': detalle,
            **({'valor': round(valor, 4)} if valor is not None else {}), 'fuente': fuente(e, c) if c else ELEC[e].get('fuente', '')}


def resultados(dane):
    out = []
    for e, c in [('territoriales2019', 'alcalde'), ('territoriales2023', 'alcalde'), ('territoriales2019', 'gobernador'), ('territoriales2023', 'gobernador')]:
        g = ganador(e, c, dane)
        if not g: continue
        fam = FAMILIAS[g['familia']][0]
        verbo = 'gana' if c == 'alcalde' else 'gana aquí'
        out.append(h(e, 'resultado', f"{anio(e)} · {CORP[c]}: {verbo} {g['quien']} ({corto(g['partido'])}, {fam})",
                     f"{g['pct']:.0%} de los votos válidos ({miles(g['votos'])} votos).", g['pct'], c))
    return out


def giros(dane):
    out = []
    for seq in (SEQ, SEQ_GOB):
        prev = None
        for e, c in seq:
            g = ganador(e, c, dane)
            if not g or g['lado'] in (None, 'centro'):
                continue  # unknown or centre: keep the last clear side
            if prev and prev[2]['lado'] != g['lado']:
                pe, pc, pg = prev
                out.append(h(e, 'giro', f"{anio(e)} · {CORP[c]}: gana la {g['lado']} ({corto(g['partido'])}) tras voto de {pg['lado']} en {nombre(pe, pc)}",
                             f"En {nombre(pe, pc)} ganó {pg['quien']} ({pg['lado']}, {pg['pct']:.0%}); en {nombre(e, c)} ganó {g['quien']} "
                             f"({corto(g['partido'])}, {g['lado']}, {g['pct']:.0%}).", g['pct'], c))
            prev = (e, c, g)
    return out


def cambios(dane):
    out = []
    for seq in MISMA_CORP:
        for (ea, ca), (eb, cb) in zip(seq, seq[1:]):
            fam_dpp = None
            # Uninominal contests change candidates (and family) every time: compare sides there, families and parties in lists.
            for por in (('lado',) if cb in ('alcalde', 'gobernador', 'presidente') else ('familia', 'partido')):
                a, b = shares(ea, ca, dane, por), shares(eb, cb, dane, por)
                if not a or not b: continue
                (sa, vota), (sb, votb) = a, b
                cand = []
                for k in set(sa) | set(sb):
                    if por != 'partido' and k == 'otros': continue
                    if por == 'partido' and re.match(r'COALICI', k, re.I): continue  # one-off coalitions: noise at party level
                    va, pa = sa.get(k, (0, 0)); vb, pb = sb.get(k, (0, 0))
                    dpp = (pb - pa) * 100
                    rel = (vb - va) / va if va else None
                    fuerte = abs(dpp) >= 10 or (rel is not None and abs(rel) >= 0.5 and max(va, vb) >= 2000 and max(pa, pb) >= 0.15)
                    if fuerte and max(va, vb) >= 300: cand.append((abs(dpp), k, va, pa, vb, pb, dpp))
                cand.sort(reverse=True)
                if por != 'partido': fam_dpp = cand[0][6] if cand else None
                elif cand and fam_dpp is not None and abs(cand[0][6] - fam_dpp) < 3: cand = []  # same move as the family (e.g. CD = derecha)
                for _, k, va, pa, vb, pb, dpp in cand[:1]:
                    lab = FAMILIAS[k][0] if por == 'familia' else f'la {k}' if por == 'lado' else k
                    sube = vb > va
                    verbo = f"aparece {lab} ({pb:.0%})" if not va and por == 'partido' else f"{lab} no se presenta (tenía {pa:.0%})" if not vb and por == 'partido' else f"{'crece' if sube else 'cae'} {lab} ({dpp:+.0f} pp)"
                    out.append(h(eb, 'crecimiento' if sube else 'caida', f"{anio(eb)} · {CORP[cb]}: {verbo}",
                                 f"{nombre(ea, ca)}: {miles(va)} votos ({pa:.0%}) → {nombre(eb, cb)}: {miles(vb)} votos ({pb:.0%}).", dpp / 100, cb))
            if a and b and vota and votb and abs(votb / vota - 1) >= 0.3:
                out.append(h(eb, 'crecimiento' if votb > vota else 'caida', f"{anio(eb)} · {CORP[cb]}: participación {'sube' if votb > vota else 'baja'} {votb / vota - 1:+.0%}",
                             f"Votantes: {miles(vota)} en {nombre(ea, ca)} → {miles(votb)} en {nombre(eb, cb)}.", votb / vota - 1, cb))
    return out


def serie(dane, concejo, asamblea):
    """Structured data for the horizontal timeline: main contests with the left-side share, mayors and governors
    by term, Concejo seats by family and own deputies."""
    con = []
    for e, c in SEQ + SEQ_GOB:
        g = ganador(e, c, dane)
        if not g: continue
        sh = shares(e, c, dane, 'lado')
        con.append({'f': ELEC[e]['fecha'], 'e': e, 'c': c, 'nom': nombre(e, c), 'g': g['quien'], 'p': corto(g['partido']), 'fam': g['familia'],
                    'lado': g['lado'], 'pct': round(g['pct'], 3),
                    **{k: (round(sh[0].get(lado, (0, 0))[1], 3) if sh else None) for k, lado in (('izq', 'izquierda'), ('cen', 'centro'), ('der', 'derecha'))}})
    pres = []  # top two of every presidential round, with votes
    for e in ('presidencia2018_1v', 'presidencia2018_2v', 'presidencia2022_1v', 'presidencia2022_2v', 'presidencia2026_1v', 'presidencia2026_2v'):
        d = mj(e, 'presidente'); r = d and d['mun'].get(dane)
        if not r: continue
        C = {x['k']: x for x in d['cands']}; val = validos(r) or 1
        top = sorted(((v, k) for k, v in r['v'].items() if k in C), reverse=True)[:2]
        pres.append({'f': ELEC[e]['fecha'], 'e': e, 'ronda': 2 if e.endswith('_2v') else 1, 'cands': [
            {'n': C[k]['n'].title(), 'p': corto(C[k]['p']), 'lado': lado(clasif(C[k]['p'], e, 'presidente', dane)[1]), 'v': v, 'pct': round(v / val, 3)} for v, k in top]})
    periodo = {'territoriales2019': (2020, 2023), 'territoriales2023': (2024, 2027)}
    mandato = lambda c: [{'desde': periodo[e][0], 'hasta': periodo[e][1], 'g': g['quien'], 'p': corto(g['partido']), 'fam': g['familia'], 'lado': g['lado'], 'pct': round(g['pct'], 3)}
                         for e in periodo for g in [ganador(e, c, dane)] if g]
    return {'contiendas': con, 'pres': pres, 'alcaldes': mandato('alcalde'), 'gobernacion': mandato('gobernador'), 'concejo': concejo.get(dane, []), 'asamblea': asamblea.get(dane, [])}


def electos_lista(e, corp, curules, circ, opos=None):
    """Elected candidates of a department-wide list contest: party seats by D'Hondt, then preferential order.
    opos = (name, party) of the governor runner-up, who takes one of the seats (Estatuto de la Oposición)."""
    f = CANON / f'{e}.parquet'
    base = f"from '{f.as_posix()}' where corporacion='{corp}' and circunscripcion='{circ}'"
    partidos = duckdb.sql(f"select partido_cod, any_value(partido_norm), sum(votos) {base} and partido_cod is not null group by 1").fetchall()
    blancos = duckdb.sql(f"select coalesce(sum(votos),0) {base} and candidato_nombre='VOTOS EN BLANCO'").fetchall()[0][0]
    sillas = dhondt({p: v for p, _, v in partidos}, curules - bool(opos), blancos)
    nom = {p: n for p, n, _ in partidos}
    cands = duckdb.sql(f"select partido_cod, candidato_cod, any_value(candidato_nombre), sum(votos) v {base} and es_persona group by 1,2").fetchall()
    por = defaultdict(list)
    for p, cc, n, v in cands: por[p].append((v, cc, n))
    electos = []
    for p, s in sillas.items():
        for v, cc, n in sorted(por[p], reverse=True)[:s]: electos.append({'partido': nom[p], 'pcod': p, 'ccod': cc, 'nombre': n.title(), 'votos': v})
    if not electos: return [], {}
    mun = duckdb.sql(f"select partido_cod, candidato_cod, dane_mun, sum(votos) {base} and es_persona group by 1,2,3").fetchall()
    vm = defaultdict(dict)
    for p, cc, d, v in mun: vm[(p, cc)][d] = v
    for x in electos: x['mun'] = vm[(x['pcod'], x['ccod'])]
    if opos:  # no list votes of their own: never "con base" in a municipio
        electos.append({'partido': opos[1], 'pcod': opos[1], 'ccod': '', 'nombre': opos[0] + ' (segundo a la Gobernación)', 'votos': 0, 'mun': {}})
        sillas[opos[1]] = sillas.get(opos[1], 0) + 1
    return electos, sillas


def base_en(x, dane, val_mun):
    mun = x['mun']
    if not mun: return False
    top = max(mun, key=mun.get)
    return top == dane or mun.get(dane, 0) / (val_mun.get(dane) or 1) >= 0.15


def val_por_mun(e, c):
    d = mj(e, c)
    return {k: validos(r) for k, r in d['mun'].items()} if d else {}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    codigos = json.loads((ROOT / 'app/public/geo/municipios_codigos.json').read_text(encoding='utf8'))
    hitos = defaultdict(list)
    concejo_fam, asamblea_propios = defaultdict(list), defaultdict(list)

    # Department-wide list contests: who is elected, and from where.
    for e, corp, cur, circ in [('congreso2022', 'camara', 17, 'territorial'), ('congreso2026', 'camara', 17, 'territorial'),
                               ('territoriales2019', 'asamblea', 26, 'departamental'), ('territoriales2023', 'asamblea', 26, 'departamental')]:
        electos, sillas = electos_lista(e, corp, cur, circ, segundo(e, 'gobernador') if corp == 'asamblea' else None)
        val = val_por_mun(e, corp)
        print(e, corp, 'curules', sum(sillas.values()), 'electos con nombre', len(electos), flush=True)
        for dane in codigos:
            propios = sorted((x for x in electos if base_en(x, dane, val)), key=lambda x: -x['mun'].get(dane, 0))
            lista = '; '.join(f"{x['nombre']} ({corto(x['partido'])}, {miles(x['mun'].get(dane, 0))} votos aquí)" for x in propios[:5]) +                 (f" y {len(propios) - 5} más" if len(propios) > 5 else '')
            if corp == 'asamblea':
                mas = max(electos, key=lambda x: x['mun'].get(dane, 0), default=None)
                txt = f"Con base aquí: {lista}." if propios else 'Ningún diputado electo tiene su base en el municipio.'
                if mas and mas['mun'].get(dane):
                    txt += f" Diputado electo más votado aquí: {mas['nombre']} ({corto(mas['partido'])}, {miles(mas['mun'][dane])} votos)."
                tit = (f"{anio(e)} · Asamblea: {propios[0]['nombre']} ({corto(propios[0]['partido'])}) con base aquí" if len(propios) == 1 else
                       f"{anio(e)} · Asamblea: {len(propios)} diputados con base aquí" if propios else f"{anio(e)} · Asamblea: sin diputado propio")
                hitos[dane].append(h(e, 'asamblea', tit, txt, c=corp))
                asamblea_propios[dane].append({'anio': int(anio(e)), 'propios': [f"{x['nombre']} ({corto(x['partido'])})" for x in propios]})
            elif propios:
                tit = (f"{anio(e)} · {CORP[corp]}: {propios[0]['nombre']} ({corto(propios[0]['partido'])}) elegido con base aquí" if len(propios) == 1
                       else f"{anio(e)} · {CORP[corp]}: {len(propios)} elegidos con base aquí")
                hitos[dane].append(h(e, 'electo_territorio', tit, lista + '.', c=corp))

    # Senate: only profiled actors marked as elected (the Senate is national; seats can't be computed from Antioquia data).
    actores = json.loads((DATA / 'actores.json').read_text(encoding='utf8'))
    toks = lambda s: set(norm(s).split()) - {'DE', 'DEL', 'LA', 'LOS'}
    senado = defaultdict(list)
    for a in actores:
        for el in a.get('electoral') or []:
            if not el.get('elegido') or el.get('corporacion') != 'SENADO': continue
            d = mj(el['eleccion'], 'senado')
            if not d: continue
            ta = toks(a['nombre'])
            k = next((c['k'] for c in d['cands'] if len(toks(c['n'])) >= 2 and toks(c['n']) <= ta), None)
            if not k: continue
            x = {'mun': {dn: r['v'].get(k, 0) for dn, r in d['mun'].items() if r['v'].get(k)}}
            val = val_por_mun(el['eleccion'], 'senado')
            for dane in codigos:
                if base_en(x, dane, val): senado[(dane, el['eleccion'])].append((x['mun'].get(dane, 0), a['nombre'], corto(a.get('partido'))))
    for (dane, e), xs in senado.items():
        xs.sort(reverse=True)
        tit = (f"{anio(e)} · Senado: {xs[0][1]} ({xs[0][2]}) elegido con base aquí" if len(xs) == 1 else f"{anio(e)} · Senado: {len(xs)} elegidos con base aquí")
        hitos[dane].append(h(e, 'electo_territorio', tit, ('; '.join(f"{n} ({p}, {miles(v)} votos aquí)" for v, n, p in xs) + '.'), c='senado'))

    # Concejo seats per party: size = smallest legal size >= longest list of 2019 or 2023; the mayor runner-up takes one seat.
    tam = defaultdict(int)
    for e in ('territoriales2019', 'territoriales2023'):
        for dane, n in duckdb.sql(f"""with c as (select dane_mun, partido_cod, count(distinct candidato_cod) n from '{(CANON / f'{e}.parquet').as_posix()}'
                                   where corporacion='concejo' and es_persona group by 1,2) select dane_mun, max(n) from c group by 1""").fetchall():
            tam[dane] = max(tam[dane], n)
    for e in ('territoriales2019', 'territoriales2023'):
        d = mj(e, 'concejo'); P = {p['k']: p['n'] for p in d['parts']}
        for dane, r in d['mun'].items():
            cur = tamano_concejo(tam.get(dane, 7))
            op = segundo(e, 'alcalde', dane)
            s = {P[k]: n for k, n in dhondt(r['p'], cur - bool(op), r.get('b') or 0).items()}
            if op: s[op[1]] = s.get(op[1], 0) + 1
            fam = defaultdict(int)
            for k, n in s.items(): fam[clasif(k, e, 'concejo', dane)[0]] += n
            concejo_fam[dane].append({'anio': int(anio(e)), 'curules': cur, 'fam': dict(fam)})
            s = {corto(k): n for k, n in s.items()}
            hitos[dane].append({**h(e, 'concejo', f"{anio(e)} · Concejo ({cur} curules): " + ', '.join(f"{k} {n}" for k, n in sorted(s.items(), key=lambda x: -x[1])),
                                     'Cifra repartidora (umbral del 50 % del cociente) sobre N-1 curules; la otra es del segundo a la Alcaldía'
                                     + (f" ({op[0]}, {corto(op[1])})" if op else '') + ', por el Estatuto de la Oposición. Curules inferidas de la lista '
                                     'más larga inscrita (Ley 1475, art. 28). Validación contra listas oficiales en research/09.', c='concejo'), '_s': s})
    for dane, hs in hitos.items():  # change in seats 2019 → 2023
        cj = [x for x in hs if x['tipo'] == 'concejo']
        if len(cj) == 2:
            a, b = cj[0]['_s'], cj[1]['_s']
            dif = {k: b.get(k, 0) - a.get(k, 0) for k in set(a) | set(b) if b.get(k, 0) != a.get(k, 0)}
            if dif: cj[1]['detalle'] = 'Frente a 2019: ' + ', '.join(f"{k} {v:+d}" for k, v in sorted(dif.items(), key=lambda x: -x[1])) + '. ' + cj[1]['detalle']
        for x in cj: x.pop('_s', None)

    # Press topics per year.
    medios = json.loads((DATA / 'medios.json').read_text(encoding='utf8'))
    temas = defaultdict(lambda: defaultdict(lambda: defaultdict(int))); ult = {}
    for it in medios['items']:
        if it.get('mun') and it.get('tema') and it['tema'] != 'otros' and it.get('f'):
            temas[it['mun']][it['f'][:4]][it['tema']] += 1
            ult[(it['mun'], it['f'][:4])] = max(ult.get((it['mun'], it['f'][:4]), ''), it['f'])
    for dane, por_anio in temas.items():
        for y, t in por_anio.items():
            top = sorted(t.items(), key=lambda x: -x[1])[:4]
            hitos[dane].append({'fecha': ult[(dane, y)], 'eleccion': '', 'tipo': 'tema', 'titulo': f"{y} · Prensa: " + ', '.join(f"{k} ({n})" for k, n in top),
                                'detalle': f"{sum(t.values())} notas clasificadas sobre el municipio.", 'fuente': 'Monitoreo de medios Argo (Google News RSS, GDELT)'})

    for dane in codigos:
        hs = hitos[dane] + resultados(dane) + giros(dane) + cambios(dane)
        hs.sort(key=lambda x: (x['fecha'], x['tipo']))
        (OUT / f'{dane}.json').write_text(json.dumps({'dane': dane, 'n': codigos[dane]['n'], 'hitos': hs, 'serie': serie(dane, concejo_fam, asamblea_propios)}, ensure_ascii=False, indent=0), encoding='utf8')
    cuenta = defaultdict(int)
    for dane in codigos:
        for x in json.loads((OUT / f'{dane}.json').read_text(encoding='utf8'))['hitos']: cuenta[x['tipo']] += 1
    print('municipios', len(codigos), dict(cuenta))


def test():
    # Classic example: 3 seats, threshold 50% of quota.
    assert dhondt({'A': 100, 'B': 80, 'C': 30}, 3) == {'A': 2, 'B': 1}
    assert dhondt({'A': 100, 'B': 80, 'C': 21}, 3, blancos=0) == {'A': 2, 'B': 1}  # C 21 < umbral 33.5
    assert dhondt({'A': 50, 'B': 49}, 2, blancos=100) == {'A': 2}                     # blank votes raise the quota: umbral 49.75 leaves B out
    assert dhondt({'A': 10, 'B': 9}, 2, blancos=100) == {'A': 1, 'B': 1}            # nobody passes the threshold: all lists compete
    assert tamano_concejo(21) == 21 and tamano_concejo(12) == 13 and tamano_concejo(10) == 11 and tamano_concejo(3) == 7
    assert lado(-0.5) == 'izquierda' and lado(0.8) == 'derecha' and lado(0) == 'centro' and lado(None) is None
    print('hitos OK')


if __name__ == '__main__':
    test() if '--test' in sys.argv else main()
