import { useEffect, useMemo, useRef, useState } from 'react'
import cytoscape from 'cytoscape'
import fcose from 'cytoscape-fcose'
import { useJSON, go, fmt } from '../lib/data.js'
import { hexPartido, FAMILIAS } from '../lib/familias.js'
import { useNotas } from './Bitacora.jsx'
import Fuentes from '../components/Fuentes.jsx'

cytoscape.use(fcose)

const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim()
const SHAPE = { persona: 'ellipse', partido: 'round-hexagon', empresa: 'round-rectangle', entidad: 'diamond', medio: 'round-triangle', organizacion: 'round-octagon' }
const REL_STYLE = {
  militancia: ['solid', null], familiar: ['dashed', '--text'], contrato: ['solid', '--highlight-text'],
  vinculo_contrato: ['dotted', '--highlight-text'], financiacion: ['solid', '--ok'], aliado: ['double', '--text'],
  padrino_politico: ['double', '--primary'], rival: ['dashed', '--accent'], empleador: ['dotted', '--primary'],
  socio: ['solid', '--muted'], medio_afin: ['dotted', '--muted'], no_verificado: ['dashed', '--unverified'],
}

function style() {
  const text = css('--text'), surface = css('--surface')
  return [
    { selector: 'node', style: {
      shape: n => SHAPE[n.data('tipo')] || 'ellipse', 'background-color': n => n.data('fill'), 'border-width': 1.5, 'border-color': text,
      width: n => n.data('size'), height: n => n.data('size'), label: 'data(short)', 'font-family': 'Montserrat', 'font-size': 11, 'font-weight': 600,
      color: text, 'text-valign': 'bottom', 'text-margin-y': 3, 'text-outline-color': surface, 'text-outline-width': 2, 'min-zoomed-font-size': 3, 'text-max-width': 110, 'text-wrap': 'ellipsis' } },
    { selector: 'node[tipo="empresa"], node[tipo="entidad"], node[tipo="medio"]', style: { 'font-size': 8, 'font-weight': 400 } },
    { selector: 'node[?electo]', style: { 'border-width': 3, 'border-color': css('--accent') } },
    { selector: 'node[tipo="empresa"]', style: { 'background-color': surface, 'border-color': css('--highlight-text') } },
    { selector: 'node[tipo="entidad"]', style: { 'background-color': css('--surface-2'), 'border-color': css('--primary'), 'border-width': 2 } },
    { selector: 'edge', style: {
      width: e => e.data('w'), 'line-color': e => e.data('color'), 'line-style': e => e.data('ls'), 'curve-style': 'bezier', opacity: 0.75,
      'target-arrow-shape': e => (['contrato', 'financiacion', 'empleador', 'vinculo_contrato'].includes(e.data('rel')) ? 'triangle' : 'none'),
      'target-arrow-color': e => e.data('color'), 'arrow-scale': 0.7 } },
    { selector: '.dim', style: { opacity: 0.12 } },
    { selector: '.path', style: { 'line-color': css('--accent'), 'target-arrow-color': css('--accent'), width: 4, opacity: 1, 'z-index': 9 } },
    { selector: 'node.path', style: { 'border-color': css('--accent'), 'border-width': 4 } },
    { selector: ':selected', style: { 'border-color': css('--accent'), 'border-width': 4 } },
  ]
}

