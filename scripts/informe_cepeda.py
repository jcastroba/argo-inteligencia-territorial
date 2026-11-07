"""Informe PDF: municipios de Antioquia donde Iván Cepeda ganó la 1ª vuelta 2026 o más que duplicó sus votos en 2ª,
con su historia electoral 2018-2026 y una lectura política para priorizar el trabajo territorial.

Reutiliza la clasificación, la cifra repartidora y los hitos de scripts/hitos.py (misma lógica que la app).
Uso: python -I scripts/informe_cepeda.py [--amva] [--fuentes <carpeta con Montserrat-*.ttf>]
     →  informes/Informe_Cepeda_Antioquia_2026.pdf, o con --amva los 10 municipios del Área Metropolitana del Valle de Aburrá,
        donde Cepeda perdió: lectura de territorio adverso (volumen, disputa, contención) → informes/Informe_Cepeda_AMVA_2026.pdf
"""
import importlib.util, io, json, re, sys
from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('hitos', ROOT / 'scripts/hitos.py')
H = importlib.util.module_from_spec(spec); sys.argv = sys.argv[:1] + [a for a in sys.argv[1:]]; spec.loader.exec_module(H)
mj, ganador, shares, clasif, validos, corto, miles = H.mj, H.ganador, H.shares, H.clasif, H.validos, H.corto, H.miles

AMVA = '--amva' in sys.argv
OUT = ROOT / ('informes/Informe_Cepeda_AMVA_2026.pdf' if AMVA else 'informes/Informe_Cepeda_Antioquia_2026.pdf')
COD = json.loads((ROOT / 'app/public/geo/municipios_codigos.json').read_text(encoding='utf8'))
GEO = json.loads((ROOT / 'app/public/geo/antioquia-municipios.json').read_text(encoding='utf8'))
NAVY, RED, SAND, CREAM, INK, MUTED = '#22427B', '#CE1F44', '#EBAA66', '#F9F3EA', '#1B1B1F', '#6B6B76'
PACTO, DER = '#CC79A7', '#56B4E9'  # app family colours: progresista / derecha
IZQ = re.compile(r'PACTO|COLOMBIA HUMANA', re.I)

# ---------- fonts ----------
fdir = Path(sys.argv[sys.argv.index('--fuentes') + 1]) if '--fuentes' in sys.argv else None
try:
    for w in ('Regular', 'SemiBold', 'Bold'):
        pdfmetrics.registerFont(TTFont(f'Mont-{w}', str(fdir / f'Montserrat-{w}.ttf')))
    F, FS, FB = 'Mont-Regular', 'Mont-SemiBold', 'Mont-Bold'
except Exception:
    F, FS, FB = 'Helvetica', 'Helvetica-Bold', 'Helvetica-Bold'

st = {
    'h1': ParagraphStyle('h1', fontName=FB, fontSize=17, leading=20, textColor=colors.HexColor(NAVY), spaceAfter=4),
    'h2': ParagraphStyle('h2', fontName=FB, fontSize=10.5, leading=13, textColor=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=3),
    'eyebrow': ParagraphStyle('eb', fontName=FB, fontSize=7.5, leading=10, textColor=colors.HexColor(RED), spaceAfter=2),
    'p': ParagraphStyle('p', fontName=F, fontSize=9, leading=12.5, textColor=colors.HexColor(INK), alignment=TA_LEFT),
    'small': ParagraphStyle('s', fontName=F, fontSize=7.5, leading=10, textColor=colors.HexColor(MUTED)),
    'cell': ParagraphStyle('c', fontName=F, fontSize=7, leading=8.6, textColor=colors.HexColor(INK)),
    'cellb': ParagraphStyle('cb', fontName=FS, fontSize=7, leading=8.6, textColor=colors.HexColor(INK)),
    'bullet': ParagraphStyle('b', fontName=F, fontSize=8, leading=10.6, leftIndent=10, bulletIndent=0, textColor=colors.HexColor(INK)),
}
P = lambda t, s='p': Paragraph(t, st[s])
pct = lambda x: '—' if x is None else f'{100 * x:.1f}%'.replace('.', ',')
num = lambda x: '—' if x is None else miles(int(round(x)))
pp = lambda x: '—' if x is None else f'{"+" if x > 0 else ""}{100 * x:.1f} pp'.replace('.', ',')


# ---------- data ----------
def izq_y_rival(e, dane):
    """Left candidate (Petro / Cepeda) and the strongest other candidate in the municipio."""
    d = mj(e, 'presidente'); r = d['mun'].get(dane)
    if not r: return None
    C = {c['k']: c for c in d['cands']}; val = validos(r) or 1
    cands = sorted(((v, C[k]) for k, v in r['v'].items() if k in C), key=lambda x: -x[0])
    izq = next(((v, c) for v, c in cands if IZQ.search(c['p'])), (0, None))
    riv = next(((v, c) for v, c in cands if not IZQ.search(c['p'])), (0, None))
    return {'izq': izq[0], 'izq_pct': izq[0] / val, 'izq_n': izq[1] and izq[1]['n'].title(),
            'riv': riv[0], 'riv_pct': riv[0] / val, 'riv_n': riv[1] and riv[1]['n'].title(), 'vot': r['vot'], 'pot': r.get('pot'), 'b': r.get('b', 0)}


