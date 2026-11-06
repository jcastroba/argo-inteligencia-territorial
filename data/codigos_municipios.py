"""Genera codigos de 3 letras, unicos, para los 125 municipios de Antioquia.
Regla: palabras significativas (sin EL/LA/LOS/LAS/DE/DEL).
  1 palabra  -> 3 primeras letras (MED, BEL, ENV)
  2 palabras -> inicial + 2 primeras de la segunda (PBE Puerto Berrio, CVI Carmen de Viboral)
  3+         -> iniciales (SFA Santa Fe de Antioquia, SPM San Pedro de los Milagros)
Colisiones: gana el municipio con mas potencial electoral; el otro toma la siguiente
combinacion (inicial fija + consonantes posteriores)."""
import csv, json, sys, unicodedata, itertools
from collections import Counter, defaultdict

BASE = sys.argv[1]  # carpeta "Proyectos 2026"
OUT = sys.argv[2]
STOP = {"EL", "LA", "LOS", "LAS", "DE", "DEL"}
VOW = set("AEIOU")

def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper()

def candidates(name):
    w = [x for x in norm(name).replace("-", " ").split() if x not in STOP]
    if len(w) >= 3:
        yield w[0][0] + w[1][0] + w[2][0]
    if len(w) >= 2:
        a, b = w[0], w[1]
        yield a[0] + b[:2]
        for c in b[2:]:
            yield a[0] + b[0] + c
        yield a[:2] + b[0]
    s = "".join(w)
    yield s[:3]
    rest = s[1:]
    combos = itertools.combinations(range(len(rest)), 2)
    # consonantes primero, luego cualquiera
    for pick in (lambda i, j: rest[i] not in VOW and rest[j] not in VOW, lambda i, j: True):
        for i, j in itertools.combinations(range(len(rest)), 2):
            if pick(i, j):
                yield s[0] + rest[i] + rest[j]

def main():
    reg = json.load(open(f"{BASE}/DashboardAnAGain/public/data/reg-to-divipola.json"))
    geo = {f["properties"]["code"]: f["properties"] for f in json.load(
        open(f"{BASE}/DashboardAnAGain/public/data/antioquia-municipios.json", encoding="utf-8"))["features"]}
    names, pot = defaultdict(Counter), Counter()
    for r in csv.DictReader(open(f"{BASE}/GeoCamara/Datos/divipole_2026_antioquia.csv", encoding="utf-8")):
        dane = reg.get("01-" + r["cod2"])
        if not dane:  # 008 La Primavera, 011 Bojaya: puestos especiales fuera de Antioquia
            continue
        names[dane][r["municipio"]] += 1
        pot[dane] += int(r["total"].replace(".", ""))
    taken, rows = {"SAN"}, []  # SAN se confunde con el prefijo San X
    for dane in sorted(names, key=lambda d: -pot[d]):
        code = next(c for c in candidates(geo[dane]["name"]) if c not in taken)
        taken.add(code)
        rows.append({"dane": dane, "cod_registraduria": next(k for k, v in reg.items() if v == dane),
                     "municipio": names[dane].most_common(1)[0][0], "nombre_dane": geo[dane]["name"],
                     "subregion": geo[dane]["subregion"], "codigo": code, "potencial_2026": pot[dane]})
    rows.sort(key=lambda r: r["dane"])
    assert len(rows) == 125 and len({r["codigo"] for r in rows}) == 125
    assert all(len(r["codigo"]) == 3 and r["codigo"].isalpha() for r in rows)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    for r in rows:
        print(r["codigo"], r["nombre_dane"], r["subregion"], sep="\t")

if __name__ == "__main__":
    main()
