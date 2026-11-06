import { useEffect, useMemo, useRef, useState } from 'react'
import cytoscape from 'cytoscape'
import fcose from 'cytoscape-fcose'
import { useJSON, go, fmt } from '../lib/data.js'
import { hexPartido, FAMILIAS } from '../lib/familias.js'
import { useNotas } from './Bitacora.jsx'
import Fuentes from '../components/Fuentes.jsx'
import Avatar from '../components/Avatar.jsx'

cytoscape.use(fcose)

const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim()
const SHAPE = { persona: 'ellipse', partido: 'round-hexagon', empresa: 'round-rectangle', entidad: 'diamond', medio: 'round-triangle', organizacion: 'round-octagon' }
const REL_STYLE = {
  militancia: ['solid', null], familiar: ['dashed', '--text'], contrato: ['solid', '--highlight-text'],
  vinculo_contrato: ['dotted', '--highlight-text'], financiacion: ['solid', '--ok'], aliado: ['double', '--text'],
  padrino_politico: ['double', '--primary'], rival: ['dashed', '--accent'], empleador: ['dotted', '--primary'],
  socio: ['solid', '--muted'], medio_afin: ['dotted', '--muted'], no_verificado: ['dashed', '--unverified'],
}

// Readability rules borrowed from Kumu/Linkurious/Gephi practice: labels by level of detail (hubs always,
// the rest on zoom or focus), quiet edges until a node is focused, and room for labels in the layout.
function style() {
  const text = css('--text'), surface = css('--surface')
  return [
    { selector: 'node', style: {
      shape: n => SHAPE[n.data('tipo')] || 'ellipse', 'background-color': n => n.data('fill'), 'border-width': 1, 'border-color': surface,
      width: n => n.data('size'), height: n => n.data('size'), label: '', 'font-family': 'Montserrat, sans-serif', 'font-size': 11, 'font-weight': 600,
      color: text, 'text-valign': 'bottom', 'text-margin-y': 4, 'text-background-color': surface, 'text-background-opacity': 0.85,
      'text-background-padding': 2, 'text-background-shape': 'roundrectangle', 'min-zoomed-font-size': 7, 'text-max-width': 120, 'text-wrap': 'ellipsis' } },
    { selector: 'node.hub, node.lbl, node.focus, node.path, node:selected', style: { label: 'data(short)' } },
    { selector: 'node.hub', style: { 'font-size': 12, 'font-weight': 700, 'z-index': 5 } },
    { selector: 'node[tipo="empresa"], node[tipo="entidad"], node[tipo="medio"]', style: { 'font-size': 9, 'font-weight': 400 } },
    { selector: 'node[?electo]', style: { 'border-width': 3, 'border-color': css('--accent') } },
    { selector: 'node[tipo="empresa"]', style: { 'background-color': surface, 'border-color': css('--highlight-text'), 'border-width': 1.5 } },
    { selector: 'node[tipo="entidad"]', style: { 'background-color': css('--surface-2'), 'border-color': css('--primary'), 'border-width': 2 } },
    // Photos fill people; logos and coats of arms sit on white inside their shape. The border keeps the party color.
    { selector: 'node[foto]', style: { 'background-image': 'data(foto)', 'background-fit': 'cover', 'background-clip': 'node', 'border-width': 2.5, 'border-color': n => n.data('fill') } },
    { selector: 'node[foto][tipo!="persona"]', style: { 'background-fit': 'contain', 'background-color': '#fff', 'background-width': '78%', 'background-height': '78%' } },
    { selector: 'node[foto][?electo]', style: { 'border-width': 3.5, 'border-color': css('--accent') } },
    { selector: 'edge', style: {
      width: e => e.data('w'), 'line-color': e => e.data('color'), 'line-style': e => e.data('ls'), 'curve-style': 'bezier', opacity: 0.28,
      'target-arrow-shape': e => (['contrato', 'financiacion', 'empleador', 'vinculo_contrato'].includes(e.data('rel')) ? 'triangle' : 'none'),
      'target-arrow-color': e => e.data('color'), 'arrow-scale': 0.6 } },
    { selector: 'edge.focus', style: { opacity: 0.95, 'z-index': 8 } },
    { selector: '.dim', style: { opacity: 0.08, 'text-opacity': 0 } },
    { selector: '.path', style: { 'line-color': css('--accent'), 'target-arrow-color': css('--accent'), width: 4, opacity: 1, 'z-index': 9 } },
    { selector: 'node.path', style: { 'border-color': css('--accent'), 'border-width': 4 } },
    { selector: ':selected', style: { 'border-color': css('--accent'), 'border-width': 4 } },
  ]
}

