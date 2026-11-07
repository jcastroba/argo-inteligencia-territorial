import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import * as d3 from 'd3'
import { useJSON, useElecciones, go, fmt, pct } from '../lib/data.js'
import { FAMILIAS } from '../lib/familias.js'
import Medios from '../components/Medios.jsx'
import { BotonLineaTiempo } from '../components/LineaTiempo.jsx'
import Comparacion from '../components/Comparacion.jsx'
import { etiquetaEje, sumar, ranking, indices, validos, eje, colorDe, valorMetrica, famEntrada, DIV, SEQ } from '../lib/electoral.js'

const METRICAS = [
  ['ganador', 'Candidato ganador (familia)'], ['partido', 'Partido más votado (familia)'],
  ['eje', 'Balance progresista ↔ conservador'], ['participacion', 'Participación'],
]
const titulo = s => s.toLowerCase().replace(/(^|\s)\S/g, m => m.toUpperCase())

// Callback-ref sizing: the box mounts after data loads, so a plain ref effect would miss it.
function useSize() {
  const [el, setEl] = useState(null)
  const [s, set] = useState({ w: 0, h: 0 })
  useLayoutEffect(() => {
    if (!el) return
    const ro = new ResizeObserver(([e]) => set({ w: e.contentRect.width, h: e.contentRect.height }))
    ro.observe(el); return () => ro.disconnect()
  }, [el])
  return [setEl, s]
}

