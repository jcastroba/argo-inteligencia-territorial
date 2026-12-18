"""Merge data/out/vida_digital/lote*.json into data/actores/*.json (field vida_digital; redes filled from official accounts).

Match: actor_id, then cédula, then normalized name. Unmatched people are reported, never dropped silently.
Usage: python -I scripts/vida_digital.py   (then python -I scripts/build_actores.py)
"""
import json, re, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACT = ROOT / 'data/actores'
REDES = ('x', 'instagram', 'facebook', 'tiktok', 'youtube', 'threads', 'bluesky', 'web')


def norm(s):
    s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().upper()
    return re.sub(r'\s+', ' ', re.sub(r'[^A-Z ]', ' ', s)).strip()


def main():
    files = {f.stem: f for f in ACT.glob('*.json')}
    idx = {}
    for f in files.values():
        a = json.loads(f.read_text(encoding='utf-8'))
        if a.get('cedula'): idx[a['cedula']] = f
        idx[norm(a.get('nombre'))] = f
    hechos, sin = 0, []
    for lote in sorted((ROOT / 'data/out/vida_digital').glob('lote*.json')):
        for p in json.loads(lote.read_text(encoding='utf-8')):
            f = files.get(p.get('actor_id') or '') or idx.get(p.get('cedula') or '-') or idx.get(norm(p.get('nombre')))
            if not f:
                sin.append(p.get('nombre')); continue
            a = json.loads(f.read_text(encoding='utf-8'))
            cuentas = [c for c in p.get('cuentas', []) if c.get('red') in REDES and (c.get('url') or c.get('usuario'))]
            for c in cuentas:  # free third-party X mirrors: kept, but flagged (not X's official API)
                if re.search(r'vxtwitter|fxtwitter|nitter', str(c.get('fuente_cifra', '')), re.I): c['cifra_no_oficial'] = True
            a['vida_digital'] = {'cuentas': cuentas, 'actividad': p.get('actividad', []),
                                 'publicaciones_destacadas': p.get('publicaciones_destacadas', []), 'nota': p.get('nota', '')}
            redes = a.get('redes') or {}
            for c in cuentas:
                if c.get('verificada') == 'oficial' and not redes.get(c['red']):
                    redes[c['red']] = c.get('url') or c['usuario']
            a['redes'] = redes
            f.write_text(json.dumps(a, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            hechos += 1
    print(f'vida digital: {hechos} perfiles; sin perfil: {len(sin)} {sin[:10]}')


if __name__ == '__main__':
    main()
