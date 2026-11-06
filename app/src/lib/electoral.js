import * as d3 from 'd3'
import { FAMILIAS, familiaDe, scoreDe } from './familias.js'

// Aggregate a list of territory rows {vot,b,nu,nm,pot,v,p} into one.
export function sumar(rows) {
  const t = { vot: 0, b: 0, nu: 0, nm: 0, pot: 0, v: {}, p: {} }
  let potOk = true
  for (const r of rows) {
    if (!r) continue
    t.vot += r.vot || 0; t.b += r.b || 0; t.nu += r.nu || 0; t.nm += r.nm || 0
    if (r.pot) t.pot += r.pot; else potOk = false
    for (const [k, n] of Object.entries(r.v || {})) t.v[k] = (t.v[k] || 0) + n
    for (const [k, n] of Object.entries(r.p || {})) t.p[k] = (t.p[k] || 0) + n
  }
  if (!potOk) t.pot = null
  return t
}

// c0 = "OTROS" bucket from the ETL: counted in totals, never ranked as a winner.
export const ranking = obj => Object.entries(obj || {}).filter(([k]) => k !== 'c0').sort((a, b) => b[1] - a[1])

// Index cands/parts by key for O(1) lookups.
export function indices(data) {
  const C = Object.fromEntries((data?.cands || []).map(c => [c.k, c]))
  const P = Object.fromEntries((data?.parts || []).map(p => [p.k, p]))
  return { C, P }
}

// Votes counted for shares: candidates + blank (Colombian "votos válidos").
export const validos = r => (r ? Object.values(r.v || {}).reduce((a, b) => a + b, 0) + (r.b || 0) : 0)

// A cand/part entry may carry its own per-municipio classification (coaliciones and grupos por firmas,
// injected by scripts/aplicar_clasificacion.py from research/07); it wins over the party-label rules.
export const famEntrada = e => (FAMILIAS[e?.fam] && e.fam) || familiaDe(e?.p ?? e?.n ?? '')
export const scEntrada = e => typeof e?.sc === 'number' ? e.sc : scoreDe(e?.p ?? e?.n ?? '')

// Votes per family for one territory row: party totals when present (plurinominal), else candidates.
export function porFamilia(r, idx) {
  const out = Object.fromEntries(Object.keys(FAMILIAS).map(f => [f, 0]))
  const src = Object.keys(r?.p || {}).length ? Object.entries(r.p).map(([k, v]) => [idx.P[k], v]) : Object.entries(r?.v || {}).map(([k, v]) => [idx.C[k], v])
  for (const [e, v] of src) { const f = famEntrada(e); out[f] = (out[f] || 0) + v }
  return out
}

// Progressive (-1) ↔ conservative (+1) balance from party votes (or candidate parties).
export function eje(r, { C, P }) {
  let s = 0, n = 0
  const src = Object.keys(r?.p || {}).length ? Object.entries(r.p).map(([k, v]) => [P[k], v]) : Object.entries(r?.v || {}).map(([k, v]) => [C[k], v])
  let tot = 0
  for (const [entrada, v] of src) {
    tot += v
    const sc = entrada ? scEntrada(entrada) : null
    if (sc == null) continue
    s += sc * v; n += v
  }
  // Only report a balance when most votes went to parties with a known position.
  return n && n >= 0.6 * tot ? s / n : null
}

const DIV = ['#B2182B', '#EF8A62', '#FDDBC7', '#F7F7F7', '#D1E5F0', '#67A9CF', '#2166AC']
const SEQ = ['#EEF1F7', '#C9D3E6', '#93A7CC', '#5B78AE', '#22427B', '#132849']
export const escalaEje = d3.scaleQuantize().domain([-0.8, 0.8]).range(DIV)
export const escalaSeq = max => d3.scaleQuantize().domain([0, max || 1]).range(SEQ)
export { DIV, SEQ }

// Fill colour for a territory row under a given metric.
export function colorDe(r, metrica, idx, maxSeq) {
  if (!r || !r.vot) return 'var(--surface-2)'
  if (metrica === 'ganador') {
    const [k] = ranking(r.v)[0] || []
    return k ? FAMILIAS[famEntrada(idx.C[k])].hex : 'var(--surface-2)'
  }
  if (metrica === 'partido') {
    const [k] = ranking(r.p)[0] || []
    return k ? FAMILIAS[famEntrada(idx.P[k])].hex : colorDe(r, 'ganador', idx)
  }
  if (metrica === 'eje') { const e = eje(r, idx); return e == null ? 'var(--surface-2)' : escalaEje(e) }
  if (metrica === 'participacion') return r.pot ? escalaSeq(maxSeq)(r.vot / r.pot) : 'var(--surface-2)'
  if (metrica.startsWith('cand:')) { const k = metrica.slice(5); return escalaSeq(maxSeq)((r.v?.[k] || 0) / (validos(r) || 1)) }
  return 'var(--surface-2)'
}

export function valorMetrica(r, metrica) {
  if (!r?.vot) return 0
  if (metrica === 'participacion') return r.pot ? r.vot / r.pot : 0
  if (metrica.startsWith('cand:')) return (r.v?.[metrica.slice(5)] || 0) / (validos(r) || 1)
  return 0
}

// Labels from research/05_metodologia_ideologica.md.
export const etiquetaEje = e => e <= -0.4 ? 'fuerte progresista' : e < -0.15 ? 'progresista' : e <= 0.15 ? 'centro / mixto' : e < 0.4 ? 'conservador' : 'fuerte conservador'