def segundo(e, c, dane):
    d = mj(e, c); r = d and d['mun'].get(dane)
    if not r: return None
    C = {x['k']: x for x in d['cands']}
    vs = sorted(((v, k) for k, v in r['v'].items() if k != 'c0'), reverse=True)
    if len(vs) < 2: return None
    return {'quien': C[vs[1][1]]['n'].title(), 'partido': C[vs[1][1]]['p'], 'pct': vs[1][0] / (validos(r) or 1)}


def senador_top(e, dane):
    d = mj(e, 'senado'); r = d['mun'].get(dane); C = {x['k']: x for x in d['cands']}
    v, k = max((v, k) for k, v in r['v'].items() if k in C and not C[k]['n'].startswith(('LISTA', 'OTROS')))
    return f"{C[k]['n'].title()} ({corto(C[k]['p'])}, {num(v)})"


def progresismo(e, c, dane):
    s = shares(e, c, dane)
    return s and s[0].get('progresista', (0, 0))[1]


def hitos_de(dane):
    return json.loads((ROOT / f'app/public/data/hitos/{dane}.json').read_text(encoding='utf8'))['hitos']


def bancada(titulo):
    """'Concejo (17 curules): Liberal 3, Mais 2…' → (curules, curules izquierda y centroizquierda)."""
    m = re.search(r'\((\d+) curules\): (.*)', titulo)
    if not m: return None, None
    izq = sum(int(n) for nombre, n in re.findall(r'([^,]+?) (\d+)(?:,|$)', m.group(2)) if clasif(nombre.strip().upper())[0] in ('progresista', 'verde'))
    return int(m.group(1)), izq


def ficha(dane):
    p = {e: izq_y_rival(e, dane) for e in ('presidencia2018_1v', 'presidencia2018_2v', 'presidencia2022_1v', 'presidencia2022_2v', 'presidencia2026_1v', 'presidencia2026_2v')}
    hs = hitos_de(dane)
    conc = {a: next((x['titulo'] for x in hs if x['tipo'] == 'concejo' and x['fecha'].startswith(a)), '') for a in ('2019', '2023')}
    asam = {a: next((x for x in hs if x['tipo'] == 'asamblea' and x['fecha'].startswith(a)), None) for a in ('2019', '2023')}
    return {
        'dane': dane, 'n': COD[dane]['n'], 'c': COD[dane]['c'], 's': COD[dane]['s'], 'pres': p,
        'alc': {a: (ganador(f'territoriales{a}', 'alcalde', dane), segundo(f'territoriales{a}', 'alcalde', dane)) for a in ('2019', '2023')},
        'gob': {a: ganador(f'territoriales{a}', 'gobernador', dane) for a in ('2019', '2023')},
        'conc': {a: (ganador(f'territoriales{a}', 'concejo', dane), *bancada(conc[a])) for a in ('2019', '2023')},
        'asam': {a: (ganador(f'territoriales{a}', 'asamblea', dane), asam[a]) for a in ('2019', '2023')},
        'sen': {a: (ganador(f'congreso{a}', 'senado', dane), senador_top(f'congreso{a}', dane), progresismo(f'congreso{a}', 'senado', dane)) for a in ('2018', '2022', '2026')},
        'cam': {a: (ganador(f'congreso{a}', 'camara', dane), progresismo(f'congreso{a}', 'camara', dane)) for a in ('2018', '2022', '2026')},
        'hitos': [x for x in hs if x['tipo'] in ('giro', 'electo_territorio')],
    }


def seleccion():
    if AMVA: return sorted(d for d, x in COD.items() if x['s'].lower().startswith('valle')), []
    a, b = mj('presidencia2026_1v', 'presidente'), mj('presidencia2026_2v', 'presidente')
    kc = next(c['k'] for c in a['cands'] if 'CEPEDA' in c['n'])
    gano, dobla = [], []
    for d, r in a['mun'].items():
        top = max((k for k in r['v'] if k != 'c0'), key=lambda k: r['v'][k])
        v1, v2 = r['v'].get(kc, 0), b['mun'][d]['v'].get(next(c['k'] for c in b['cands'] if 'CEPEDA' in c['n']), 0)
        if top == kc: gano.append(d)
        elif v1 and v2 > 2 * v1: dobla.append(d)
    return gano, dobla


