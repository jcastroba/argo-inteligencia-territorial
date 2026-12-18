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
    (r"DIGNIDAD", "Dignidad y Compromiso"), (r"ALIANZA POR COLOMBIA", "Alianza por Colombia"), (r"FRENTE AMPLIO", "Frente Amplio Unitario"),
    (r"ALTERNATIVO IND.GENA|\bMAIS\b", "MAIS"), (r"AUTORIDADES IND.GENAS|\bAICO\b", "AICO"), (r"CR-LAU-MSN-OXI", "Coalición CR-La U-MSN-Oxígeno"),
    (r"DEFENSORES DE LA PATRIA", "Defensores de la Patria"), (r"\bMIRA\b", "MIRA"), (r"COMUNES", "Comunes"), (r"AHORA COLOMBIA", "Ahora Colombia"), (r"PR1MERO C.RDOBA", "Pr1mero Córdoba"),
]


PARTICULAS = {"de", "del", "la", "las", "los", "y", "e", "en", "por", "para", "con", "al", "el"}
SIGLAS = {"MAIS", "AICO", "ALMA", "ASI", "MIRA", "CR", "LAU", "MSN", "OXI", "PH", "CD", "U", "ADA", "PRE", "CITREP", "JAL", "UNGRD", "SAS", "ESP", "EPM", "DNP", "II", "III", "SA"}


def legible(s):
    """Re-case ALL-CAPS labels (Registraduría, SECOP): particles lower case, acronyms upper case. Others untouched."""
    if not s or s != s.upper() or not re.search(r"[A-ZÁÉÍÓÚÑ]{3}", s):
        return s
    out = []
    for i, w in enumerate(re.split(r"(\s+|-|/)", s)):
        bare = re.sub(r"[.,()]", "", w)
        out.append(w if not w.strip() or w in "-/" else bare.upper() == bare and bare in SIGLAS and w
                   or (w.lower() if i and w.lower() in PARTICULAS else w[:1] + w[1:].lower() if not w[:1].isalpha() else w.capitalize()))
    return "".join(out)


def partido_canon(p):
    up = unicodedata.normalize("NFKD", p).encode("ascii", "ignore").decode().upper()
    for pat, name in CANON:
        if re.search(pat, up):
            return name
    return legible(re.sub(r"\s*\(.*?\)", "", p).split(" / ")[0].strip())


def build_graph(actores):
    por_cedula = {a["cedula"]: a["id"] for a in actores if a.get("cedula")}
    nodes, edges = {}, []
    ids = {a["id"] for a in actores}
    by_name = {slug(n): a["id"] for a in actores for n in [a.get("nombre", ""), *a.get("alias", [])]}  # alias: 'Federico Gutiérrez' -> federico-gutierrez-zuluaga

    is_slug = lambda s: bool(re.fullmatch(r"[a-z0-9-]+", s or ""))

    def node(nid, label, tipo, **extra):
        # Relations sometimes cite another actor by slug: show a readable name, and upgrade it if a real name appears later.
        if nid not in nodes:
            nodes[nid] = {"id": nid, "label": label.replace("-", " ").title() if is_slug(label) else legible(label),
                          "tipo": tipo, "_slug": is_slug(label), **extra}
        elif nodes[nid]["_slug"] and not is_slug(label):
            nodes[nid].update(label=label, _slug=False)
        return nid

    NO_PARTIDO = re.compile(r"no indicado|sin aval|sin partido|^origen|por definir", re.I)

    def quien(doc, nombre, tipo):
        """Identity is the document (cédula/NIT); the name is only a fallback when no document is known."""
        doc = re.sub(r"\D", "", str(doc or ""))
        if doc in por_cedula:
            return por_cedula[doc]
        if not doc:
            hit = by_name.get(slug(nombre))
            if hit and tipo == "persona":
                return hit
        return node(f"{tipo}:{doc or slug(nombre)}", nombre or "?", tipo)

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
            tipo = r.get("tipo_entidad", "persona")
            if tipo == "partido":
                con = partido_canon(con)
                target = node(f"partido:{slug(con)}", con, "partido", partido=con)
            else:
                target = con if con in ids else quien(r.get("cedula") or r.get("documento"), con, tipo)
            edge(pid, target, r.get("relacion", "otro"), detalle=r.get("detalle", ""),
                 confianza=r.get("confianza", "prensa"), fuentes=r.get("fuentes", []))
        for t in a.get("timeline", []):  # public posts held: person -> entity
            if t.get("entidad") and not es_placeholder(t["entidad"]):
                edge(pid, node("entidad:" + slug(t["entidad"]), t["entidad"], "entidad"), "cargo",
                     detalle=f"{t.get('cargo', '')} ({t.get('desde') or '?'}–{t.get('hasta') or 'hoy'})", confianza="verificado" if t.get("fuentes") else "prensa",
                     fuentes=t.get("fuentes", []))
        for c in a.get("contratos", []):
            ent = node("entidad:" + slug(c.get("entidad", "")), c.get("entidad", "?"), "entidad")
            if re.search(r"es el actor|actor es el contratista", c.get("vinculo", "")):
                emp = pid  # contract signed by the actor as a natural person (matched by cédula): same node
            elif es_placeholder(c.get("contratista")) and not c.get("nit_contratista"):
                continue
            else:
                emp = quien(c.get("nit_contratista"), c.get("contratista", "?"), "empresa")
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
            propio = (d.get("documento") and d["documento"] == a.get("cedula")) or (not d.get("documento") and slug(nombre) == slug(a.get("nombre", "")))
            don = pid if propio else quien(d.get("documento"), nombre, tipo)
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