export default function Red({ params }) {
  const red = useJSON('/data/red.json')
  const notas = useNotas()
  const fotos = useJSON('/data/fotos.json')
  const box = useRef(), cyRef = useRef()
  const [tipos, setTipos] = useState({ persona: true, partido: true, empresa: true, entidad: true, medio: true, organizacion: true })
  const [verNoVerif, setVerNoVerif] = useState(false)
  const [nucleo, setNucleo] = useState(false)
  const [sel, setSel] = useState(null)
  const [a, setA] = useState(''), [b, setB] = useState('')
  const [msg, setMsg] = useState('')

  const elements = useMemo(() => {
    if (!red || fotos === undefined) return [] // wait for photos so the layout runs once
    const nodes = red.nodes.filter(n => tipos[n.tipo] ?? true)
    const ids = new Set(nodes.map(n => n.id))
    const deg = {}
    const edges = [...red.edges]
    if (verNoVerif) for (const n of notas.filter(n => !n.verificado && n.actores?.length >= 2))
      for (let i = 1; i < n.actores.length; i++)
        edges.push({ id: `nv-${n.id}-${i}`, source: n.actores[0], target: n.actores[i], rel: 'no_verificado', detalle: n.texto, confianza: 'no verificado', fuentes: [] })
    let es = edges.filter(e => ids.has(e.source) && ids.has(e.target))
    es.forEach(e => { deg[e.source] = (deg[e.source] || 0) + 1; deg[e.target] = (deg[e.target] || 0) + 1 })
    // 7 in 10 nodes hang from a single link; "solo núcleo" hides them to read the structure.
    const vis = nucleo ? nodes.filter(n => (deg[n.id] || 0) > 1) : nodes
    if (nucleo) { const v = new Set(vis.map(n => n.id)); es = es.filter(e => v.has(e.source) && v.has(e.target)) }
    const hubs = new Set([...vis].sort((x, y) => (deg[y.id] || 0) - (deg[x.id] || 0)).slice(0, 30).map(n => n.id))
    return [
      ...vis.map(n => ({ classes: hubs.has(n.id) || n.tipo === 'partido' ? 'hub' : '', data: { ...n, deg: deg[n.id] || 0, ...(fotos?.[n.id] && { foto: fotos[n.id].src }), short: n.label.length > 26 ? n.label.slice(0, 24) + '…' : n.label,
        fill: n.tipo === 'persona' || n.tipo === 'partido' ? (n.partido ? hexPartido(n.partido) : FAMILIAS.otros.hex) : '#ccc',
        size: n.tipo === 'partido' ? 30 + Math.min(30, Math.sqrt(deg[n.id] || 0) * 3) : n.tipo === 'persona' ? 14 + Math.min(34, Math.sqrt(n.votos || 0) / 14 + Math.sqrt(deg[n.id] || 0) * 4) : 12 + Math.min(20, Math.sqrt(deg[n.id] || 0) * 5) } })),
      ...es.map(e => {
        const [ls, c] = REL_STYLE[e.rel] || ['solid', '--muted']
        return { data: { ...e, ls, color: c ? css(c) : '#999', w: e.valor ? Math.min(8, 1 + Math.log10(e.valor + 1) / 2) : e.rel === 'aliado' ? 3 : 1.5 } }
      }),
    ]
  }, [red, tipos, verNoVerif, notas, nucleo, fotos])

  useEffect(() => {
    if (!box.current || !elements.length) return
    const cy = cytoscape({ container: box.current, elements, style: style(), wheelSensitivity: 0.3, minZoom: 0.05, maxZoom: 4 })
    // Leaves sit close to their hub; links between hubs get long, so clusters separate and labels have room.
    const leaf = e => Math.min(e.source().data('deg'), e.target().data('deg')) <= 1
    cy.layout({ name: 'fcose', quality: 'proof', animate: false, randomize: true, numIter: 4000, nodeDimensionsIncludeLabels: true,
      nodeRepulsion: () => 60000, idealEdgeLength: e => (leaf(e) ? 55 : 150 + 8 * Math.sqrt(Math.max(e.source().data('deg'), e.target().data('deg')))),
      edgeElasticity: e => (leaf(e) ? 0.6 : 0.2), nodeSeparation: 120, gravity: 0.12, gravityRange: 4, tile: true, packComponents: true }).run()
    cy.fit(undefined, 30)
    // Labels for everyone once the user zooms in to ~2.2× the overview.
    const base = cy.zoom()
    // Hub labels keep ~11px on screen when zoomed out; normal size once zoomed in.
    let raf = 0
    const hubFont = () => { raf = 0; const z = cy.zoom(); cy.style().selector('node.hub').style({ 'font-size': Math.max(12, 11 / z), 'min-zoomed-font-size': 0, 'text-max-width': Math.max(120, 110 / z) }).update() }
    hubFont()
    cy.on('zoom', () => {
      if (!raf) raf = requestAnimationFrame(hubFont)
      const z = cy.zoom() > base * 2.2; if (z !== cy.scratch('lbl')) { cy.scratch('lbl', z); cy.nodes().toggleClass('lbl', z) }
    })
    let fijo = null
    const enfocar = n => { cy.elements().removeClass('focus').addClass('dim'); n.closedNeighborhood().removeClass('dim').addClass('focus') }
    const limpiar = () => cy.elements().removeClass('dim focus path')
    cy.on('mouseover', 'node', e => { if (!fijo) enfocar(e.target) })
    cy.on('mouseout', 'node', () => { if (!fijo) limpiar() })
    cy.on('tap', 'node', e => {
      const n = fijo = e.target
      limpiar(); enfocar(n)
      setSel({ node: n.data(), edges: n.connectedEdges().map(x => ({ ...x.data(), otro: (x.source().id() === n.id() ? x.target() : x.source()).data('label') })) })
    })
    cy.on('tap', e => { if (e.target === cy) { fijo = null; limpiar(); setSel(null) } })
    cyRef.current = cy
    if (params.foco) {
      const n = cy.getElementById(params.foco)
      if (n.nonempty()) { n.select(); n.emit('tap'); cy.animate({ center: { eles: n }, zoom: 1.4 }, { duration: 400 }) }
    }
    return () => { cancelAnimationFrame(raf); cy.destroy() }
  }, [elements, params.foco])

  const camino = () => {
    const cy = cyRef.current; if (!cy) return
    cy.elements().removeClass('dim path focus')
    const r =cy.elements().aStar({ root: cy.getElementById(a), goal: cy.getElementById(b) })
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
          <label className="row" title="Oculta los nodos con una sola conexión"><input type="checkbox" checked={nucleo} onChange={e => setNucleo(e.target.checked)} /> solo núcleo</label>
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
            <div className="row" style={{ flexWrap: 'nowrap', alignItems: 'flex-start' }}>
              <Avatar id={sel.node.id} nombre={sel.node.label} size={64} color={sel.node.fill === '#ccc' ? 'var(--primary)' : sel.node.fill} logo={sel.node.tipo !== 'persona'} credito />
              <div><p className="eyebrow">{sel.node.tipo}</p><h3>{sel.node.label}</h3></div>
            </div>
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