# ---------- reading: category, priority and recommendations ----------
PRIORIDADES = {
    'Mantener': (NAVY, 'Sostener la estructura y los liderazgos que ya funcionan; asegurar testigos y transporte el día de la elección y cuidar la base frente a la abstención.',
                 '55% o más en 2ª vuelta y sin retroceso fuerte frente a 2022'),
    'Atención': (RED, 'Plaza en riesgo: reforzar presencia, revisar alianzas locales y priorizar la movilización, porque el margen o la tendencia frente a 2022 no garantizan el resultado.',
                 'menos de 55% en 2ª vuelta o 5 pp o más por debajo de Petro 2022'),
    'Oportunidad': ('#2E7D4F', 'Voto nuevo de 2ª vuelta: identificar quién lo movilizó (liderazgos, alcaldía, iglesias, juntas) y convertirlo en estructura propia antes de 2027.',
                    'municipios donde los votos de Cepeda se duplicaron entre vueltas'),
} if not AMVA else {
    'Volumen': (NAVY, 'Aquí está el grueso de los votos: aunque se pierde, cada punto vale miles de votos para el total. Organizar por comunas y puestos donde ya se gana, asegurar testigos y movilizar a la abstención.',
                '50.000 votos o más para Cepeda en 2ª vuelta'),
    'Disputar': ('#2E7D4F', 'Territorio competible (35% o más): con trabajo de base y alianzas locales se puede acercar al 45%. Priorizar los puestos donde Cepeda ya gana o queda cerca.',
                 '35% o más en 2ª vuelta'),
    'Contener': (RED, 'Retroceso frente a Petro 2022: entender qué se perdió (clase media, seguridad, abstención propia) y frenar la erosión con mensaje y presencia dirigidos.',
                 '2 pp o más por debajo de Petro 2022'),
    'Crecer': (SAND, 'Minoría estable: crecer desde la base que ya existe, con liderazgos barriales y voto joven, antes de disputar el municipio completo.',
               'el resto'),
}
TOTAL_2V = None  # Cepeda's votes in Antioquia, 2nd round (set in main)


def puestos(e, dane):
    """Polling stations where the left candidate won, and the ones that gave him the most votes."""
    d = mj(e, 'presidente'); f = ROOT / f'app/public/data/elecciones/{e}/presidente/puestos/{dane}.json'
    if not d or not f.exists(): return None
    k = next(c['k'] for c in d['cands'] if IZQ.search(c['p']))
    pu = [(x['n'].title(), x['v'].get(k, 0), x['v'].get(k, 0) / (sum(x['v'].values()) + x.get('b', 0) or 1), max(x['v'], key=x['v'].get) == k)
          for x in json.loads(f.read_text(encoding='utf8'))['pue'] if x.get('v')]
    return {'n': len(pu), 'gana': sum(1 for x in pu if x[3]), 'top': sorted(pu, key=lambda x: -x[1])[:3]}


def comunas(e):
    d = mj(e, 'presidente'); f = ROOT / f'app/public/data/elecciones/{e}/presidente/comunas/05001.json'
    if not d or not f.exists(): return None
    k = next(c['k'] for c in d['cands'] if IZQ.search(c['p']))
    cs = [((x.get('n') or c).title(), x['v'].get(k, 0) / (sum(x['v'].values()) + x.get('b', 0) or 1)) for c, x in json.loads(f.read_text(encoding='utf8'))['com'].items() if x.get('v')]
    return sorted(cs, key=lambda x: -x[1])