export default function Red({ params }) {
  const red = useJSON('/data/red.json')
  const notas = useNotas()
  const box = useRef(), cyRef = useRef()
  const [tipos, setTipos] = useState({ persona: true, partido: true, empresa: true, entidad: true, medio: true, organizacion: true })
  const [verNoVerif, setVerNoVerif] = useState(false)
  const [sel, setSel] = useState(null)
  const [a, setA] = useState(''), [b, setB] = useState('')
  const [msg, setMsg] = useState('')

  const elements = useMemo(() => {
    if (!red) return []
    const nodes = red.nodes.filter(n => tipos[n.tipo] ?? true)
    const ids = new Set(nodes.map(n => n.id))
    const deg = {}
    const edges = [...red.edges]
    if (verNoVerif) for (const n of notas.filter(n => !n.verificado && n.actores?.length >= 2))
      for (let i = 1; i < n.actores.length; i++)
        edges.push({ id: `nv-${n.id}-${i}`, source: n.actores[0], target: n.actores[i], rel: 'no_verificado', detalle: n.texto, confianza: 'no verificado', fuentes: [] })
    const es = edges.filter(e => ids.has(e.source) && ids.has(e.target))
    es.forEach(e => { deg[e.source] = (deg[e.source] || 0) + 1; deg[e.target] = (deg[e.target] || 0) + 1 })
    return [
      ...nodes.map(n => ({ data: { ...n, short: n.label.length > 26 ? n.label.slice(0, 24) + '…' : n.label,
        fill: n.tipo === 'persona' || n.tipo === 'partido' ? (n.partido ? hexPartido(n.partido) : FAMILIAS.otros.hex) : '#ccc',
        size: n.tipo === 'partido' ? 44 : n.tipo === 'persona' ? 18 + Math.min(38, Math.sqrt(n.votos || 0) / 12 + (deg[n.id] || 0) * 2) : 16 + Math.min(30, (deg[n.id] || 0) * 3) } })),
      ...es.map(e => {
        const [ls, c] = REL_STYLE[e.rel] || ['solid', '--muted']
        return { data: { ...e, ls, color: c ? css(c) : '#999', w: e.valor ? Math.min(8, 1 + Math.log10(e.valor + 1) / 2) : e.rel === 'aliado' ? 3 : 1.5 } }
      }),
    ]
  }, [red, tipos, verNoVerif, notas])

  useEffect(() => {
    if (!box.current || !elements.length) return
    const cy = cytoscape({ container: box.current, elements, style: style(), wheelSensitivity: 0.3, minZoom: 0.1, maxZoom: 4 })
    cy.layout({ name: 'fcose', animate: false, nodeRepulsion: 9000, idealEdgeLength: 90, randomize: true }).run()
    cy.on('tap', 'node', e => {
      const n = e.target
      cy.elements().addClass('dim'); n.closedNeighborhood().removeClass('dim')
      setSel({ node: n.data(), edges: n.connectedEdges().map(x => ({ ...x.data(), otro: (x.source().id() === n.id() ? x.target() : x.source()).data('label') })) })
    })
    cy.on('tap', e => { if (e.target === cy) { cy.elements().removeClass('dim path'); setSel(null) } })
    cyRef.current = cy
    if (params.foco) {
      const n = cy.getElementById(params.foco)
      if (n.nonempty()) { n.select(); n.emit('tap'); cy.animate({ center: { eles: n }, zoom: 1.4 }, { duration: 400 }) }
    }
    return () => cy.destroy()
  }, [elements, params.foco])

  const camino = () => {
    const cy = cyRef.current; if (!cy) return
    cy.elements().removeClass('dim path')
    const r = cy.elements().aStar({ root: cy.getElementById(a), goal: cy.getElementById(b) })
    if (!r.found) { setMsg('No hay camino entre esos actores con los filtros actuales.'); return }
    cy.elements().addClass('dim'); r.path.removeClass('dim').addClass('path')
    cy.animate({ fit: { eles: r.path, padding: 60 } }, { duration: 400 })
    setMsg(`${(r.path.length - 1) / 2} grados de separación.`)
  }

  if (red === undefined) return <div className="empty">Cargando red…</div>
  if (!red?.nodes?.length) return <div className="empty">La red se construye desde los perfiles de actores.</div>
  const personas = red.nodes.filter(n => n.tipo === 'persona').sort((x, y) => x.label.localeCompare(y.label))

  return (
    <div className="graph-layout">
      <div style={{ display: 'flex', flexDirection: 'column', gap: 8, minHeight: 0 }}>
        <div className="row small">
          {Object.keys(tipos).map(t => (
            <label key={t} className="row"><input type="checkbox" checked={tipos[t]} onChange={e => setTipos({ ...tipos, [t]: e.target.checked })} /> {t}</label>
          ))}
          <label className="row" title="Vínculos de la Bitácora sin fuente pública"><input type="checkbox" checked={verNoVerif} onChange={e => setVerNoVerif(e.target.checked)} /> mostrar no verificado</label>
          <button className="btn ghost" onClick={() => cyRef.current?.fit(undefined, 30)}>Encuadrar</button>
        </div>
        <div ref={box} className="cy" style={{ flex: 1 }} />
      </div>
      <div className="side-panel">
        <div className="panel grid">
          <p className="eyebrow">¿Cómo se conecta A con B?</p>
          <select value={a} onChange={e => setA(e.target.value)} aria-label="Actor A"><option value="">Actor A</option>{personas.map(n => <option key={n.id} value={n.id}>{n.label}</option>)}</select>
          <select value={b} onChange={e => setB(e.target.value)} aria-label="Actor B"><option value="">Actor B</option>{personas.map(n => <option key={n.id} value={n.id}>{n.label}</option>)}</select>
          <button className="btn" disabled={!a || !b} onClick={camino}>Buscar camino</button>
          {msg && <p className="small">{msg}</p>}
        </div>
        {sel ? (
          <div className="panel">
            <p className="eyebrow">{sel.node.tipo}</p>
            <h3>{sel.node.label}</h3>
            {sel.node.partido && <p className="small muted">{sel.node.partido}</p>}
            {sel.node.tipo === 'persona' && <button className="btn ghost" onClick={() => go('actores', { id: sel.node.id })}>Abrir perfil</button>}
            <p className="small" style={{ marginTop: 12 }}><b>{sel.edges.length}</b> conexiones</p>
            {sel.edges.slice(0, 40).map(e => (
              <div key={e.id} className="small" style={{ marginBottom: 6 }}>
                <b>{e.rel.replace('_', ' ')}</b> → {e.otro} {e.valor ? <span className="muted">$ {fmt(e.valor)}</span> : null}
                {e.confianza && e.confianza !== 'verificado' && <span className="chip" style={{ marginLeft: 4 }}>{e.confianza}</span>}
                {e.detalle && <div className="muted">{String(e.detalle).slice(0, 140)}</div>}
                <Fuentes f={e.fuentes} />
              </div>
            ))}
          </div>
        ) : <div className="panel small muted">Haga clic en un nodo para ver sus conexiones. La forma indica el tipo (● persona, ⬢ partido, ▢ empresa, ◆ entidad) y el borde rojo, que es electo vigente.</div>}
      </div>
    </div>
  )
}
