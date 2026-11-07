import { useEffect, useMemo, useState } from 'react'
import * as d3 from 'd3'
import { sankey, sankeyLinkHorizontal, sankeyJustify } from 'd3-sankey'
import { useJSON, useElecciones, getJSON, go, fmt, pct } from '../lib/data.js'
import { FAMILIAS } from '../lib/familias.js'
import { indices, ranking, sumar, famEntrada } from '../lib/electoral.js'
import { inferenciaEcologica } from '../lib/modelos.js'

const titulo = s => String(s).toLowerCase().replace(/(^|\s)\S/g, m => m.toUpperCase())
const N = 6 // candidates per side; the rest go to "Otros"

// Units = puestos (stable pid). Whole Antioquia loads every municipio's puestos file; falls back to municipios if none exist.
function useUnits(sel, mun) {
  const base = sel.e && sel.c ? `/data/elecciones/${sel.e}/${sel.c}` : null
  const mData = useJSON(base && `${base}/municipios.json`)
  const [units, setUnits] = useState(undefined)
  useEffect(() => {
    if (!mData) return
    let alive = true
    setUnits(undefined)
    const muns = mun ? [mun] : Object.keys(mData.mun)
    Promise.all(muns.map(d => getJSON(`${base}/puestos/${d}.json`))).then(files => {
      if (!alive) return
      const pue = files.flatMap(f => f?.pue || [])
      setUnits(pue.length ? Object.fromEntries(pue.map(p => [p.pid, p])) : mun ? null : mData.mun)
    })
    return () => { alive = false }
  }, [mData, base, mun])
  return useMemo(() => (mData && units !== undefined ? { data: mData, units } : null), [mData, units])
}

export default function Transferencia({ params }) {
  const elecciones = useElecciones() || []
  const def = elecciones.length >= 2 ? [elecciones[1], elecciones[0]] : [] // previous → latest
  const A = { e: params.ea || def[0]?.id, c: params.ca || def[0]?.corps?.[0]?.id }
  const B = { e: params.eb || def[1]?.id, c: params.cb || def[1]?.corps?.[0]?.id }
  const mun = params.mun || ''
  const set = p => go('transferencia', { ea: A.e, ca: A.c, eb: B.e, cb: B.c, mun, ...p })
  const codigos = useJSON('/geo/municipios_codigos.json') || {}

  const ua = useUnits(A, mun), ub = useUnits(B, mun)

  const res = useMemo(() => {
    if (!ua?.units || !ub?.units) return null
    const ia = indices(ua.data), ib = indices(ub.data)
    const top = (units) => new Set(ranking(sumar(Object.values(units)).v).slice(0, N).map(([k]) => k))
    const topA = top(ua.units), topB = top(ub.units)
    const ei = inferenciaEcologica(ua.units, ub.units, topA, topB)
    const name = (k, idx) => k === '_otros' ? 'Otros' : k === '_bn' ? 'Blanco / nulo' : titulo(idx.C[k]?.n || k)
    const fam = (k, idx) => k.startsWith('_') ? 'otros' : famEntrada(idx.C[k])
    const nodes = [], links = [], id = {}
    const node = (key, label, f) => (id[key] ??= (nodes.push({ key, label, f }), nodes.length - 1))
    for (const [kk, v] of Object.entries(ei.F)) {
      const [i, j] = kk.split('|')
      links.push({ source: node('A' + i, name(i, ia), fam(i, ia)), target: node('B' + j, name(j, ib), fam(j, ib)), value: v, cota: ei.cotas[kk] })
    }
    return { nodes, links, ei }
  }, [ua, ub])

  const W = 1000, H = 540
  const graph = useMemo(() => {
    if (!res?.links.length) return null
    return sankey().nodeWidth(14).nodePadding(14).nodeAlign(sankeyJustify).extent([[230, 10], [W - 230, H - 10]])({
      nodes: res.nodes.map(d => ({ ...d })), links: res.links.map(d => ({ ...d })),
    })
  }, [res])

  if (!elecciones.length) return <div className="empty">Se necesitan al menos dos elecciones procesadas.</div>

  return (
    <div className="grid">
      <div className="row">
        <b className="small">De</b><Sel s={A} ek="ea" ck="ca" lado="origen" elecciones={elecciones} set={set} /><b className="small">a</b><Sel s={B} ek="eb" ck="cb" lado="destino" elecciones={elecciones} set={set} />
        <select value={mun} onChange={e => set({ mun: e.target.value })} aria-label="Territorio">
          <option value="">Toda Antioquia</option>
          {Object.entries(codigos).sort((a, b) => a[1].n.localeCompare(b[1].n)).map(([d, c]) => <option key={d} value={d}>{c.c} · {titulo(c.n)}</option>)}
        </select>
      </div>
      {A.e === B.e && A.c === B.c && <p className="small muted" role="status">Origen y destino son la misma elección: el flujo sale en diagonal (sirve como control).</p>}
      {(elecciones.find(x => x.id === B.e)?.fecha || '') < (elecciones.find(x => x.id === A.e)?.fecha || '') && <p className="small" role="status" style={{ color: 'var(--warn)' }}>El destino es anterior al origen: el diagrama se lee hacia atrás en el tiempo.</p>}
      <div className="panel">
        <p className="eyebrow">Flujo estimado de votos</p>
        {!graph ? <div className="empty">{ua?.units === null || ub?.units === null ? 'Sin datos por puesto para este territorio.' : 'Cargando…'}</div> : (
          <svg viewBox={`0 0 ${W} ${H}`} width="100%" role="img" aria-label="Diagrama de transferencia de votos">
            {graph.links.map((l, i) => (
              <path key={i} d={sankeyLinkHorizontal()(l)} fill="none" stroke={FAMILIAS[l.source.f].hex} strokeOpacity={0.35} strokeWidth={Math.max(1, l.width)}>
                <title>{`${l.source.label} → ${l.target.label}: ${fmt(Math.round(l.value))} votos (rango posible ${fmt(Math.round(l.cota[0]))}–${fmt(Math.round(l.cota[1]))})`}</title>
              </path>
            ))}
            {graph.nodes.map((n, i) => (
              <g key={i}>
                <rect x={n.x0} y={n.y0} width={n.x1 - n.x0} height={Math.max(1, n.y1 - n.y0)} fill={FAMILIAS[n.f].hex} stroke="var(--text)" strokeWidth={0.5} />
                <text x={n.x0 < W / 2 ? n.x0 - 6 : n.x1 + 6} y={(n.y0 + n.y1) / 2} dy="0.35em" textAnchor={n.x0 < W / 2 ? 'end' : 'start'} fontSize="11" fill="var(--text)">
                  {n.label.length > 24 ? n.label.slice(0, 23) + '…' : n.label} · {fmt(Math.round(n.value))}
                  <title>{n.label}</title>
                </text>
              </g>
            ))}
          </svg>
        )}
        <p className="src">
          Inferencia ecológica por puesto de votación (ID estable entre elecciones): una matriz de transferencia común estimada por máxima verosimilitud
          y ajustada a los totales de cada puesto ({res?.ei.unidades ?? 0} puestos en común, {pct(res?.ei.cobertura ?? 0, 1)} de los votos de origen).
          La matriz deja sin explicar el {pct(res?.ei.desajuste ?? 0, 1)} de los votos de destino: cuanto más alto, más varía la transferencia entre lugares y menos fiable es la cifra.
          El voto es secreto: esto no sigue votantes. El rango posible (cotas de Duncan y Davis) es lo único que los datos garantizan. Método y validación en research/09.
        </p>
      </div>
      {graph && <TablaFlujos links={graph.links} />}
    </div>
  )
}