def lectura(f, dobla):
    p1, p2, p22 = f['pres']['presidencia2026_1v'], f['pres']['presidencia2026_2v'], f['pres']['presidencia2022_2v']
    s2, d22 = p2['izq_pct'], p2['izq_pct'] - p22['izq_pct']
    abst = 1 - p2['vot'] / p2['pot'] if p2.get('pot') else None
    margen = p2['izq_pct'] - p2['riv_pct']
    if AMVA:
        cat = 'Competitivo' if s2 >= 0.35 else 'Minoría sólida' if s2 >= 0.25 else 'Adverso'
        prio = 'Volumen' if p2['izq'] >= 50000 else 'Disputar' if s2 >= 0.35 else 'Contener' if d22 <= -0.02 else 'Crecer'
    elif f['dane'] in dobla: cat = 'Crecimiento acelerado'
    elif s2 >= 0.60: cat = 'Bastión'
    elif s2 >= 0.50: cat = 'Ganado con margen estrecho'
    else: cat = 'Ganado en 1ª, perdido en 2ª'
    if AMVA: pass
    elif f['dane'] in dobla: prio = 'Oportunidad'
    elif s2 < 0.55 or d22 <= -0.05: prio = 'Atención'
    else: prio = 'Mantener'
    alc = f['alc']['2023'][0]
    alineado = alc and alc['lado'] == 'izquierda'
    banc = f['conc']['2023']
    pt = [f['sen'][a][2] for a in ('2018', '2022', '2026')]
    r = [f"Cepeda pasó de {pct(p1['izq_pct'])} en 1ª vuelta a {pct(s2)} en 2ª ({num(p1['izq'])} → {num(p2['izq'])} votos); "
         f"frente a Petro 2022 en 2ª vuelta ({pct(p22['izq_pct'])}) {'gana' if d22 >= 0 else 'pierde'} {pp(abs(d22)).lstrip('+')}."]
    r.append(f"Margen en 2ª vuelta sobre De la Espriella: {pp(margen)} ({'a favor' if margen > 0 else 'en contra'}).")
    if AMVA and TOTAL_2V:
        r.append(f"Peso: {num(p2['izq'])} votos, el {pct(p2['izq'] / TOTAL_2V)} de toda la votación de Cepeda en Antioquia en 2ª vuelta.")
        pu = puestos('presidencia2026_2v', f['dane'])
        if pu:
            r.append(f"Puestos de votación: Cepeda ganó {pu['gana']} de {pu['n']} en 2ª vuelta. Los que más votos le dieron: "
                     + '; '.join(f"{n} ({num(v)}, {pct(q)})" for n, v, q, _ in pu['top']) + '.')
        if f['dane'] == '05001' and (cs := comunas('presidencia2026_2v')):
            r.append('Comunas y corregimientos con más % para Cepeda: ' + ', '.join(f"{n} ({pct(q)})" for n, q in cs[:4])
                     + '; con menos: ' + ', '.join(f"{n} ({pct(q)})" for n, q in cs[-3:]) + '.')
    if abst is not None:
        r.append(f"Abstención en 2ª vuelta: {pct(abst)}; {num(p2['pot'] - p2['vot'])} personas habilitadas no votaron (reserva para movilizar).")
    if alc:
        r.append(f"Poder local: alcalde 2023 {alc['quien']} ({corto(alc['partido'])}, {H.FAMILIAS.get(alc['familia'], (alc['familia'],))[0]}). "
                 + ('Afín al proyecto progresista.' if alineado else 'No es aliado natural: el voto presidencial progresista no se traduce en poder local.'))
    if banc[1]:
        r.append(f"Concejo 2023: {banc[2]} de {banc[1]} curules para listas de izquierda o centroizquierda (estimación por cifra repartidora).")
    if all(x is not None for x in pt):
        r.append(f"Progresismo en Senado: {pct(pt[0])} (2018) → {pct(pt[1])} (2022) → {pct(pt[2])} (2026).")
    brecha = s2 - (pt[2] or 0)
    if pt[2] is not None and brecha >= 0.25:
        r.append(f"Brecha presidencial–Congreso: Cepeda {pct(s2)} vs progresismo en Senado 2026 {pct(pt[2])} ({pp(brecha)}). "
                 "Hay voto por el proyecto que no llega a las listas del Pacto: clave para Congreso y territoriales 2027.")
    a23 = f['asam']['2023'][1]
    if a23: r.append(f"Asamblea 2023: {a23['titulo'].split(': ', 1)[1]}.")
    if f['dane'] in dobla and p1['izq'] and p2['izq'] / p1['izq'] >= 4:
        r.append(f"Salto atípico (×{p2['izq'] / p1['izq']:.1f} entre vueltas): conviene verificar las actas E-14 antes de usarlo como tendencia.")
    rec = PRIORIDADES[prio][1]
    return {'brecha': brecha, 'cat': cat, 'prio': prio, 's2': s2, 'd22': d22, 'abst': abst, 'margen': margen, 'texto': r, 'rec': rec}


# ---------- charts ----------
def png(fig, w_cm):
    buf = io.BytesIO(); fig.savefig(buf, format='png', dpi=200, bbox_inches='tight', transparent=True); plt.close(fig); buf.seek(0)
    img = Image(buf); r = img.imageHeight / img.imageWidth; img.drawWidth = w_cm * cm; img.drawHeight = w_cm * cm * r
    return img


def mapa(sel, valor):
    fig, ax = plt.subplots(figsize=(5.2, 5.6))
    cmap = matplotlib.colormaps['RdPu']
    lo, hi = (min(valor.values()) - 0.05, max(valor.values())) if AMVA else (0.4, 0.9)
    for ft in GEO['features']:
        g = ft['geometry']; code = ft['properties']['code']
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        col = cmap(0.25 + 0.75 * min(1, max(0, (valor[code] - lo) / (hi - lo)))) if code in sel else '#ECE7DE'
        for poly in polys:
            ax.add_patch(MplPolygon(poly[0], closed=True, facecolor=col, edgecolor='white', linewidth=0.4))
        if code in sel:
            xs = [x for x, _ in polys[0][0]]; ys = [y for _, y in polys[0][0]]
            ax.text(sum(xs) / len(xs), sum(ys) / len(ys), COD[code]['c'], fontsize=5.5, ha='center', va='center', color=INK, fontweight='bold')
    ax.autoscale(); ax.set_aspect('equal'); ax.axis('off')
    if AMVA:  # zoom to the selected municipios
        pts = [pt for ft in GEO['features'] if ft['properties']['code'] in sel
               for poly in (ft['geometry']['coordinates'] if ft['geometry']['type'] == 'MultiPolygon' else [ft['geometry']['coordinates']]) for pt in poly[0]]
        xs, ys = [a for a, _ in pts], [b for _, b in pts]
        ax.set_xlim(min(xs) - 0.05, max(xs) + 0.05); ax.set_ylim(min(ys) - 0.05, max(ys) + 0.05)
    return png(fig, 9.5)


