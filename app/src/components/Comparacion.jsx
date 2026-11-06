import { useMemo } from 'react'
import { useJSON, useElecciones, fmt, pct } from '../lib/data.js'
import { FAMILIAS, familiaDe } from '../lib/familias.js'
import { sumar, indices, validos, ranking, porFamilia } from '../lib/electoral.js'

const titulo = s => String(s || '').toLowerCase().replace(/(^|\s)\S/g, m => m.toUpperCase())
const sinTildes = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '')
const STOP = new Set(['PARTIDO', 'POLITICO', 'COLOMBIANO', 'MOVIMIENTO', 'DE', 'LA', 'EL', 'LOS', 'Y'])
// Same party across years despite label changes ("PARTIDO CONSERVADOR" ~ "PARTIDO CONSERVADOR COLOMBIANO").
const llave = s => sinTildes(String(s || '')).toUpperCase().replace(/[^A-Z0-9 ]/g, ' ').split(/\s+/).filter(w => w && !STOP.has(w)).join(' ')
const ronda = id => id.match(/_(1v|2v)$/)?.[1] || ''
const esConsulta = id => id.startsWith('consulta')
const ALTO = 5 // pp of valid votes: a "big" change

// Party → votes for a territory row; uninominal files carry candidates whose party is in cands[].p.
export function porPartido(r, idx) {
  const out = {}
  if (Object.keys(r?.p || {}).length) for (const [k, v] of Object.entries(r.p)) { const n = idx.P[k]?.n || k; out[n] = (out[n] || 0) + v }
  else for (const [k, v] of Object.entries(r?.v || {})) { if (k === 'c0') continue; const n = idx.C[k]?.p || k; out[n] = (out[n] || 0) + v }
  return out
}

// Territory row (Antioquia, municipio or Medellín comuna) for any election/corporation.
function useFila(eleccion, corp, mun, com) {
  const base = eleccion && corp ? `/data/elecciones/${eleccion}/${corp}` : null
  const d = useJSON(base && `${base}/municipios.json`)
  const c = useJSON(base && com && mun === '05001' ? `${base}/comunas/05001.json` : null)
  return useMemo(() => {
    if (!d) return null
    const r = com ? c?.com?.[com] : mun ? d.mun[mun] : sumar(Object.values(d.mun))
    return r ? { r, idx: indices(d) } : null
  }, [d, c, mun, com])
}

const Delta = ({ v, sufijo = ' pp' }) => v == null || !isFinite(v) ? <span className="muted">—</span>
  : <b style={{ whiteSpace: 'nowrap', color: Math.abs(v) < 0.05 ? 'var(--muted)' : v > 0 ? 'var(--ok)' : 'var(--accent)' }}>{v > 0 ? '▲ +' : v < 0 ? '▼ ' : ''}{v.toFixed(1)}{sufijo}</b>

// "What changed" vs the previous election of the same corporation (and same round), plus 1st vs 2nd round.
export default function Comparacion({ elec, corp, mun, com, actual }) {
  const elecciones = useElecciones()
  const prev = useMemo(() => elecciones?.find(x => x.fecha < elec.fecha && x.corps.some(c => c.id === corp)
    && ronda(x.id) === ronda(elec.id) && esConsulta(x.id) === esConsulta(elec.id)), [elecciones, elec, corp])
  const antes = useFila(prev?.id, corp, mun, com)
  const otraId = ronda(elec.id) && elec.id.replace(/_(1v|2v)$/, ronda(elec.id) === '1v' ? '_2v' : '_1v')
  const otra = useFila(elecciones?.some(x => x.id === otraId) ? otraId : null, corp, mun, com)
  return <>
    {prev && antes && actual?.r && <FrenteA prev={prev} antes={antes} actual={actual} />}
    {otra && actual?.r && <Vueltas elec={elec} actual={actual} otra={otra} />}
  </>
}

