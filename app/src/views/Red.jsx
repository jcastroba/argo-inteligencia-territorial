import { useEffect, useMemo, useRef, useState } from 'react'
import cytoscape from 'cytoscape'
import fcose from 'cytoscape-fcose'
import { useJSON, go, fmt } from '../lib/data.js'
import { hexPartido, FAMILIAS } from '../lib/familias.js'
import { useNotas } from './Bitacora.jsx'
import Fuentes from '../components/Fuentes.jsx'
import Avatar from '../components/Avatar.jsx'
import './Red.css'

cytoscape.use(fcose)

const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim() || '#999' // CSS not loaded yet: never an empty color
const SHAPE = { persona: 'ellipse', partido: 'round-hexagon', empresa: 'round-rectangle', entidad: 'diamond', medio: 'round-triangle', organizacion: 'round-octagon' }
const GLIFO = { persona: '●', partido: '⬢', empresa: '▢', entidad: '◆', medio: '▲', organizacion: '⯃' }
// rel: [line style, color token, label]. Money and contracts carry an arrow (source → target).
const REL = {
  militancia: ['solid', '--muted', 'militancia'], familiar: ['dashed', '--text', 'familiar'], contrato: ['solid', '--highlight-text', 'contrato'],
  vinculo_contrato: ['dotted', '--highlight-text', 'vínculo contractual'], financiacion: ['solid', '--ok', 'financiación'], aliado: ['solid', '--text', 'aliado'],
  padrino_politico: ['solid', '--primary', 'padrino político'], rival: ['dashed', '--accent', 'rival'], empleador: ['dotted', '--primary', 'empleador'],
  socio: ['solid', '--muted', 'socio'], medio_afin: ['dotted', '--muted', 'medio afín'], no_verificado: ['dashed', '--unverified', 'no verificado'],
  contratista: ['solid', '--highlight-text', 'contratista'], cargo: ['dotted', '--primary', 'cargo'],
}
const DIR = new Set(['contrato', 'financiacion', 'empleador', 'vinculo_contrato', 'contratista', 'cargo'])
const TIPO_LBL = { persona: 'personas', partido: 'partidos', empresa: 'empresas', entidad: 'entidades', medio: 'medios', organizacion: 'organizaciones' }
const relLbl = r => REL[r]?.[2] || String(r).replace(/_/g, ' ')

function style() {
  const text = css('--text'), surface = css('--surface'), accent = css('--accent')
  return [
    { selector: 'node', style: {
      shape: n => SHAPE[n.data('tipo')] || 'ellipse', 'background-color': 'data(fill)', 'border-width': 1, 'border-color': surface,
      width: 'data(size)', height: 'data(size)', label: '', 'font-family': 'Montserrat, sans-serif', 'font-size': 11, 'font-weight': 600,
      color: text, 'text-valign': 'bottom', 'text-margin-y': 4, 'text-background-color': surface, 'text-background-opacity': 0.9,
      'text-background-padding': 2, 'text-background-shape': 'roundrectangle', 'min-zoomed-font-size': 0, 'text-max-width': 140, 'text-wrap': 'ellipsis' } },
    // Labels are placed by etiquetar(): screen-constant size and no overlaps.
    { selector: 'node.lbl', style: { label: 'data(short)' } },
    { selector: 'node.hub', style: { 'font-weight': 700, 'z-index': 5 } },
    { selector: 'node[?electo]', style: { 'border-width': 3, 'border-color': accent } },
    { selector: 'node[tipo="empresa"]', style: { 'background-color': surface, 'border-color': css('--highlight-text'), 'border-width': 1.5 } },
    { selector: 'node[tipo="entidad"]', style: { 'background-color': css('--surface-2'), 'border-color': css('--primary'), 'border-width': 2 } },
    // Photos fill people; logos and coats of arms sit on white inside their shape. The border keeps the party color.
    { selector: 'node[foto]', style: { 'background-image': 'data(foto)', 'background-fit': 'cover', 'background-clip': 'node', 'border-width': 2.5, 'border-color': 'data(fill)' } },
    { selector: 'node[foto][tipo!="persona"]', style: { 'background-fit': 'contain', 'background-color': '#fff', 'background-width': '78%', 'background-height': '78%' } },
    { selector: 'node[foto][?electo]', style: { 'border-width': 3.5, 'border-color': accent } },
    // Straight edges: no bezier control points to compute on every frame.
    { selector: 'edge', style: { width: 'data(w)', 'curve-style': 'straight', opacity: 0.28, 'line-color': css('--muted'), 'arrow-scale': 0.6 } },
    ...Object.entries(REL).map(([r, [ls, c]]) => ({ selector: `edge[rel="${r}"]`, style: { 'line-style': ls, 'line-color': css(c), 'target-arrow-color': css(c) } })),
    { selector: 'edge.dir', style: { 'target-arrow-shape': 'triangle' } },
    { selector: 'edge.focus', style: { opacity: 0.95, 'z-index': 8 } },
    { selector: '.oculto', style: { display: 'none' } },
    { selector: '.dim', style: { opacity: 0.07 } },
    { selector: 'node.focus', style: { opacity: 1 } },
    // The route: thick accent line with the relation written on it; everything else fades.
    { selector: 'edge.path', style: { 'line-color': accent, 'target-arrow-color': accent, 'line-style': 'solid', width: 5, opacity: 1, 'z-index': 20,
      label: 'data(relLbl)', 'font-size': 10, 'font-weight': 700, color: accent, 'text-rotation': 'autorotate', 'text-background-color': surface,
      'text-background-opacity': 1, 'text-background-padding': 2, 'text-background-shape': 'roundrectangle' } },
    { selector: 'node.path', style: { 'border-color': accent, 'border-width': 5, opacity: 1, 'z-index': 20 } },
    { selector: 'node.path-end', style: { 'border-width': 7 } },
    { selector: ':selected', style: { 'border-color': accent, 'border-width': 4 } },
  ]
}