def barras(filas):
    fig, ax = plt.subplots(figsize=(7.2, 0.28 * len(filas) + 0.8))
    y = range(len(filas))
    ax.barh(y, [f['pres']['presidencia2026_2v']['izq_pct'] * 100 for f in filas], color=PACTO, height=0.55, label='Cepeda 2ª vuelta 2026')
    ax.scatter([f['pres']['presidencia2026_1v']['izq_pct'] * 100 for f in filas], y, color=NAVY, s=14, zorder=3, label='Cepeda 1ª vuelta 2026')
    ax.scatter([f['pres']['presidencia2022_2v']['izq_pct'] * 100 for f in filas], y, color=SAND, marker='D', s=14, zorder=3, label='Petro 2ª vuelta 2022')
    ax.axvline(50, color=MUTED, lw=0.6, ls='--')
    ax.set_yticks(list(y)); ax.set_yticklabels([f['n'] for f in filas], fontsize=7); ax.invert_yaxis()
    ax.set_xlim(0, 100); ax.tick_params(axis='x', labelsize=7); ax.set_xlabel('% de votos válidos', fontsize=7)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    ax.legend(fontsize=6.5, frameon=False, loc='lower right')
    return png(fig, 17)


# ---------- tables ----------
def tabla(data, widths, head=True, zebra=True):
    t = Table([[c if not isinstance(c, str) else Paragraph(c, st['cellb' if (head and i == 0) else 'cell']) for c in row] for i, row in enumerate(data)],
              colWidths=[w * cm for w in widths], repeatRows=1 if head else 0)
    s = [('VALIGN', (0, 0), (-1, -1), 'TOP'), ('TOPPADDING', (0, 0), (-1, -1), 1.6), ('BOTTOMPADDING', (0, 0), (-1, -1), 1.6),
         ('LINEBELOW', (0, 0), (-1, -1), 0.3, colors.HexColor('#DDD6CA'))]
    if head: s += [('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(CREAM)), ('LINEBELOW', (0, 0), (-1, 0), 0.8, colors.HexColor(NAVY))]
    t.setStyle(TableStyle(s)); return t


def g(x, extra=''):
    if not x: return '—'
    partido = corto(x['partido'])
    return f"{x['quien']} " + (f"<font color='{MUTED}'>({partido})</font> " if partido.lower() != x['quien'].lower() else '') + pct(x['pct'])


def pagina_municipio(f, L):
    out = []
    color = PRIORIDADES[L['prio']][0]
    out.append(P(f"{f['s'].upper()} · {f['c']} · DANE {f['dane']}", 'eyebrow'))
    out.append(P(f"{f['n']}", 'h1'))
    kp = [[P(f"<font color='{MUTED}' size=7>Categoría</font><br/><b>{L['cat']}</b>"), P(f"<font color='{MUTED}' size=7>Prioridad</font><br/><font color='{color}'><b>{L['prio']}</b></font>"),
           P(f"<font color='{MUTED}' size=7>Cepeda 2ª vuelta</font><br/><b>{pct(L['s2'])}</b>"), P(f"<font color='{MUTED}' size=7>vs Petro 2022</font><br/><b>{pp(L['d22'])}</b>"),
           P(f"<font color='{MUTED}' size=7>Abstención 2ª</font><br/><b>{pct(L['abst'])}</b>")]]
    k = Table(kp, colWidths=[4.6 * cm, 2.9 * cm, 3.2 * cm, 3.2 * cm, 3.2 * cm])
    k.setStyle(TableStyle([('BOX', (0, 0), (-1, -1), 0.6, colors.HexColor('#DDD6CA')), ('INNERGRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#DDD6CA')),
                           ('BACKGROUND', (0, 0), (-1, -1), colors.white), ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3)]))
    out += [k, Spacer(1, 2)]

    out.append(P('Presidencia: candidato progresista frente al principal rival', 'h2'))
    rows = [['Elección', 'Candidato progresista', 'Votos', '%', 'Principal rival', 'Votos', '%', 'Votantes']]  # noqa
    for e, nom in (('presidencia2018_1v', '2018 · 1ª'), ('presidencia2018_2v', '2018 · 2ª'), ('presidencia2022_1v', '2022 · 1ª'),
                   ('presidencia2022_2v', '2022 · 2ª'), ('presidencia2026_1v', '2026 · 1ª'), ('presidencia2026_2v', '2026 · 2ª')):
        x = f['pres'][e]
        rows.append([nom, x['izq_n'] or '—', num(x['izq']), f"<b>{pct(x['izq_pct'])}</b>", x['riv_n'] or '—', num(x['riv']), pct(x['riv_pct']), num(x['vot'])])
    out.append(tabla(rows, [1.7, 3.6, 1.5, 1.3, 3.8, 1.5, 1.3, 1.7]))

    out.append(P('Poder local y regional', 'h2'))
    rows = [['', '2019', '2023']]
    rows.append(['Alcaldía (ganador · 2.º)', *[f"{g(f['alc'][a][0])}<br/><font color='{MUTED}'>2.º: {g(f['alc'][a][1])}</font>" for a in ('2019', '2023')]])
    rows.append(['Gobernación (más votado aquí)', *[g(f['gob'][a]) for a in ('2019', '2023')]])
    rows.append(['Concejo (lista más votada · curules de izquierda/centroizq.)',
                 *[f"{g(f['conc'][a][0])}<br/><font color='{MUTED}'>{f['conc'][a][2] if f['conc'][a][1] else '—'} de {f['conc'][a][1] or '—'} curules</font>" for a in ('2019', '2023')]])
    rows.append(['Asamblea (lista más votada · diputado propio)',
                 *[f"{g(f['asam'][a][0])}<br/><font color='{MUTED}'>{(f['asam'][a][1] or {}).get('titulo', '—').split(': ', 1)[-1]}</font>" for a in ('2019', '2023')]])
    out.append(tabla(rows, [4.2, 6.6, 6.6]))

    out.append(P('Congreso', 'h2'))
    rows = [['', '2018', '2022', '2026']]
    rows.append(['Senado: lista más votada', *[g(f['sen'][a][0]) for a in ('2018', '2022', '2026')]])
    rows.append(['Senado: candidato más votado', *[f['sen'][a][1] for a in ('2018', '2022', '2026')]])
    rows.append(['Senado: % progresismo', *[pct(f['sen'][a][2]) for a in ('2018', '2022', '2026')]])
    rows.append(['Cámara: lista más votada', *[g(f['cam'][a][0]) for a in ('2018', '2022', '2026')]])
    rows.append(['Cámara: % progresismo', *[pct(f['cam'][a][1]) for a in ('2018', '2022', '2026')]])
    out.append(tabla(rows, [3.7, 4.55, 4.55, 4.55]))

    out.append(P('Lectura política', 'h2'))
    out += [Paragraph(t, st['bullet'], bulletText='•') for t in L['texto']]
    hi = [x['titulo'] for x in f['hitos']][:5]
    if hi: out.append(Paragraph('Hitos: ' + ' · '.join(hi), st['small']))
    rec = Table([[P(f"<b>Recomendación.</b> {L['rec']}")]], colWidths=[17.4 * cm])
    rec.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), colors.HexColor(CREAM)), ('LINEBEFORE', (0, 0), (0, -1), 2.5, colors.HexColor(color)),
                             ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 6), ('LEFTPADDING', (0, 0), (-1, -1), 8)]))
    out += [Spacer(1, 6), rec, PageBreak()]
    return out