export default function Mapa({ params }) {
  const geo = useJSON('/geo/antioquia-municipios.json')
  const comGeo = useJSON('/geo/medellin-comunas.json')
  const codigos = useJSON('/geo/municipios_codigos.json') || {}
  const elecciones = useElecciones()

  const eleccion = params.e || elecciones?.[0]?.id
  const elec = elecciones?.find?.(x => x.id === eleccion)
  const corp = params.c || elec?.corps?.[0]?.id
  const metrica = params.m || 'ganador'
  const mun = params.mun || ''
  const set = p => go('mapa', { e: eleccion, c: corp, m: metrica, mun, ...p })

  const base = eleccion && corp ? `/data/elecciones/${eleccion}/${corp}` : null
  const data = useJSON(base && `${base}/municipios.json`)
  const pues = useJSON(base && mun ? `${base}/puestos/${mun}.json` : null)
  const comData = useJSON(base && mun === '05001' ? `${base}/comunas/05001.json` : null)
  const idx = useMemo(() => indices(data), [data])

  const svgRef = useRef(), gRef = useRef(), zoomRef = useRef()
  const [box, { w, h }] = useSize()
  const [k, setK] = useState(1)
  const [tip, setTip] = useState(null)

  const proj = useMemo(() => geo && w > 10 ? d3.geoMercator().fitExtent([[16, 48], [w - 16, h - 96]], geo) /* room for crumbs and legend */ : null, [geo, w, h])
  const path = useMemo(() => proj && d3.geoPath(proj), [proj])
  // Path strings, areas and centroids once per projection, not on every render.
  const forma = useMemo(() => path && Object.fromEntries(geo.features.map(f => [f.properties.code, { d: path(f), a: path.area(f), c: path.centroid(f) }])), [path, geo])

  // Zoom behaviour (wheel/drag) plus programmatic zoom to the selected municipio. Each frame only moves the <g> and sets
  // --k for the label sizes (no React render); React re-renders once at the end of the gesture to re-cull labels.
  useEffect(() => {
    if (!svgRef.current || !path) return
    const z = d3.zoom().scaleExtent([1, 60])
      .on('zoom', e => { gRef.current.setAttribute('transform', e.transform); gRef.current.style.setProperty('--k', e.transform.k) })
      .on('end', e => setK(e.transform.k))
    d3.select(svgRef.current).call(z).on('dblclick.zoom', null)
    zoomRef.current = z
  }, [path])
  useEffect(() => {
    if (!path || !zoomRef.current) return
    const f = geo.features.find(f => f.properties.code === mun)
    let t = d3.zoomIdentity
    if (f) {
      const [[x0, y0], [x1, y1]] = path.bounds(f)
      const s = Math.min(60, 0.85 / Math.max((x1 - x0) / w, (y1 - y0) / h))
      t = d3.zoomIdentity.translate(w / 2 - s * (x0 + x1) / 2, h / 2 - s * (y0 + y1) / 2).scale(s)
    }
    d3.select(svgRef.current).transition().duration(450).call(zoomRef.current.transform, t)
  }, [mun, path, geo, w, h])

  const rows = data?.mun || {}
  // Territoriales 2019/2023 come without potencial electoral: no turnout map rather than an all-grey one.
  const hayPot = useMemo(() => Object.values(rows).some(r => r.pot), [data])
  const sinPot = metrica === 'participacion' && data && !hayPot
  const pinta = sinPot ? 'ganador' : metrica // what the map is actually colored by
  const maxSeq = useMemo(() => {
    if (!data) return 1
    const vals = Object.values(rows).map(r => valorMetrica(r, pinta))
    return d3.quantile(vals.sort(d3.ascending), 0.95) || d3.max(vals) || 1
  }, [data, pinta])

  const comunaActual = params.com && comData?.com?.[params.com]
  const territorio = comunaActual || (mun ? rows[mun] : sumar(Object.values(rows)))
  const nombreTerr = comunaActual ? `Comuna ${params.com} · ${titulo(comunaActual.n || '')}` : mun ? titulo(codigos[mun]?.n || mun) : 'Antioquia'

  if (elecciones === undefined || !geo) return <div className="skeleton" role="status">Cargando mapa y resultados…</div>

  // Keep the tooltip inside the viewport: flip to the left/top near the edges.
  const showTip = (e, title, r) => setTip({ x: e.clientX + (e.clientX > innerWidth - 300 ? -294 : 14), y: Math.min(e.clientY + 14, innerHeight - 150), title, r })

  return (
    <div className="map-layout">
      <div style={{ display: 'flex', flexDirection: 'column', gap: 8, minHeight: 0 }}>
        <div className="row map-tools">
          <select value={eleccion || ''} onChange={e => go('mapa', { e: e.target.value, m: metrica, mun })} aria-label="Elección">
            {(elecciones || []).map(x => <option key={x.id} value={x.id}>{x.nombre}</option>)}
          </select>
          <select value={corp || ''} onChange={e => set({ c: e.target.value })} aria-label="Corporación">
            {(elec?.corps || []).map(c => <option key={c.id} value={c.id}>{c.n}</option>)}
          </select>
          <select value={metrica} onChange={e => set({ m: e.target.value })} aria-label="Métrica">
            {METRICAS.map(([id, l]) => id === 'participacion' && data && !hayPot
              ? <option key={id} value={id} disabled>{l} (sin potencial electoral en esta elección)</option>
              : <option key={id} value={id}>{l}</option>)}
            <optgroup label="% de un candidato">
              {(data?.cands || []).slice(0, 40).map(c => <option key={c.k} value={'cand:' + c.k}>{titulo(c.n)}</option>)}
            </optgroup>
          </select>
          <select value={mun} onChange={e => set({ mun: e.target.value, com: '' })} aria-label="Municipio">
            <option value="">Todo Antioquia</option>
            {Object.entries(codigos).sort((a, b) => a[1].n.localeCompare(b[1].n)).map(([d, c]) => <option key={d} value={d}>{c.c} · {titulo(c.n)}</option>)}
          </select>
        </div>
        <div ref={box} className="map-box" style={{ flex: 1 }}>
          {!elecciones?.length && <div className="empty" style={{ position: 'absolute', inset: 40 }}>Los resultados electorales se están procesando (ETL). El mapa base ya está disponible.</div>}
          <svg ref={svgRef} width={w} height={h} role="img" aria-label={`Mapa de ${nombreTerr}`} onMouseLeave={() => setTip(null)}>
            <g ref={gRef}>
              {forma && geo.features.map(f => {
                const d = f.properties.code
                const sel = d === mun
                return <path key={d} d={forma[d].d} fill={colorDe(rows[d], pinta, idx, maxSeq)} fillOpacity={mun && !sel ? 0.35 : 1}
                  stroke={sel ? 'var(--accent)' : 'var(--surface)'} strokeWidth={sel ? 2 : 0.75} vectorEffect="non-scaling-stroke"
                  style={{ cursor: 'pointer' }} onClick={() => set({ mun: sel ? '' : d, com: '' })}
                  onMouseMove={e => showTip(e, `${codigos[d]?.c} · ${titulo(codigos[d]?.n || '')}`, rows[d])} />
              })}
              {mun === '05001' && comGeo && path && comGeo.features.map(f => {
                const c = f.properties.code
                return <path key={c} d={path(f)} fill={colorDe(comData?.com?.[c], pinta, idx, maxSeq)} stroke="var(--surface)" strokeWidth={0.75}
                  vectorEffect="non-scaling-stroke" style={{ cursor: 'pointer' }} onClick={() => set({ com: params.com === c ? '' : c })}
                  onMouseMove={e => showTip(e, `${f.properties.id} · ${f.properties.name}`, comData?.com?.[c])} />
              })}
              {forma && geo.features.map(f => {
                const d = f.properties.code
                if (mun && d !== mun && k > 4) return null
                if (forma[d].a * k * k < 700) return null // too small on screen for a label at this zoom
                const [x, y] = forma[d].c
                return <text key={d} x={x} y={y} className="map-label" textAnchor="middle" dominantBaseline="middle">
                  {k >= 6 && d === mun ? '' : codigos[d]?.c}
                </text>
              })}
              {mun && proj && (pues?.pue || []).filter(p => p.lat && p.lng).map(p => {
                const [x, y] = proj([p.lng, p.lat])
                return <circle key={p.pid} cx={x} cy={y} r={Math.max(2.5, Math.sqrt(p.vot || 0) / 9) / k} fill={colorDe(p, pinta, idx, maxSeq)}
                  stroke="var(--text)" strokeWidth={1 / k} style={{ cursor: 'pointer' }}
                  onMouseMove={e => showTip(e, p.n, p)} />
              })}
            </g>
          </svg>
          <div className="crumbs">
            <button onClick={() => set({ mun: '', com: '' })}>Antioquia</button>
            {mun && <button onClick={() => set({ com: '' })}>{codigos[mun]?.c} · {titulo(codigos[mun]?.n || '')}</button>}
            {comunaActual && <button>Comuna {params.com}</button>}
          </div>
          <Leyenda metrica={pinta} maxSeq={maxSeq} rows={rows} idx={idx}
            nota={sinPot && 'Participación no disponible: esta elección no trae el potencial electoral (censo) por municipio. Se muestra el ganador.'} />
        </div>
        <p className="src">{data?.meta?.fuente || 'Registraduría Nacional'} · {data?.meta?.tipo || ''} · Clic en un municipio para entrar; rueda para hacer zoom.</p>
      </div>

      <Panel nombre={nombreTerr} r={territorio} data={data} idx={idx} elec={elec} mun={mun} corp={corp} com={comunaActual ? params.com : ''} />

      {tip && (
        <div className="tooltip" style={{ left: tip.x, top: tip.y }}>
          <b className="t">{tip.title}</b>
          {tip.r ? <TipBody r={tip.r} idx={idx} /> : <div className="muted">Sin datos</div>}
        </div>
      )}
    </div>
  )
}

