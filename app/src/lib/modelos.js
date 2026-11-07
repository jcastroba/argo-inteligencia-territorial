// Pure electoral models. Checked by modelos.test.mjs (node src/lib/modelos.test.mjs). Validation: research/09.

// Scenario: alliance transfers first, then swing in percentage points, then turnout change.
// A swing of +s moves that family exactly s points (unless clipped at 0); the families without a slider of their own
// give or take the opposite in proportion to their share, so the sliders mean what they say.
export function aplicar(fam, { swing = {}, alianzas = [], turnout = 0 } = {}) {
  const v = { ...fam }
  // Rates are shares of the family's own base votes, so several alliances from one family can never give away more than it had.
  for (const { de, a, tasa } of alianzas) { const m = Math.min(v[de] || 0, (fam[de] || 0) * Math.min(1, Math.max(0, tasa))); v[de] -= m; v[a] = (v[a] || 0) + m }
  const tot = Object.values(v).reduce((s, x) => s + x, 0)
  if (!tot) return v
  const sh = Object.fromEntries(Object.entries(v).map(([f, x]) => [f, x / tot]))
  const libres = Object.keys(sh).filter(f => !swing[f])
  const neto = Object.keys(sh).reduce((s, f) => s + (swing[f] || 0) / 100, 0)
  const resto = libres.reduce((s, f) => s + sh[f], 0)
  for (const f of Object.keys(sh)) sh[f] = Math.max(0, swing[f] ? sh[f] + swing[f] / 100 : resto ? sh[f] - neto * sh[f] / resto : sh[f])
  const s = Object.values(sh).reduce((a, b) => a + b, 0) || 1
  const newTot = tot * (1 + turnout / 100)
  return Object.fromEntries(Object.entries(sh).map(([f, x]) => [f, (x / s) * newTot]))
}

