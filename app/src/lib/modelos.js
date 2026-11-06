// Pure electoral models. Checked by modelos.test.mjs (node src/lib/modelos.test.mjs).

// Scenario: alliance transfers first, then swing in percentage points, then turnout change.
export function aplicar(fam, { swing = {}, alianzas = [], turnout = 0 } = {}) {
  const v = { ...fam }
  for (const { de, a, tasa } of alianzas) { const m = (v[de] || 0) * tasa; v[de] -= m; v[a] = (v[a] || 0) + m }
  const tot = Object.values(v).reduce((s, x) => s + x, 0)
  if (!tot) return v
  const share = Object.fromEntries(Object.entries(v).map(([f, x]) => [f, Math.max(0, x / tot + (swing[f] || 0) / 100)]))
  const s = Object.values(share).reduce((a, b) => a + b, 0) || 1
  const newTot = tot * (1 + turnout / 100)
  return Object.fromEntries(Object.entries(share).map(([f, x]) => [f, (x / s) * newTot]))
}

// Cifra repartidora (D'Hondt) with threshold = umbralFrac × quota (50% for asambleas/concejos).
export function dhondt(votos, curules, umbralFrac = 0.5) {
  const total = Object.values(votos).reduce((a, b) => a + b, 0)
  const umbral = (total / curules) * umbralFrac
  const q = []
  for (const [k, v] of Object.entries(votos)) if (v >= umbral) for (let d = 1; d <= curules; d++) q.push([v / d, k])
  q.sort((a, b) => b[0] - a[0])
  const out = {}
  for (const [, k] of q.slice(0, curules)) out[k] = (out[k] || 0) + 1
  return out
}

function buckets(r, top) {
  const out = {}; let otros = 0
  for (const [k, v] of Object.entries(r?.v || {})) top.has(k) ? (out[k] = v) : (otros += v)
  out._otros = otros; out._bn = (r?.b || 0) + (r?.nu || 0) + (r?.nm || 0)
  return out
}

// ponytail: assumes voters mix proportionally inside each unit (municipio or puesto).
// Finer units give better estimates; upgrade path is ecological inference (nslphom / ei.MD.bayes), see research/01.
export function estimarFlujos(unitsA, unitsB, topA, topB) {
  const F = {}
  for (const u of Object.keys(unitsA)) {
    if (!unitsB[u]) continue
    const a = buckets(unitsA[u], topA), b = buckets(unitsB[u], topB)
    const TB = Object.values(b).reduce((s, x) => s + x, 0)
    if (!TB) continue
    for (const [i, vi] of Object.entries(a)) for (const [j, vj] of Object.entries(b)) {
      const f = vi * (vj / TB)
      if (f > 0) F[`${i}|${j}`] = (F[`${i}|${j}`] || 0) + f
    }
  }
  return F
}