function TipBody({ r, idx }) {
  const val = validos(r)
  const top = ranking(r.v).slice(0, 3)
  return (
    <>
      {top.map(([k, v]) => <div key={k} className="tip-row"><i style={{ background: FAMILIAS[famEntrada(idx.C[k] || {})].hex }} /><span>{titulo(idx.C[k]?.n || k)}</span><b>{pct(v, val)}</b></div>)}
      <div className="muted">{fmt(r.vot)} votos{r.pot ? ` · participación ${pct(r.vot, r.pot)}` : ''}</div>
    </>
  )
}

function Leyenda({ metrica, maxSeq, rows, idx, nota }) {
  if (metrica === 'eje') return (
    <div className="legend"><b>Balance de la votación</b><span>Progresista</span><span className="ramp">{DIV.map(c => <i key={c} style={{ background: c }} />)}</span><span>Conservador</span></div>
  )
  if (metrica === 'participacion' || metrica.startsWith('cand:')) return (
    <div className="legend"><b>{metrica === 'participacion' ? 'Participación' : '% de votos válidos'}</b><span>0%</span><span className="ramp">{SEQ.map(c => <i key={c} style={{ background: c }} />)}</span><span>{(maxSeq * 100).toFixed(0)}%+</span></div>
  )
  // Only the families that actually color a municipio, with how many each takes (as election-night maps do).
  const n = d3.rollup(Object.values(rows), v => v.length, r => colorDe(r, metrica, idx, 1))
  const fams = Object.entries(FAMILIAS).filter(([, f]) => n.get(f.hex))
  return (
    <div className="legend">
      <b>{metrica === 'partido' ? 'Partido más votado' : 'Ganador'} · municipios</b>
      {nota && <span role="status" style={{ flexBasis: '100%', color: 'var(--warn)' }}>{nota}</span>}
      {(fams.length ? fams : Object.entries(FAMILIAS)).map(([k, f]) => <span key={k} className="row" style={{ gap: 4 }}><i className="dot" style={{ background: f.hex }} />{f.label}{n.get(f.hex) ? <b>{n.get(f.hex)}</b> : null}</span>)}
    </div>
  )
}

