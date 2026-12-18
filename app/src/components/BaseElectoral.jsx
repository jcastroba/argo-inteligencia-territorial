import { useEffect, useMemo, useState } from 'react'
import * as d3 from 'd3'
import { getJSON, useJSON, useElecciones, go, fmt, pct, dec1 } from '../lib/data.js'
import { validos } from '../lib/electoral.js'

const norm = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toUpperCase().replace(/[^A-Z ]/g, ' ').split(/\s+/).filter(Boolean)
// Same person if every token of the shorter name appears in the other (handles missing second surnames).
const mismo = (a, b) => { const [x, y] = [norm(a), norm(b)].sort((p, q) => p.length - q.length); return x.length >= 2 && x.every(t => y.includes(t)) }

// Where an actor's votes come from: finds them in every loaded election and maps their vote share by municipio.
export default function BaseElectoral({ nombre }) {
  const elecciones = useElecciones()
  const geo = useJSON('/geo/antioquia-municipios.json')
  const codigos = useJSON('/geo/municipios_codigos.json') || {}
  const [hits, setHits] = useState(null)
  const [sel, setSel] = useState(0)

  useEffect(() => {
    if (!elecciones) return
    let alive = true
    const jobs = elecciones.flatMap(e => e.corps.filter(c => c.id !== 'jal').map(c => ({ e, c })))
    Promise.all(jobs.map(({ e, c }) => getJSON(`/data/elecciones/${e.id}/${c.id}/municipios.json`).then(d => {
      const cand = d?.cands?.find(x => mismo(x.n, nombre))
      return cand && { e, c, d, k: cand.k, p: cand.p }
    }))).then(r => alive && setHits(r.filter(Boolean)))
    return () => { alive = false }
  }, [elecciones, nombre])

  const h = hits?.[sel]
  const filas = useMemo(() => !h ? [] : Object.entries(h.d.mun)
    .map(([d, r]) => ({ d, v: r.v?.[h.k] || 0, s: (r.v?.[h.k] || 0) / (validos(r) || 1) }))
    .filter(x => x.v > 0).sort((a, b) => b.v - a.v), [h])

  if (!hits) return <div className="panel small muted">Buscando la base electoral…</div>
  if (!hits.length) return null
  const total = d3.sum(filas, f => f.v)
  const W = 320, H = 300
  const path = geo && d3.geoPath(d3.geoMercator().fitSize([W, H], geo))
  const color = d3.scaleSequential([0, d3.quantile(filas.map(f => f.s).sort(d3.ascending), 0.95) || 0.01], d3.interpolateRgb('#EEF1F7', '#132849'))
  const byMun = Object.fromEntries(filas.map(f => [f.d, f]))
  const top5 = d3.sum(filas.slice(0, 5), f => f.v)

  return (
    <div className="panel">
      <p className="eyebrow">Base electoral</p>
      <select value={sel} onChange={e => setSel(+e.target.value)} aria-label="Elección">
        {hits.map((x, i) => <option key={i} value={i}>{x.e.nombre} · {x.c.n}</option>)}
      </select>
      <p className="small">{fmt(total)} votos en Antioquia, en {filas.length} municipios. Los 5 principales concentran <b>{pct(top5, total)}</b>.</p>
      <div style={{ display: 'grid', gridTemplateColumns: `repeat(auto-fit, minmax(min(100%, ${W}px), 1fr))`, gap: 16, alignItems: 'start' }}>
        <svg viewBox={`0 0 ${W} ${H}`} width="100%" style={{ maxWidth: W }} role="img" aria-label="Mapa de votos por municipio">
          {path && geo.features.map(f => {
            const r = byMun[f.properties.code]
            return <path key={f.properties.code} d={path(f)} fill={r ? color(r.s) : 'var(--surface-2)'} stroke="var(--surface)" strokeWidth={0.5}
              style={{ cursor: 'pointer' }} onClick={() => go('mapa', { e: h.e.id, c: h.c.id, m: 'cand:' + h.k, mun: f.properties.code })}>
              <title>{`${codigos[f.properties.code]?.n}: ${r ? fmt(r.v) + ' votos · ' + dec1((r.s * 100)) + '%' : 'sin votos'}`}</title>
            </path>
          })}
        </svg>
        <table>
          <thead><tr><th>Municipio</th><th className="n">Votos</th><th className="n">% local</th></tr></thead>
          <tbody>{filas.slice(0, 10).map(f => (
            <tr key={f.d}><td><span className="code">{codigos[f.d]?.c}</span> {codigos[f.d]?.n}</td><td className="n">{fmt(f.v)}</td><td className="n">{dec1((f.s * 100))}%</td></tr>
          ))}</tbody>
        </table>
      </div>
      <p className="src">Clic en un municipio para abrirlo en el Mapa. Más oscuro = mayor % de votos válidos en ese municipio.</p>
    </div>
  )
}
