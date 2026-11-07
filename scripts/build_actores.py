"""Merge data/actores/*.json into app/public/data/actores.json and red.json.

Usage: python -I scripts/build_actores.py
Invalid JSON files are reported and skipped, never silently dropped.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "actores"
OUT = ROOT / "app" / "public" / "data"


def slug(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


# Placeholder values from source data (Cuentas Claras "NO APLICA" = bonos, rifas, eventos), never real actors.
PLACEHOLDER = re.compile(r"(no aplica|n/?a|na|sin informacion|sin dato|ningun[oa]?|anonimo|desconocid[oa]|otros?|varios|\?|[\d\W_]*)")
SIN_ID = "Sin identificar (bonos, rifas o eventos)"


def es_placeholder(s):
    return bool(PLACEHOLDER.fullmatch(unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().strip().lower()))


EMPRESA = re.compile(r"\bS\.?\s?A\.?S?\b|LTDA|\bS\.?\s?EN\s?C|CONSTRUCTORA|FUNDACI|CORPORACI|BANCO", re.I)


def load():
    actores, errores = [], []
    for f in sorted(SRC.glob("*.json")):
        try:
            a = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:  # report, keep going
            errores.append(f"{f.name}: {e}")
            continue
        a.setdefault("id", f.stem)
        for d in a.get("financiacion", []):  # readable in the profile; kept out of the network below
            if es_placeholder(d.get("donante")):
                d["donante"] = SIN_ID
        actores.append(a)
    return actores, errores


CANON = [  # first match wins; specific before generic
    (r"NUEVO LIBERALISMO", "Nuevo Liberalismo"), (r"CENTRO DEMOCR", "Centro Democrático"),
    (r"PACTO HIST", "Pacto Histórico"), (r"CONSERVADOR", "Partido Conservador"), (r"LIBERAL", "Partido Liberal"),
    (r"PARTIDO DE LA U\b|UNI.N POR LA GENTE", "Partido de la U"), (r"CAMBIO RADICAL", "Cambio Radical"),
    (r"ALIANZA VERDE", "Alianza Verde"), (r"CREEMOS", "Creemos"), (r"SALVACI.N NACIONAL|DEFENSORES DE LA PATRIA", "Salvación Nacional"),
    (r"DIGNIDAD", "Dignidad y Compromiso"), (r"AHORA COLOMBIA", "Ahora Colombia"), (r"PR1MERO C.RDOBA", "Pr1mero Córdoba"),
]


def partido_canon(p):
    up = unicodedata.normalize("NFKD", p).encode("ascii", "ignore").decode().upper()
    for pat, name in CANON:
        if re.search(pat, up):
            return name
    return re.sub(r"\s*\(.*?\)", "", p).split(" / ")[0].strip()


def build_graph(actores):
    nodes, edges = {}, []
    ids = {a["id"] for a in actores}
    by_name = {slug(a.get("nombre", "")): a["id"] for a in actores}

    is_slug = lambda s: bool(re.fullmatch(r"[a-z0-9-]+", s or ""))

    def node(nid, label, tipo, **extra):
        # Relations sometimes cite another actor by slug: show a readable name, and upgrade it if a real name appears later.
        if nid not in nodes:
            nodes[nid] = {"id": nid, "label": label.replace("-", " ").title() if is_slug(label) else label,
                          "tipo": tipo, "_slug": is_slug(label), **extra}
        elif nodes[nid]["_slug"] and not is_slug(label):
            nodes[nid].update(label=label, _slug=False)
        return nid

    NO_PARTIDO = re.compile(r"no indicado|sin aval|sin partido|^origen|por definir", re.I)

    def edge(a, b, rel, **extra):
        edges.append({"id": f"e{len(edges)}", "source": a, "target": b, "rel": rel, **extra})

    for a in actores:
        pid = node(a["id"], a.get("nombre", a["id"]), "persona", partido=a.get("partido", ""),
                   electo=any(e.get("elegido") for e in a.get("electoral", [])),
                   votos=max([e.get("votos") or 0 for e in a.get("electoral", [])] or [0]))
        if a.get("partido") and not NO_PARTIDO.search(a["partido"]):
            pc = partido_canon(a["partido"])
            edge(pid, node("partido:" + slug(pc), pc, "partido", partido=pc), "militancia")
        for r in a.get("relaciones", []):
            con = r.get("con") or ""
            if es_placeholder(con):
                continue
            target = con if con in ids else by_name.get(slug(con))
            tipo = r.get("tipo_entidad", "persona")
            if tipo == "partido":
                con = partido_canon(con)
                target = None
            if not target:
                target = node(f"{tipo}:{slug(con)}", con, tipo)
            edge(pid, target, r.get("relacion", "otro"), detalle=r.get("detalle", ""),
                 confianza=r.get("confianza", "prensa"), fuentes=r.get("fuentes", []))
        for c in a.get("contratos", []):
            ent = node("entidad:" + slug(c.get("entidad", "")), c.get("entidad", "?"), "entidad")
            if re.search(r"es el actor|actor es el contratista", c.get("vinculo", "")):
                emp = pid  # contract signed by the actor as a natural person (matched by cédula): same node
            elif es_placeholder(c.get("contratista")) and not c.get("nit_contratista"):
                continue
            else:
                emp = node("empresa:" + slug(c.get("nit_contratista") or c.get("contratista", "")), c.get("contratista", "?"), "empresa")
            edge(ent, emp, "contrato", valor=c.get("valor") or 0, detalle=c.get("objeto", "")[:160],
                 confianza="verificado", fuentes=[{"url": c.get("url", ""), "medio": c.get("fuente", "SECOP")}])
            if emp != pid:
                edge(pid, emp, "vinculo_contrato", detalle=c.get("vinculo", ""), confianza="inferido",
                     fuentes=[{"url": c.get("url", ""), "medio": c.get("fuente", "SECOP")}])
        for d in a.get("financiacion", []):
            nombre = d.get("donante", "")
            if nombre == SIN_ID or es_placeholder(nombre):
                continue
            tipo = "empresa" if d.get("tipo") == "empresa" or EMPRESA.search(nombre) else "persona"
            don = pid if slug(nombre) == slug(a.get("nombre", "")) else node(f"{tipo}:{slug(nombre)}", nombre, tipo)
            ti = d.get("tipo_ingreso", "")
            edge(don, pid, "financiacion", valor=d.get("valor") or 0, confianza="verificado",
                 detalle="Crédito bancario" if re.search(r"BANCO", nombre, re.I) and ti in ("NO APLICA", "Crédito") else ("" if es_placeholder(ti) else ti),
                 fuentes=[{"url": d.get("url", ""), "medio": "Cuentas Claras"}])
    # Drop self-loops and duplicate (source, target, rel) edges.
    seen, uniq = set(), []
    for e in edges:
        k = (e["source"], e["target"], e["rel"])
        if e["source"] != e["target"] and k not in seen:
            seen.add(k)
            uniq.append(e)
    return [{k: v for k, v in n.items() if k != "_slug"} for n in nodes.values()], uniq


def main():
    actores, errores = load()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "actores.json").write_text(json.dumps(actores, ensure_ascii=False), encoding="utf-8")
    nodes, edges = build_graph(actores)
    assert not [n["id"] for n in nodes if es_placeholder(n["label"])], "placeholder node in red.json"
    (OUT / "red.json").write_text(json.dumps({"nodes": nodes, "edges": edges}, ensure_ascii=False), encoding="utf-8")
    print(f"actores={len(actores)} nodos={len(nodes)} aristas={len(edges)} errores={len(errores)}")
    for e in errores:
        print("  ERROR", e, file=sys.stderr)


if __name__ == "__main__":
    main()