// Label placement by level of detail (Linkurious/Gephi practice): route, focus and hubs first, the rest once zoomed in;
// greedy, so a label that would overlap one already placed is skipped. Font stays ~11px on screen at any zoom.
function etiquetar(cy, base) {
  const z = cy.zoom(), w = cy.width(), h = cy.height(), cerca = z > base * 1.8, taken = [], out = []
  const prio = n => (n.hasClass('path') ? 4 : n.selected() ? 3 : n.hasClass('focus') ? 2 : n.hasClass('hub') ? 1 : 0)
  const cands = []
  cy.nodes().forEach(n => {
    if (n.hasClass('oculto') || n.hasClass('dim')) return
    const p = n.renderedPosition()
    if (p.x < -50 || p.y < -50 || p.x > w + 50 || p.y > h + 50) return
    const pr = prio(n)
    if (pr || cerca) cands.push([pr, n.data('deg'), n, p])
  })
  cands.sort((x, y) => y[0] - x[0] || y[1] - x[1])
  for (const [pr, , n, p] of cands) {
    const fs = pr ? 12 : 11, tw = Math.min(140, n.data('short').length * fs * 0.6) + 6
    const y0 = p.y + (n.data('size') * z) / 2 + 3, b = [p.x - tw / 2, y0, p.x + tw / 2, y0 + fs + 6]
    if (pr < 4 && taken.some(t => b[0] < t[2] && b[2] > t[0] && b[1] < t[3] && b[3] > t[1])) continue
    taken.push(b); out.push([n, fs])
    if (out.length > 90) break
  }
  cy.batch(() => {
    cy.nodes('.lbl').removeClass('lbl')
    for (const [n, fs] of out) n.addClass('lbl').style({ 'font-size': fs / z, 'text-margin-y': 3 / z, 'text-background-padding': 2 / z, 'text-max-width': 140 / z })
    cy.edges('.path').style({ 'font-size': 11 / z, 'text-background-padding': 2 / z })
  })
}