def pie(c, doc):
    c.saveState()
    c.setFont(F, 7); c.setFillColor(colors.HexColor(MUTED))
    c.drawString(1.8 * cm, 1.1 * cm, 'Argo · Inteligencia territorial · Fuente: Registraduría Nacional (escrutinios 2018-2026); cálculos propios.')
    c.drawRightString(letter[0] - 1.8 * cm, 1.1 * cm, f'{doc.page}')
    c.setFillColor(colors.HexColor(RED)); c.rect(1.8 * cm, letter[1] - 1.2 * cm, 1.2 * cm, 0.12 * cm, stroke=0, fill=1)
    c.restoreState()


def main():
    global TOTAL_2V
    gano, dobla = seleccion()
    a1, a2 = mj('presidencia2026_1v', 'presidente'), mj('presidencia2026_2v', 'presidente')
    tot = lambda d, e: sum(izq_y_rival(e, m)['izq'] for m in d['mun'])
    ant1, ant2 = tot(a1, 'presidencia2026_1v'), tot(a2, 'presidencia2026_2v')
    TOTAL_2V = ant2
    fichas = [ficha(d) for d in gano + dobla]
    lect = {f['dane']: lectura(f, dobla) for f in fichas}
    fichas.sort(key=(lambda f: -f['pres']['presidencia2026_2v']['izq']) if AMVA else (lambda f: (f['dane'] in dobla, -lect[f['dane']]['s2'])))
    sel2 = sum(f['pres']['presidencia2026_2v']['izq'] for f in fichas)
    reserva = sum((f['pres']['presidencia2026_2v']['pot'] or 0) - f['pres']['presidencia2026_2v']['vot'] for f in fichas)
    por = {k: [f for f in fichas if lect[f['dane']]['prio'] == k] for k in PRIORIDADES}
    retro = [f for f in sorted(fichas, key=lambda f: lect[f['dane']]['d22']) if lect[f['dane']]['d22'] < (-0.01 if AMVA else 0)]  # AMVA: ±1 pp counts as level
    brechas = [f for f in fichas if lect[f['dane']]['brecha'] >= 0.25]

    story = []
    # Cover + executive summary
    story.append(Spacer(1, 1.2 * cm))
    story.append(P('INFORME TERRITORIAL · ELECCIONES PRESIDENCIALES 2026', 'eyebrow'))
    story.append(P('Valle de Aburrá: dónde disputar el voto de Iván Cepeda' if AMVA else 'Antioquia: dónde está la fuerza de Iván Cepeda y dónde crece', 'h1'))
    story.append(P(f"Preparado para Gustavo Petro y el Pacto Histórico · {date.today().strftime('%d/%m/%Y')} · Argo, inteligencia territorial", 'small'))
    story.append(Spacer(1, 10))
    story.append(P('Resumen ejecutivo', 'h2'))
    sel1 = sum(f['pres']['presidencia2026_1v']['izq'] for f in fichas)
    rango = sorted(fichas, key=lambda f: lect[f['dane']]['s2'])
    bul = [
        f"En el Área Metropolitana del Valle de Aburrá Cepeda obtuvo <b>{num(sel1)}</b> votos en 1ª vuelta y <b>{num(sel2)}</b> en 2ª: el <b>{pct(sel2 / ant2)}</b> de toda su votación en Antioquia ({num(ant2)}).",
        f"Perdió en los {len(fichas)} municipios: en 2ª vuelta va de {pct(lect[rango[0]['dane']]['s2'])} en {rango[0]['n']} a {pct(lect[rango[-1]['dane']]['s2'])} en {rango[-1]['n']}. "
        f"Medellín sola le dio {num(fichas[0]['pres']['presidencia2026_2v']['izq'])} votos.",
        f"<b>{num(reserva)}</b> personas habilitadas no votaron en 2ª vuelta en el AMVA: la mayor reserva de votos del departamento.",
        *[f"<b>{k}</b> ({len(v)}): {', '.join(f['n'] for f in v) or '—'}. {PRIORIDADES[k][2][0].upper() + PRIORIDADES[k][2][1:]}." for k, v in por.items()],
        (f"Retroceden frente a Petro 2022 (2ª vuelta): " + ', '.join(f"{f['n']} ({pp(lect[f['dane']]['d22'])})" for f in retro) + f". En los otros {len(fichas) - len(retro)} se mantiene (±1 pp) o mejora frente a Petro."
         if retro else "Cepeda supera a Petro 2022 (2ª vuelta) en todos los municipios del AMVA."),
        "En la ciudad el voto progresista se concentra en comunas y puestos concretos: cada ficha nombra los puestos donde Cepeda ganó y los que más votos le dieron, que son el punto de partida para organizar.",
    ] if AMVA else [
        f"En Antioquia, Cepeda obtuvo <b>{num(ant1)}</b> votos en 1ª vuelta y <b>{num(ant2)}</b> en 2ª (+{num(ant2 - ant1)}).",
        f"Ganó la 1ª vuelta en <b>{len(gano)}</b> municipios, concentrados en Urabá, Bajo Cauca y Nordeste; en otros <b>{len(dobla)}</b> más que duplicó sus votos en 2ª vuelta.",
        f"Estos {len(fichas)} municipios aportaron <b>{num(sel2)}</b> votos en 2ª vuelta ({pct(sel2 / ant2)} de su votación en el departamento) y tienen <b>{num(reserva)}</b> habilitados que no votaron.",
        f"<b>Mantener</b> ({len(por['Mantener'])}): {', '.join(f['n'] for f in por['Mantener']) or '—'}.",
        f"<b>Atención</b> ({len(por['Atención'])}): {', '.join(f['n'] for f in por['Atención']) or '—'}. Margen estrecho o retroceso frente a Petro 2022.",
        f"<b>Oportunidad</b> ({len(por['Oportunidad'])}): {', '.join(f['n'] for f in por['Oportunidad']) or '—'}. Voto nuevo de 2ª vuelta para convertir en estructura.",
        (f"Retroceden frente a Petro 2022 (2ª vuelta): " + ', '.join(f"{f['n']} ({pp(lect[f['dane']]['d22'])})" for f in retro) + f". En los otros {len(fichas) - len(retro)} municipios Cepeda supera a Petro 2022."
         if retro else "Cepeda supera a Petro 2022 (2ª vuelta) en todos los municipios del informe."),
        f"<b>Brecha con el Congreso</b>: en {len(brechas)} de {len(fichas)} municipios el % de Cepeda en 2ª vuelta supera en 25 pp o más al del progresismo en Senado 2026. "
        "El voto por el proyecto no se está transformando en votos a las listas: es la principal tarea para el Congreso y las territoriales de 2027.",
    ]
    story += [Paragraph(b, st['bullet'], bulletText='•') for b in bul]
    story.append(Spacer(1, 8))
    story.append(Table([[mapa({f['dane'] for f in fichas}, {f['dane']: lect[f['dane']]['s2'] for f in fichas}),
                         P("<b>Mapa.</b> Municipios del informe, coloreados por el % de Cepeda en 2ª vuelta (más oscuro = más alto). "
                           f"En gris, {'los municipios vecinos' if AMVA else 'el resto de Antioquia'}. Las etiquetas son los códigos de 3 letras de Argo.<br/><br/>"
                           "<b>Cómo leer las prioridades.</b><br/>" + '<br/>'.join(f"• <b>{k}</b>: {v[2]}." for k, v in PRIORIDADES.items()), 'small')]],
                       colWidths=[10 * cm, 7.4 * cm], style=[('VALIGN', (0, 0), (-1, -1), 'MIDDLE')]))
    story.append(PageBreak())

    # Comparative table + chart
    story.append(P('VISTA DE CONJUNTO', 'eyebrow'))
    story.append(P(f'Los {len(fichas)} municipios frente a frente', 'h1'))
    rows = [['Municipio', 'Subregión', '1ª 2026', '2ª 2026', 'Petro 2ª 22', 'Δ 2022', 'Margen', 'Abst.', 'Senado PH 26', 'Alcalde 2023', 'Prioridad']]
    for f in fichas:
        L = lect[f['dane']]; alc = f['alc']['2023'][0]
        rows.append([f"<b>{f['n']}</b>", f['s'], pct(f['pres']['presidencia2026_1v']['izq_pct']), f"<b>{pct(L['s2'])}</b>",
                     pct(f['pres']['presidencia2022_2v']['izq_pct']), pp(L['d22']), pp(L['margen']), pct(L['abst']), pct(f['sen']['2026'][2]),
                     corto(alc['partido']) if alc else '—', L['prio']])
    story.append(tabla(rows, [2.2, 1.6, 1.3, 1.3, 1.45, 1.4, 1.5, 1.2, 1.5, 2.3, 1.65]))
    story.append(Spacer(1, 8))
    story.append(barras(fichas))
    story.append(P('Barras: % de Cepeda en 2ª vuelta. Puntos: 1ª vuelta 2026 y Petro en 2ª vuelta 2022. Línea punteada: 50%.', 'small'))
    story.append(PageBreak())

    for f in fichas: story += pagina_municipio(f, lect[f['dane']])

    story.append(P('NOTAS DE MÉTODO', 'eyebrow'))
    story.append(P('Fuentes, cálculos y límites', 'h1'))
    notas = [
        'Resultados: escrutinios de la Registraduría Nacional, consolidados por Argo a nivel de municipio (presidencia 2018 a nivel municipal; demás elecciones desde mesa). Porcentajes sobre votos válidos (candidatos + voto en blanco).',
        ('Selección: los 10 municipios del Área Metropolitana del Valle de Aburrá (Medellín, Bello, Itagüí, Envigado, Sabaneta, La Estrella, Caldas, Copacabana, Girardota y Barbosa). '
         'Puestos y comunas: resultados por puesto de votación y por comuna de la 2ª vuelta.') if AMVA else
        'Selección: municipios donde Cepeda fue el más votado en la 1ª vuelta del 31 de mayo de 2026, más aquellos donde sus votos de 2ª vuelta (21 de junio) superaron el doble de los de 1ª.',
        'Clasificación ideológica de partidos y coaliciones: puntajes académicos (CHES-LA, PREPPS, V-Party) y avales verificados por municipio (research/05 y research/07 del proyecto). "Izquierda/centroizquierda" en concejos agrupa las familias progresista y verde.',
        'Curules de concejo: estimación propia por cifra repartidora con umbral del 50% del cociente; el número de curules se infiere del tamaño de lista inscrita. No reemplaza la declaratoria oficial.',
        'Asamblea: un diputado tiene "base" en el municipio si es su municipio con más votos o si obtuvo allí 15% o más de los válidos.',
        'Las recomendaciones son orientaciones derivadas de los datos (margen, tendencia frente a 2022, abstención y poder local); deben contrastarse con el conocimiento de los equipos en territorio.',
    ]
    story += [Paragraph(n, st['bullet'], bulletText='•') for n in notas]

    OUT.parent.mkdir(exist_ok=True)
    doc = SimpleDocTemplate(str(OUT), pagesize=letter, leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.6 * cm, bottomMargin=1.7 * cm,
                            title='Valle de Aburrá: el voto de Iván Cepeda (2026)' if AMVA else 'Antioquia: fuerza y crecimiento de Iván Cepeda (2026)', author='Argo · Inteligencia territorial')
    doc.build(story, onFirstPage=pie, onLaterPages=pie)
    print(OUT, len(fichas), 'municipios', {k: len(v) for k, v in por.items()})


if __name__ == '__main__':
    main()