function FrenteA({ prev, antes, actual }) {
  const [a, b] = [actual, antes]
  const va = validos(a.r), vb = validos(b.r)
  const pa = porPartido(a.r, a.idx), pb = porPartido(b.r, b.idx)
  const fa = porFamilia(a.r, a.idx), fb = porFamilia(b.r, b.idx)
  const pbK = Object.fromEntries(Object.entries(pb).map(([n, v]) => [llave(n), v]))
  const fams = Object.keys(FAMILIAS).filter(f => fa[f] || fb[f])
    .map(f => ({ f, v: fa[f] || 0, d: ((fa[f] || 0) / (va || 1) - (fb[f] || 0) / (vb || 1)) * 100 }))
    .sort((x, y) => y.v - x.v)
  const parts = Object.entries(pa).map(([n, v]) => {
    const w = pbK[llave(n)]
    return { n, v, d: w == null ? null : (v / (va || 1) - w / (vb || 1)) * 100, dv: w ? (v / w - 1) * 100 : null }
  }).sort((x, y) => y.v - x.v)
  const visibles = parts.filter((p, i) => i < 8 || Math.abs(p.d || 0) >= ALTO)

  // Plain-language findings.
  const gana = r => ranking(porPartido(r.r, r.idx))[0]?.[0]
  const ga = gana(a), gb = gana(b)
  const hall = []
  if (ga && gb && llave(ga) !== llave(gb)) hall.push(`Cambia la fuerza más votada: ${titulo(gb)} (${FAMILIAS[familiaDe(gb)].label}) → ${titulo(ga)} (${FAMILIAS[familiaDe(ga)].label}).`)
  else if (ga) hall.push(`${titulo(ga)} repite como fuerza más votada.`)
  const sube = fams.filter(x => x.d >= ALTO).sort((x, y) => y.d - x.d)[0], baja = fams.filter(x => x.d <= -ALTO).sort((x, y) => x.d - y.d)[0]
  if (sube) hall.push(`Crece fuerte: ${FAMILIAS[sube.f].label} (+${sube.d.toFixed(1)} pp).`)
  if (baja) hall.push(`Cae fuerte: ${FAMILIAS[baja.f].label} (${baja.d.toFixed(1)} pp).`)
  const dVot = b.r.vot ? (a.r.vot / b.r.vot - 1) * 100 : null
  if (dVot != null && Math.abs(dVot) >= 15) hall.push(`Votantes ${dVot > 0 ? 'aumentan' : 'disminuyen'} ${Math.abs(dVot).toFixed(0)}% (${fmt(b.r.vot)} → ${fmt(a.r.vot)}).`)

  return (
    <div className="panel">
      <p className="eyebrow">Frente a {prev.nombre}</p>
      <div className="kpis" style={{ gridTemplateColumns: '1fr 1fr' }}>
        <div className="kpi"><span>Votos totales</span><b>{fmt(a.r.vot)}</b><span><Delta v={dVot} sufijo="%" /> vs {fmt(b.r.vot)}</span></div>
        <div className="kpi"><span>Participación</span><b>{a.r.pot ? pct(a.r.vot, a.r.pot) : '—'}</b>
          <span>{a.r.pot && b.r.pot ? <Delta v={(a.r.vot / a.r.pot - b.r.vot / b.r.pot) * 100} /> : 'sin potencial'}</span></div>
      </div>
      <ul className="small" style={{ paddingLeft: 18, margin: '10px 0' }}>{hall.map((h, i) => <li key={i}>{h}</li>)}</ul>
      <table>
        <thead><tr><th>Familia</th><th className="n">Votos</th><th className="n">%</th><th className="n">Δ pp</th></tr></thead>
        <tbody>{fams.map(x => (
          <tr key={x.f}><td><i className="dot" style={{ background: FAMILIAS[x.f].hex }} /> {FAMILIAS[x.f].label}</td><td className="n">{fmt(x.v)}</td><td className="n">{pct(x.v, va)}</td><td className="n"><Delta v={x.d} sufijo="" /></td></tr>
        ))}</tbody>
      </table>
      <details style={{ marginTop: 8 }}>
        <summary className="small">Por partido o lista</summary>
        <table>
          <thead><tr><th>Partido</th><th className="n">Votos</th><th className="n">%</th><th className="n">Δ pp</th><th className="n">Δ votos</th></tr></thead>
          <tbody>{visibles.map(p => (
            <tr key={p.n}><td className="small"><i className="dot" style={{ background: FAMILIAS[familiaDe(p.n)].hex }} /> {titulo(p.n)}{p.d == null && <span className="chip" style={{ marginLeft: 4 }}>nuevo</span>}</td>
              <td className="n">{fmt(p.v)}</td><td className="n">{pct(p.v, va)}</td><td className="n"><Delta v={p.d} sufijo="" /></td><td className="n"><Delta v={p.dv} sufijo="%" /></td></tr>
          ))}</tbody>
        </table>
      </details>
      <p className="src">Δ pp: cambio en puntos porcentuales de votos válidos. ▲▼ resaltados desde ±{ALTO} pp. Partidos emparejados por nombre entre años.</p>
    </div>
  )
}