function Panel({ nombre, r, data, idx, elec, mun, corp, com }) {
  if (!data) return <div className="side-panel"><div className="panel"><h3>{nombre}</h3><p className="small muted">Seleccione una elección con datos.</p></div></div>
  const val = validos(r)
  const cands = ranking(r?.v).slice(0, 10)
  const parts = ranking(r?.p).slice(0, 8)
  const pluri = parts.length > 0 && ['asamblea', 'concejo', 'jal', 'senado', 'camara', 'citrep'].includes(data.meta?.corp)
  const [g1, g2] = pluri ? parts : cands
  const nomG = k => titulo((pluri ? idx.P[k]?.n : idx.C[k]?.n) || '')
  const e = eje(r, idx)
  return (
    <div className="side-panel">
      <div className="panel">
        <p className="eyebrow">{elec?.nombre} · {data.meta?.corp}</p>
        <h2 className="title">{nombre}</h2>
        <BotonLineaTiempo dane={mun} nombre={nombre} />
        <div className="kpis cols-2" style={{ marginTop: 12 }}>
          <div className="kpi"><span>{pluri ? 'Lista más votada' : 'Ganador'}</span><b className="name">{g1 ? nomG(g1[0]) : '—'}</b><span>{g1 && `${pct(g1[1], val)} · ${fmt(g1[1])} votos`}</span></div>
          <div className="kpi"><span>Margen sobre el 2.º</span><b>{g1 && g2 ? pct(g1[1] - g2[1], val) : '—'}</b></div>
          <div className="kpi"><span>{r?.pot ? 'Participación' : 'Votos totales'}</span><b>{r?.pot ? pct(r.vot, r.pot) : fmt(r?.vot)}</b></div>
          <div className="kpi"><span>Blanco + nulo</span><b>{pct((r?.b || 0) + (r?.nu || 0), r?.vot)}</b></div>
        </div>
        {e == null && <p className="small muted" style={{ marginTop: 10 }}>Balance: sin datos suficientes (la mayoría de votos fue a listas sin posición ideológica clasificada).</p>}
        {e != null && <p className="small" style={{ marginTop: 10 }}>Balance: <b>{etiquetaEje(e)}</b> <span className="muted">({e.toLocaleString('es-CO', { maximumFractionDigits: 2 })}, de −1 a +1 · método en research/05)</span></p>}
      </div>
      <div className="panel">
        <p className="eyebrow">Candidatos</p>
        {cands.map(([k, v]) => {
          const c = idx.C[k] || {}
          return (
            <div key={k} className="cand">
              <div className="cand-h">
                <b>{titulo(c.n || k)}</b><b>{pct(v, val)}</b>
                <span className="muted">{titulo(c.p || '')}</span><span className="muted">{fmt(v)}</span>
              </div>
              <div className="bar"><i style={{ width: (v / (val || 1)) * 100 + '%', background: FAMILIAS[famEntrada(c)].hex }} /></div>
            </div>
          )
        })}
      </div>
      {parts.length > 0 && (
        <div className="panel">
          <p className="eyebrow">Partidos</p>
          <table><tbody>{parts.map(([k, v]) => (
            <tr key={k}><td><i className="dot" style={{ background: FAMILIAS[famEntrada(idx.P[k])].hex }} /> {titulo(idx.P[k]?.n || k)}</td><td className="n">{fmt(v)}</td><td className="n">{pct(v, val)}</td></tr>
          ))}</tbody></table>
        </div>
      )}
      <p className="src">Porcentajes sobre votos válidos (candidatos + blanco).</p>
      {elec && r && <Comparacion elec={elec} corp={corp} mun={mun} com={com} actual={{ r, idx }} />}
      {mun && <Medios mun={mun} max={6} />}
    </div>
  )
}