// Cifra repartidora (D'Hondt, Art. 263 C.P.) with threshold = umbralFrac × quota (50% for Cámara, asambleas, concejos);
// quota = valid votes (lists + blancos) / seats. If no list passes, every list competes.
export function dhondt(votos, curules, umbralFrac = 0.5, blancos = 0) {
  if (curules <= 0) return {}
  const total = Object.values(votos).reduce((a, b) => a + b, 0) + blancos
  const umbral = (total / curules) * umbralFrac
  let lista = Object.entries(votos).filter(([, v]) => v >= umbral)
  if (!lista.length) lista = Object.entries(votos)
  const q = []
  for (const [k, v] of lista) for (let d = 1; d <= curules; d++) q.push([v / d, k])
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

// Common units with both sides as count vectors over fixed category lists; B is rescaled to A's total
// (ponytail: turnout change is spread evenly; adding abstention as a category needs potencial electoral per puesto).
function pares(unitsA, unitsB, topA, topB) {
  const I = [...topA, '_otros', '_bn'], J = [...topB, '_otros', '_bn'], out = []
  let totA = 0, comunA = 0
  for (const u of Object.keys(unitsA)) {
    const a = buckets(unitsA[u], topA), ta = I.reduce((s, i) => s + (a[i] || 0), 0)
    totA += ta
    if (!unitsB[u] || !ta) continue
    const b = buckets(unitsB[u], topB), tb = J.reduce((s, j) => s + (b[j] || 0), 0)
    if (!tb) continue
    comunA += ta
    out.push({ a: I.map(i => a[i] || 0), b: J.map(j => (b[j] || 0) * ta / tb), n: ta })
  }
  return { I, J, U: out, cobertura: totA ? comunA / totA : 0 }
}

// Baseline: voters mix proportionally inside each unit (independence). Known naive ceiling; kept for comparison.
export function estimarFlujos(unitsA, unitsB, topA, topB) {
  const { I, J, U } = pares(unitsA, unitsB, topA, topB), F = {}
  for (const { a, b, n } of U) I.forEach((i, x) => J.forEach((j, y) => {
    const f = a[x] * b[y] / n
    if (f > 0) F[`${i}|${j}`] = (F[`${i}|${j}`] || 0) + f
  }))
  return F
}

// Ecological inference for R×C tables (research/09):
// 1) one global transfer matrix β (rows on the simplex) by maximum likelihood with EM: each unit's B votes are a
//    multinomial with probabilities a_u·β (the multinomial / Goodman model with the logical bounds built in);
// 2) per-unit tables seeded with a_ui·β_ij and fitted to both unit margins by IPF, then summed;
// 3) Duncan–Davis bounds per cell and unit, summed: the range any method consistent with the data must fall in.
// ponytail: β is constant across units (no covariates); a hierarchical Bayes RxC (ei.MD.bayes) relaxes that.
export function inferenciaEcologica(unitsA, unitsB, topA, topB, { iter = 300 } = {}) {
  const { I, J, U, cobertura } = pares(unitsA, unitsB, topA, topB)
  const R = I.length, C = J.length
  const TA = I.map((_, x) => U.reduce((s, u) => s + u.a[x], 0)), TB = J.map((_, y) => U.reduce((s, u) => s + u.b[y], 0))
  const T = TB.reduce((s, x) => s + x, 0) || 1
  let beta = I.map(() => TB.map(x => x / T)) // start = independence
  for (let it = 0; it < iter; it++) {
    const num = I.map(() => new Array(C).fill(0))
    for (const { a, b, n } of U) {
      const yh = J.map((_, y) => a.reduce((s, ax, x) => s + ax * beta[x][y], 0))
      for (let x = 0; x < R; x++) if (a[x]) for (let y = 0; y < C; y++) if (yh[y]) num[x][y] += a[x] * beta[x][y] * b[y] / yh[y]
    }
    beta = num.map((row, x) => { const s = row.reduce((p, q) => p + q, 0); return s ? row.map(v => v / s) : beta[x] })
  }
  const F = {}, lo = {}, hi = {}
  let err = 0
  for (const { a, b, n } of U) {
    let t = a.map((ax, x) => beta[x].map(bxy => ax * (bxy + 1e-3))) // small floor: a β of 0 must not make the margins unreachable
    for (let k = 0, dev = 1; k < 2000 && dev > 1e-7 * n; k++) { // IPF to both margins of the unit, until rows match too
      for (let y = 0; y < C; y++) { const s = t.reduce((p, row) => p + row[y], 0); for (let x = 0; x < R; x++) t[x][y] *= s ? b[y] / s : 0 }
      dev = 0
      t = t.map((row, x) => { const s = row.reduce((p, q) => p + q, 0); dev += Math.abs(s - a[x]); return row.map(v => (s ? v * (a[x] / s) : 0)) })
    }
    for (let y = 0; y < C; y++) err += Math.abs(a.reduce((s, ax, x) => s + ax * beta[x][y], 0) - b[y])
    for (let x = 0; x < R; x++) for (let y = 0; y < C; y++) {
      const k = `${I[x]}|${J[y]}`
      F[k] = (F[k] || 0) + t[x][y]
      lo[k] = (lo[k] || 0) + Math.max(0, a[x] + b[y] - n)
      hi[k] = (hi[k] || 0) + Math.min(a[x], b[y])
    }
  }
  for (const k of Object.keys(F)) if (F[k] < 0.5) delete F[k]
  const cotas = Object.fromEntries(Object.keys(lo).map(k => [k, [lo[k], hi[k]]]))
  // Share of B votes the global β fails to place in each unit (0 = homogeneous transfers, high = β varies by place).
  return { F, beta: Object.fromEntries(I.map((i, x) => [i, Object.fromEntries(J.map((j, y) => [j, beta[x][y]]))])), cotas, TA: Object.fromEntries(I.map((i, x) => [i, TA[x]])),
    cobertura, unidades: U.length, desajuste: err / 2 / T }
}

// Backtest of the uniform swing: predict each unit's family shares in B from A plus the overall change, and measure
// the error (mean absolute error in points per family-unit, and share of units whose winning family is right).
export function backtestSwing(famA, famB) {
  const units = Object.keys(famA).filter(u => famB[u])
  const sh = o => { const t = Object.values(o).reduce((a, b) => a + b, 0) || 1; return Object.fromEntries(Object.entries(o).map(([k, v]) => [k, v / t])) }
  const tot = us => us.reduce((o, u) => { for (const [k, v] of Object.entries(u)) o[k] = (o[k] || 0) + v; return o }, {})
  const gA = sh(tot(units.map(u => famA[u]))), gB = sh(tot(units.map(u => famB[u])))
  const fams = [...new Set([...Object.keys(gA), ...Object.keys(gB)])].filter(f => (gA[f] || 0) + (gB[f] || 0) > 0)
  const swing = Object.fromEntries(fams.map(f => [f, ((gB[f] || 0) - (gA[f] || 0)) * 100]))
  const top = o => Object.entries(o).sort((a, b) => b[1] - a[1])[0]?.[0]
  let e = 0, n = 0, aciertos = 0, e0 = 0
  for (const u of units) {
    const p = sh(aplicar(famA[u], { swing })), r = sh(famB[u]), q = sh(famA[u])
    for (const f of fams) if (q[f] || r[f]) { e += Math.abs((p[f] || 0) - (r[f] || 0)); e0 += Math.abs((q[f] || 0) - (r[f] || 0)); n++ }
    if (top(p) === top(r)) aciertos++
  }
  return { mae: n ? (e / n) * 100 : 0, maeSinSwing: n ? (e0 / n) * 100 : 0, aciertoGanador: units.length ? aciertos / units.length : 0, unidades: units.length, swing }
}