// Up to k shortest simple routes (Yen) over the visible graph, by number of links. `evitar`: nodes no route may cross.
function rutas(cy, s, t, k, evitar) {
  const adj = new Map()
  cy.edges().forEach(e => {
    if (e.hasClass('oculto')) return
    const a = e.data('source'), b = e.data('target')
    if (!adj.has(a)) adj.set(a, [])
    if (!adj.has(b)) adj.set(b, [])
    adj.get(a).push([b, e.id()]); adj.get(b).push([a, e.id()])
  })
  const bfs = (src, banN, banE) => {
    const prev = new Map([[src, null]]), q = [src]
    for (let i = 0; i < q.length; i++) {
      const u = q[i]
      if (u === t) break
      for (const [v, eid] of adj.get(u) || []) {
        if (prev.has(v) || banN.has(v) || banE.has(eid) || (evitar.has(v) && v !== t)) continue
        prev.set(v, [u, eid]); q.push(v)
      }
    }
    if (!prev.has(t)) return null
    const nodes = [t], edges = []
    for (let x = t; prev.get(x); x = prev.get(x)[0]) { edges.unshift(prev.get(x)[1]); nodes.unshift(prev.get(x)[0]) }
    return { nodes, edges }
  }
  const first = bfs(s, new Set(), new Set())
  if (!first) return []
  const A = [first], B = [], key = p => p.edges.join()
  while (A.length < k) {
    const last = A[A.length - 1]
    for (let i = 0; i < last.nodes.length - 1; i++) {
      const root = last.nodes.slice(0, i + 1), banE = new Set()
      for (const p of A) if (p.nodes.slice(0, i + 1).join() === root.join()) banE.add(p.edges[i])
      const spur = bfs(last.nodes[i], new Set(root.slice(0, -1)), banE)
      if (!spur) continue
      const cand = { nodes: [...root.slice(0, -1), ...spur.nodes], edges: [...last.edges.slice(0, i), ...spur.edges] }
      if (![...A, ...B].some(p => key(p) === key(cand))) B.push(cand)
    }
    if (!B.length) break
    B.sort((x, y) => x.edges.length - y.edges.length)
    A.push(B.shift())
  }
  return A
}

// Positions are computed once per graph and cached: filters only hide elements, they never re-run the layout.
const hash = s => { let h = 5381; for (let i = 0; i < s.length; i++) h = (h * 33) ^ s.charCodeAt(i); return (h >>> 0).toString(36) }
const lsGet = k => { try { return JSON.parse(localStorage.getItem(k)) } catch { return null } }
const lsSet = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)) } catch { /* private mode: layout again next time */ } }

