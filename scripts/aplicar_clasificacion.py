"""Inject the per-municipio classification of coaliciones / grupos por firmas (data/out/clasificacion_firmas.csv,
research/07) into the app's election files, since slogans like "UNIDOS POR EL CAMBIO" repeat across municipios with
different endorsers and can't be a regex rule.

Uninominal (alcalde, gobernador): the candidate entry gets {sc, fam}. Lists (concejo, asamblea): the party entry gets
them only when every row for that label agrees. The app prefers these over ideologia.json (src/lib/electoral.js).
Run after the ETL (etl/run_all.py calls it): python -I scripts/aplicar_clasificacion.py
"""
import csv, json, re, unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ELEC = ROOT / 'app/public/data/elecciones'
norm = lambda s: re.sub(r'[^A-Z0-9]+', ' ', ''.join(c for c in unicodedata.normalize('NFD', s or '') if unicodedata.category(c) != 'Mn').upper()).strip()


def main():
    filas = [r for r in csv.DictReader(open(ROOT / 'data/out/clasificacion_firmas.csv', encoding='utf8')) if r['score'].strip()]
    por_archivo = defaultdict(list)
    for r in filas: por_archivo[(r['eleccion'], r['corp'])].append(r)
    n = 0
    for (e, corp), rows in por_archivo.items():
        f = ELEC / e / corp / 'municipios.json'
        if not f.exists(): continue
        d = json.loads(f.read_text(encoding='utf8'))
        if corp in ('alcalde', 'gobernador'):
            for c in d['cands']:
                # candidate names are truncated to 30 chars in the files, so compare prefixes
                hit = [r for r in rows if norm(r['partido']) == norm(c['p']) and norm(r['candidato']).startswith(norm(c['n'])[:25])]
                if len(hit) == 1: c['sc'], c['fam'] = round(float(hit[0]['score']), 3), hit[0]['familia']; n += 1
        else:
            por_label = defaultdict(set)
            for r in rows: por_label[norm(r['partido'])].add((round(float(r['score']), 3), r['familia']))
            for p in d['parts']:
                v = por_label.get(norm(p['n']))
                if v and len(v) == 1: (p['sc'], p['fam']), = v; n += 1
        f.write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
    print(f'clasificaciones aplicadas: {n} de {len(filas)} filas con score')


if __name__ == '__main__':
    main()