function Sel({ s, ek, ck, lado, elecciones, set }) {
  const el = elecciones.find(x => x.id === s.e)
  return (
    <span className="row">
      <select value={s.e || ''} onChange={e => set({ [ek]: e.target.value, [ck]: elecciones.find(x => x.id === e.target.value)?.corps?.[0]?.id })} aria-label={`Elección de ${lado}`}>
        {elecciones.map(x => <option key={x.id} value={x.id}>{x.nombre}</option>)}
      </select>
      <select value={s.c || ''} onChange={e => set({ [ck]: e.target.value })} aria-label={`Corporación de ${lado}`}>
        {(el?.corps || []).map(c => <option key={c.id} value={c.id}>{c.n}</option>)}
      </select>
    </span>
  )
}

function TablaFlujos({ links }) {
  const porOrigen = d3.group(links, l => l.source.label)
  return (
    <div className="panel">
      <p className="eyebrow">¿A dónde fueron los votos de cada candidato?</p>
      <table>
        <thead><tr><th>Origen</th><th>Destino principal</th><th className="n">%</th><th className="n">Rango posible</th><th>Segundo destino</th><th className="n">%</th><th className="n">Rango posible</th></tr></thead>
        <tbody>{[...porOrigen].map(([o, ls]) => {
          const tot = d3.sum(ls, l => l.value), s = ls.slice().sort((a, b) => b.value - a.value)
          const rango = l => l ? `${pct(l.cota[0], tot)}–${pct(Math.min(l.cota[1], tot), tot)}` : ''
          return <tr key={o}><td>{o}</td><td>{s[0]?.target.label}</td><td className="n">{pct(s[0]?.value, tot)}</td><td className="n muted">{rango(s[0])}</td>
            <td>{s[1]?.target.label}</td><td className="n">{pct(s[1]?.value, tot)}</td><td className="n muted">{rango(s[1])}</td></tr>
        })}</tbody>
      </table>
      <p className="src">Un rango estrecho significa que el dato está bien determinado; un rango de 0% a 100% significa que la cifra depende por completo del modelo.</p>
    </div>
  )
}