def sin_cedulas(o, ced):
    """Public copy without actors' cédulas: they are public (PEP) but used only internally (Ley 1581 de 2012)."""
    if isinstance(o, dict):
        return {k: ("" if k == "nit_contratista" and v in ced else sin_cedulas(v, ced)) for k, v in o.items() if k != "cedula"}
    if isinstance(o, list):
        return [sin_cedulas(v, ced) for v in o]
    if isinstance(o, str) and not o.startswith("http") and re.search(r"\(?\b(doc|documento|c\.?c\.?|cédula|NIT)\.?\s*(n[oº°.]*\s*)?\d[\d.]{5,}\)?", o, re.I):
        # any person's document written in visible text (donors, contractors): drop it, keep the sentence
        o = re.sub(r"\s*\(?\b(doc|documento|c\.?c\.?|cédula)\.?\s*(n[oº°.]*\s*)?\d[\d.]{5,}\)?", "", o, flags=re.I)
    if isinstance(o, str) and any(c in o for c in ced):
        if o.startswith("http"):
            return o  # links may carry the document so they open the right record (SECOP, Cuentas Claras)
        return re.sub(r"\b\d{5,10}\b", lambda m: "[documento reservado]" if m.group() in ced else m.group(), o)
    return o


def main():
    actores, errores = load()
    OUT.mkdir(parents=True, exist_ok=True)
    import datetime
    (OUT / "meta.json").write_text(json.dumps({"corte": datetime.date.today().isoformat()}), encoding="utf-8")  # shown as 'Corte de datos'
    # Cédulas stay in data/actores for matching, never in the public app (Ley 1581 de 2012).
    ced = {a["cedula"] for a in actores if a.get("cedula")}
    (OUT / "actores.json").write_text(json.dumps(sin_cedulas(actores, ced), ensure_ascii=False), encoding="utf-8")
    nodes, edges = build_graph(actores)
    nodes, edges = sin_cedulas(nodes, ced), sin_cedulas(edges, ced)
    assert not [n["id"] for n in nodes if es_placeholder(n["label"])], "placeholder node in red.json"
    (OUT / "red.json").write_text(json.dumps({"nodes": nodes, "edges": edges}, ensure_ascii=False), encoding="utf-8")
    print(f"actores={len(actores)} nodos={len(nodes)} aristas={len(edges)} errores={len(errores)}")
    for e in errores:
        print("  ERROR", e, file=sys.stderr)


if __name__ == "__main__":
    main()