export default function Red({ params }) {
  const red = useJSON('/data/red.json')
  const notas = useNotas()
  const fotos = useJSON('/data/fotos.json')
  const box = useRef(), modo = useRef({ fijo: null, ruta: false })
  const [cy, setCy] = useState(null)
  const [tipos, setTipos] = useState({ persona: true, partido: true, empresa: true, entidad: true, medio: true, organizacion: true })
  const [verNoVerif, setVerNoVerif] = useState(false)
  const [nucleo, setNucleo] = useState(false)
  const [sel, setSel] = useState(null)
  const [aTxt, setATxt] = useState(''), [bTxt, setBTxt] = useState('')
  const [evitarPartidos, setEvitarPartidos] = useState(false)
  const [ruta, setRuta] = useState({ lista: [], i: 0, msg: '' })

  // Unique display name per node for the typeahead (homonyms get their type).
  const nombres = useMemo(() => {
    if (!red) return { porNombre: new Map(), porId: new Map() }
    const cuenta = {}
    red.nodes.forEach(n => { cuenta[n.label] = (cuenta[n.label] || 0) + 1 })
    const porNombre = new Map(), porId = new Map()
    for (const n of red.nodes) {
      const s = cuenta[n.label] > 1 ? `${n.label} (${n.tipo})` : n.label
      porNombre.set(s.toLowerCase(), n.id); porId.set(n.id, s)
    }
    return { porNombre, porId }
  }, [red])

  const elements = useMemo(() => {
    if (!red || fotos === undefined) return null // wait for photos so the graph is built once
    const deg = {}
    red.edges.forEach(e => { deg[e.source] = (deg[e.source] || 0) + 1; deg[e.target] = (deg[e.target] || 0) + 1 })
    const hubs = new Set([...red.nodes].sort((x, y) => (deg[y.id] || 0) - (deg[x.id] || 0)).slice(0, 30).map(n => n.id))
    return [
      ...red.nodes.map(n => ({ classes: hubs.has(n.id) || n.tipo === 'partido' ? 'hub' : '', data: { ...n, deg: deg[n.id] || 0, ...(fotos?.[n.id] && { foto: fotos[n.id].src }), short: n.label.length > 26 ? n.label.slice(0, 24) + '…' : n.label,
        fill: n.tipo === 'persona' || n.tipo === 'partido' ? (n.partido ? hexPartido(n.partido) : FAMILIAS.otros.hex) : '#ccc',
        size: n.tipo === 'partido' ? 30 + Math.min(30, Math.sqrt(deg[n.id] || 0) * 3) : n.tipo === 'persona' ? 14 + Math.min(34, Math.sqrt(n.votos || 0) / 14 + Math.sqrt(deg[n.id] || 0) * 4) : 12 + Math.min(20, Math.sqrt(deg[n.id] || 0) * 5) } })),
      ...red.edges.map(e => ({ classes: DIR.has(e.rel) ? 'dir' : '', data: { ...e, relLbl: relLbl(e.rel), w: e.valor ? Math.min(8, 1 + Math.log10(e.valor + 1) / 2) : e.rel === 'aliado' ? 3 : 1.5 } })),
    ]
  }, [red, fotos])

  // Build the graph once. Cached positions → 'preset' (instant); otherwise fcose once and cache.
  useEffect(() => {
    if (!box.current || !elements) return
    const lento = devicePixelRatio > 1 && (navigator.hardwareConcurrency || 8) <= 4
    const c = cytoscape({ container: box.current, elements, style: style(), minZoom: 0.05, maxZoom: 4,
      textureOnViewport: false, hideEdgesOnViewport: false, motionBlur: false, pixelRatio: lento ? 1 : 'auto' })
    const key = 'red-pos-' + hash(elements.map(e => e.data.id).join())
    const pos = lsGet(key)
    const t0 = performance.now()
    if (pos && c.nodes().every(n => pos[n.id()])) {
      c.layout({ name: 'preset', positions: n => ({ x: pos[n.id()][0], y: pos[n.id()][1] }), fit: false }).run()
    } else {
      // Leaves sit close to their hub; links between hubs get long, so clusters separate and labels have room.
      const leaf = e => Math.min(e.source().data('deg'), e.target().data('deg')) <= 1
      c.layout({ name: 'fcose', quality: 'default', animate: false, randomize: true, numIter: 2500, nodeDimensionsIncludeLabels: false,
        nodeRepulsion: () => 60000, idealEdgeLength: e => (leaf(e) ? 55 : 150 + 8 * Math.sqrt(Math.max(e.source().data('deg'), e.target().data('deg')))),
        edgeElasticity: e => (leaf(e) ? 0.6 : 0.2), nodeSeparation: 120, gravity: 0.12, gravityRange: 4, tile: true, packComponents: true, fit: false }).run()
      lsSet(key, Object.fromEntries(c.nodes().map(n => [n.id(), [Math.round(n.position('x')), Math.round(n.position('y'))]])))
    }
    c.scratch('layoutMs', Math.round(performance.now() - t0))
    c.fit(undefined, 30)
    const base = c.zoom()
    c.scratch('base', base)
    // Relabel once the viewport settles, not on every zoom frame.
    let tmr = 0
    const relabel = () => { clearTimeout(tmr); tmr = setTimeout(() => etiquetar(c, base), 120) }
    c.on('viewport', relabel)
    c.on('relabel', () => etiquetar(c, base))
    const m = modo.current
    const limpiar = () => c.batch(() => c.elements().removeClass('dim focus'))
    const enfocar = n => c.batch(() => { c.elements().removeClass('focus').addClass('dim'); n.closedNeighborhood().removeClass('dim').addClass('focus') })
    // Hover intent: sweeping across nodes must not dim and undim the whole graph on every crossing.
    // Highlight after a short dwell; on leaving, wait so a gap between nodes does not flash the graph back.
    let hov = 0, visto = null
    const hover = n => {
      clearTimeout(hov)
      hov = setTimeout(() => {
        if (m.fijo || m.ruta) { visto = null; return }
        if (n === visto) return
        visto = n; n ? enfocar(n) : limpiar(); etiquetar(c, base)
      }, n ? 120 : 250)
    }
    c.on('mouseover', 'node', e => hover(e.target))
    c.on('mouseout', 'node', () => hover(null))
    c.on('tap', 'node', e => {
      clearTimeout(hov); visto = null
      const n = m.fijo = e.target
      if (!m.ruta) { limpiar(); enfocar(n) }
      setSel({ node: n.data(), edges: n.connectedEdges(':visible').map(x => ({ ...x.data(), otro: (x.source().id() === n.id() ? x.target() : x.source()).data('label') })) })
      etiquetar(c, base)
    })
    c.on('tap', e => { if (e.target === c) { clearTimeout(hov); visto = null; m.fijo = null; if (!m.ruta) limpiar(); setSel(null); etiquetar(c, base) } })
    // Theme switch: restyle in place, no rebuild.
    const obs = new MutationObserver(() => c.style(style()))
    obs.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] })
    etiquetar(c, base)
    setCy(c)
    return () => { clearTimeout(tmr); clearTimeout(hov); obs.disconnect(); c.destroy(); setCy(null) }
  }, [elements])

  // Filters hide and show; positions stay put.
  useEffect(() => {
    if (!cy) return
    cy.batch(() => {
      cy.remove('edge[rel="no_verificado"]')
      if (verNoVerif) for (const n of notas.filter(n => !n.verificado && n.actores?.length >= 2))
        for (let i = 1; i < n.actores.length; i++)
          if (cy.getElementById(n.actores[0]).nonempty() && cy.getElementById(n.actores[i]).nonempty())
            cy.add({ group: 'edges', data: { id: `nv-${n.id}-${i}`, source: n.actores[0], target: n.actores[i], rel: 'no_verificado', relLbl: 'no verificado', w: 1.5, detalle: n.texto, confianza: 'no verificado', fuentes: [] } })
      const ver = new Set(cy.nodes().filter(n => tipos[n.data('tipo')] ?? true).map(n => n.id()))
      const vis = e => ver.has(e.data('source')) && ver.has(e.data('target'))
      if (nucleo) { // 7 in 10 nodes hang from a single link; "solo núcleo" hides them to read the structure.
        const deg = {}
        cy.edges().filter(vis).forEach(e => { deg[e.data('source')] = (deg[e.data('source')] || 0) + 1; deg[e.data('target')] = (deg[e.data('target')] || 0) + 1 })
        for (const id of [...ver]) if ((deg[id] || 0) <= 1) ver.delete(id)
      }
      cy.nodes().forEach(n => { n.toggleClass('oculto', !ver.has(n.id())) })
      cy.edges().forEach(e => { e.toggleClass('oculto', !vis(e)) })
    })
    setRuta(r => (r.lista.length ? { lista: [], i: 0, msg: 'Los filtros cambiaron: busque la ruta de nuevo.' } : r))
    cy.emit('relabel')
  }, [cy, tipos, nucleo, verNoVerif, notas])

  // Deep link: #/red?foco=<id>
  useEffect(() => {
    if (!cy || !params.foco) return
    const n = cy.getElementById(params.foco)
    if (n.nonempty()) { cy.elements().unselect(); n.select(); n.emit('tap'); cy.animate({ center: { eles: n }, zoom: Math.max(1.4, cy.scratch('base') * 2) }, { duration: 400 }) }
  }, [cy, params.foco])

  // Paint the chosen route.
  const actual = ruta.lista[ruta.i]
  useEffect(() => {
    if (!cy) return
    modo.current.ruta = !!actual
    cy.batch(() => {
      cy.elements().removeClass('path path-end dim focus')
      if (!actual) return
      const byId = ids => cy.collection(ids.map(id => cy.getElementById(id)))
      cy.elements().addClass('dim')
      byId([...actual.nodes, ...actual.edges]).removeClass('dim').addClass('path')
      byId([actual.nodes[0], actual.nodes.at(-1)]).addClass('path-end')
    })
    if (actual) cy.animate({ fit: { eles: cy.$('.path'), padding: 70 } }, { duration: 400, complete: () => cy.emit('relabel') })
    else cy.emit('relabel')
  }, [cy, actual])

  const idDe = s => nombres.porNombre.get(s.trim().toLowerCase())
  const buscar = (evitar = evitarPartidos) => {
    if (!cy) return
    const a = idDe(aTxt), b = idDe(bTxt)
    if (!a || !b) return setRuta({ lista: [], i: 0, msg: 'Elija A y B de la lista de sugerencias.' })
    if (a === b) return setRuta({ lista: [], i: 0, msg: 'A y B son el mismo actor.' })
    const oculto = [a, b].find(id => cy.getElementById(id).hasClass('oculto'))
    if (oculto) return setRuta({ lista: [], i: 0, msg: `${nombres.porId.get(oculto)} está oculto por los filtros.` })
    const ban = new Set(evitar ? cy.nodes('[tipo="partido"]').map(n => n.id()) : [])
    const lista = rutas(cy, a, b, 3, ban)
    setRuta({ lista, i: 0, msg: lista.length ? '' : `No hay ruta con los filtros actuales${evitar ? ' sin pasar por partidos' : ''}.` })
  }
  const limpiarRuta = () => { setRuta({ lista: [], i: 0, msg: '' }); setATxt(''); setBTxt('') }
  const irA = id => { const n = cy?.getElementById(id); if (n?.nonempty()) { cy.elements().unselect(); n.select(); n.emit('tap'); cy.animate({ center: { eles: n } }, { duration: 300 }) } }

  if (red === undefined) return <div className="empty">Cargando red…</div>
  if (!red?.nodes?.length) return <div className="empty">La red se construye desde los perfiles de actores.</div>

  const pasos = actual && actual.nodes.map((id, i) => {
    if (!i) return { id }
    const e = cy.getElementById(actual.edges[i - 1])
    // Directed relations say who gives to whom, by step number.
    return { id, rel: e.data('relLbl'), dir: !DIR.has(e.data('rel')) ? '' : e.data('source') === id ? ` (${i + 1} → ${i})` : ` (${i} → ${i + 1})` }
  })

  return (
    <div className="graph-layout red">
      <div style={{ display: 'flex', flexDirection: 'column', gap: 8, minHeight: 0 }}>
        <div className="row small">
          {Object.keys(tipos).map(t => (
            <label key={t} className="row"><input type="checkbox" checked={tipos[t]} onChange={e => setTipos({ ...tipos, [t]: e.target.checked })} /> {TIPO_LBL[t] || t}</label>
          ))}
          <label className="row" title="Vínculos de la Bitácora sin fuente pública"><input type="checkbox" checked={verNoVerif} onChange={e => setVerNoVerif(e.target.checked)} /> mostrar no verificado</label>
          <label className="row" title="Oculta los nodos con una sola conexión"><input type="checkbox" checked={nucleo} onChange={e => setNucleo(e.target.checked)} /> solo núcleo</label>
          <button className="btn ghost" onClick={() => cy?.animate({ fit: { eles: cy.elements(':visible'), padding: 30 } }, { duration: 300 })}>Encuadrar</button>
        </div>
        <div ref={box} className="cy" style={{ flex: 1 }} />
      </div>
      <div className="side-panel">
        <form className="panel grid" onSubmit={e => { e.preventDefault(); buscar() }}>
          <p className="eyebrow">¿Cómo se conecta A con B?</p>
          <datalist id="red-nombres">{[...nombres.porId].map(([id, s]) => <option key={id} value={s}>{red.nodes.find(n => n.id === id)?.tipo}</option>)}</datalist>
          <input list="red-nombres" value={aTxt} onChange={e => setATxt(e.target.value)} placeholder="Actor A: escriba un nombre" aria-label="Actor A" />
          <input list="red-nombres" value={bTxt} onChange={e => setBTxt(e.target.value)} placeholder="Actor B: escriba un nombre" aria-label="Actor B" />
          <label className="row small" title="Las rutas por un partido suelen ser triviales: miles de militantes comparten partido">
            <input type="checkbox" style={{ width: 'auto' }} checked={evitarPartidos} onChange={e => { setEvitarPartidos(e.target.checked); if (ruta.lista.length) buscar(e.target.checked) }} /> evitar pasar por partidos
          </label>
          <div className="row">
            <button className="btn" disabled={!aTxt || !bTxt}>Buscar ruta</button>
            {(ruta.lista.length > 0 || aTxt || bTxt || ruta.msg) && <button type="button" className="btn ghost" onClick={limpiarRuta}>Limpiar</button>}
          </div>
          {ruta.msg && <p className="small">{ruta.msg}</p>}
          {actual && <>
            {ruta.lista.length > 1 && (
              <div className="row small" role="tablist" aria-label="Rutas alternativas">
                {ruta.lista.map((r, i) => (
                  <button key={i} type="button" role="tab" aria-selected={i === ruta.i} className={i === ruta.i ? 'btn' : 'btn ghost'} onClick={() => setRuta({ ...ruta, i })}>
                    Ruta {i + 1} · {r.edges.length} {r.edges.length === 1 ? 'paso' : 'pasos'}
                  </button>
                ))}
              </div>
            )}
            <p className="small"><b>{actual.edges.length}</b> {actual.edges.length === 1 ? 'grado' : 'grados'} de separación</p>
            <ol className="small" style={{ margin: 0, paddingLeft: 0, listStyle: 'none', display: 'grid', gap: 2 }}>
              {pasos.map((p, i) => (
                <li key={p.id}>
                  {p.rel && <div className="muted" style={{ paddingLeft: 26, color: 'var(--accent)', fontWeight: 600 }}>↓ {p.rel}<span className="muted" style={{ fontWeight: 400 }}>{p.dir}</span></div>}
                  <button type="button" onClick={() => irA(p.id)} title="Centrar en el mapa"
                    style={{ all: 'unset', cursor: 'pointer', display: 'flex', gap: 6, alignItems: 'center', fontWeight: i === 0 || i === pasos.length - 1 ? 700 : 500 }}>
                    <span className="chip" style={{ minWidth: 14, textAlign: 'center', padding: '2px 5px' }}>{i + 1}</span>
                    {nombres.porId.get(p.id)} <span className="muted">{GLIFO[cy.getElementById(p.id).data('tipo')]}</span>
                  </button>
                </li>
              ))}
            </ol>
          </>}
        </form>
        {sel ? (
          <div className="panel">
            <div className="row" style={{ flexWrap: 'nowrap', alignItems: 'flex-start' }}>
              <Avatar id={sel.node.id} nombre={sel.node.label} size={64} color={sel.node.fill === '#ccc' ? 'var(--primary)' : sel.node.fill} logo={sel.node.tipo !== 'persona'} credito />
              <div><p className="eyebrow">{TIPO_LBL[sel.node.tipo]?.replace(/s$/, '').replace(/ione$/, 'ión').replace(/de$/, 'd') || sel.node.tipo}</p><h3>{sel.node.label}</h3></div>
            </div>
            {sel.node.partido && <p className="small muted">{sel.node.partido}</p>}
            <div className="row" style={{ marginTop: 8 }}>
              {sel.node.tipo === 'persona' && <button className="btn ghost" onClick={() => go('actores', { id: sel.node.id })}>Abrir perfil</button>}
              <button className="btn ghost" onClick={() => setATxt(nombres.porId.get(sel.node.id))}>Ruta desde aquí</button>
              <button className="btn ghost" onClick={() => setBTxt(nombres.porId.get(sel.node.id))}>Ruta hasta aquí</button>
            </div>
            <p className="small" style={{ marginTop: 12 }}><b>{sel.edges.length}</b> conexiones</p>
            {sel.edges.slice(0, 40).map(e => (
              <div key={e.id} className="small" style={{ marginBottom: 6 }}>
                <b>{e.relLbl}</b> → {e.otro} {e.valor ? <span className="muted">$ {fmt(e.valor)}</span> : null}
                {e.confianza && e.confianza !== 'verificado' && <span className="chip" style={{ marginLeft: 4 }}>{e.confianza}</span>}
                {e.detalle && <div className="muted">{String(e.detalle).slice(0, 140)}</div>}
                <Fuentes f={e.fuentes} />
              </div>
            ))}
          </div>
        ) : <div className="panel small muted">Haga clic en un nodo para ver sus conexiones y trazar rutas desde o hasta él.</div>}
        <details className="panel small" open>
          <summary style={{ cursor: 'pointer', fontWeight: 700 }}>Leyenda</summary>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2px 12px', marginTop: 8 }}>
            {Object.entries(GLIFO).map(([t, g]) => <span key={t}><span aria-hidden="true" style={{ display: 'inline-block', width: 18 }}>{g}</span>{{ organizacion: 'organización' }[t] || t}</span>)}
          </div>
          <p className="muted" style={{ margin: '6px 0' }}>Borde rojo grueso: electo vigente. Foto o logo cuando hay fuente.</p>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2px 12px' }}>
            {Object.entries(REL).filter(([r]) => r !== 'medio_afin' && r !== 'socio' && r !== 'contratista').map(([r, [ls, c, lbl]]) => (
              <span key={r} className="row" style={{ flexWrap: 'nowrap', gap: 6 }}>
                <svg width="28" height="8" aria-hidden="true" style={{ flex: 'none' }}>
                  <line x1="0" y1="4" x2="28" y2="4" stroke={`var(${c})`} strokeWidth={r === 'aliado' ? 3 : 2} strokeDasharray={ls === 'dashed' ? '6 3' : ls === 'dotted' ? '2 3' : undefined} />
                </svg>{lbl}{DIR.has(r) && ' →'}
              </span>
            ))}
          </div>
          <p className="muted" style={{ margin: '6px 0 0' }}>Flecha: sentido del dinero o del contrato. Ruta trazada: línea roja gruesa con la relación escrita.</p>
        </details>
      </div>
    </div>
  )
}