function Vueltas({ elec, actual, otra }) {
  const [v1, v2] = elec.id.endsWith('_1v') ? [actual, otra] : [otra, actual]
  const val1 = validos(v1.r), val2 = validos(v2.r)
  const nom = (x, k) => x.idx.C[k]?.n || ''
  const en1 = Object.fromEntries(ranking(v1.r.v).map(([k, v]) => [llave(nom(v1, k)), v]))
  const filas = ranking(v2.r.v).map(([k, v]) => ({ n: nom(v2, k), p: v2.idx.C[k]?.p, v2: v, v1: en1[llave(nom(v2, k))] }))
  const resto = val1 - (v1.r.b || 0) - filas.reduce((s, f) => s + (f.v1 || 0), 0)
  return (
    <div className="panel">
      <p className="eyebrow">Primera vs segunda vuelta</p>
      <table>
        <thead><tr><th>Candidato</th><th className="n">1ª vuelta</th><th className="n">2ª vuelta</th><th className="n">Ganó</th></tr></thead>
        <tbody>
          {filas.map(f => (
            <tr key={f.n}><td className="small"><i className="dot" style={{ background: FAMILIAS[familiaDe(f.p || '')].hex }} /> {titulo(f.n)}</td>
              <td className="n">{fmt(f.v1)}<div className="muted small">{pct(f.v1, val1)}</div></td>
              <td className="n">{fmt(f.v2)}<div className="muted small">{pct(f.v2, val2)}</div></td>
              <td className="n"><Delta v={f.v1 ? (f.v2 / f.v1 - 1) * 100 : null} sufijo="%" /><div className="muted small">{f.v1 != null && `${f.v2 - f.v1 > 0 ? '+' : ''}${fmt(f.v2 - f.v1)}`}</div></td></tr>
          ))}
          <tr><td className="small">Voto en blanco</td><td className="n">{fmt(v1.r.b)}</td><td className="n">{fmt(v2.r.b)}</td><td className="n"><Delta v={v1.r.b ? (v2.r.b / v1.r.b - 1) * 100 : null} sufijo="%" /></td></tr>
          <tr><td className="small">Total votantes</td><td className="n">{fmt(v1.r.vot)}</td><td className="n">{fmt(v2.r.vot)}</td><td className="n"><Delta v={v1.r.vot ? (v2.r.vot / v1.r.vot - 1) * 100 : null} sufijo="%" /></td></tr>
        </tbody>
      </table>
      <p className="small" style={{ marginTop: 8 }}>En 1ª vuelta, <b>{fmt(Math.max(0, resto))}</b> votos ({pct(Math.max(0, resto), val1)}) fueron a candidatos que no pasaron; en 2ª se repartieron, se abstuvieron o fueron a blanco.</p>
    </div>
  )
}
