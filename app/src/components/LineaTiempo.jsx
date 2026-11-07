import { useEffect, useMemo, useRef, useState } from 'react'
import { useJSON } from '../lib/data.js'
import { FAMILIAS, textoSobre } from '../lib/familias.js'

// Horizontal timeline: one glance at a territory's political past. Pulse of the left vote on top, the time axis in
// the middle with arrow callouts on turning points, and below it the mayors / governors by term, Concejo seats and
// own deputies. Fixed light palette (a "paper" figure) so the on-screen chart and the PNG/print export are the same.
const C = { tinta: '#1B1B1F', gris: '#6B6B76', reja: '#E8E1D6', eje: '#22427B', papel: '#FFFFFF', izq: '#CC79A7', der: '#56B4E9', centro: '#E69F00', nd: '#B9B4AA', rojo: '#CE1F44' }
const LADO = { izquierda: C.izq, derecha: C.der, centro: C.centro }
const W = 1100, L = 118, R = 24
const T0 = Date.UTC(2018, 0, 1), T1 = Date.UTC(2028, 0, 1)
const x = f => L + ((typeof f === 'number' ? f : Date.parse(f)) - T0) / (T1 - T0) * (W - L - R)
const anioX = y => x(Date.UTC(y, 0, 1))
const Y = { notasArriba: 14, pulso0: 92, pulso1: 196, eje: 222, pres: 240, alc: 306, gob: 352, conc: 394, asam: 432, notasAbajo: 464 }
const H = 588
const CLAVE = { izquierda: 'izq', centro: 'cen', derecha: 'der' }
const PARTICULAS = new Set(['De', 'La', 'Del', 'Los'])
// Surname for compact labels: 'Gustavo Francisco Petro Urrego' → Petro, 'Abelardo De La Espriella' → De La Espriella.
const apellido = n => { const t = String(n || '').split(' '); return t.length >= 4 && PARTICULAS.has(t[1]) ? t.slice(1).join(' ') : t.length >= 4 ? t[2] : t[1] || t[0] }
const miles = v => Number(v || 0).toLocaleString('es-CO')
const corto = (s = '', n = 30) => (s.length > n ? s.slice(0, n - 1) + '…' : s)
const nombreCorto = s => { const t = String(s || '').split(' '); return t.length >= 4 ? `${t[0]} ${t[2]}` : t.length === 3 ? `${t[0]} ${t[1]}` : s }
const famHex = f => FAMILIAS[f]?.hex || C.nd
const pctTxt = v => v == null ? '—' : `${Math.round(v * 100)}%`

// Turning points worth an arrow: giros, strong moves (≥15 pp) and people elected from the territory.
function notas(hitos, contiendas) {
  const punto = e => contiendas.find(c => c.e === e && c.c !== 'gobernador')
  const out = []
  for (const h of hitos) {
    const tras = h.titulo.replace(/^\d{4} · /, '')
    const [corp, resto = ''] = tras.split(': ')
    if (h.tipo === 'giro') {
      const lado = resto.match(/gana la (\w+)/)?.[1]
      const p = punto(h.eleccion)
      out.push({ h, arriba: true, color: LADO[lado] || C.rojo, l1: `Giro a la ${lado}`, l2: `${corp} ${h.fecha.slice(0, 4)}`, fx: h.fecha, fy: corp === 'Gobernación' ? Y.gob : p?.[CLAVE[lado]] != null ? Y.pulso1 - p[CLAVE[lado]] * (Y.pulso1 - Y.pulso0) : Y.eje, peso: 3 })
    } else if ((h.tipo === 'crecimiento' || h.tipo === 'caida') && Math.abs(h.valor || 0) >= 0.15 && !/participación/.test(resto)) {
      out.push({ h, arriba: true, color: h.tipo === 'crecimiento' ? '#1B7F4C' : '#A8661F', l1: corto(resto.replace(/^\w/, m => m.toUpperCase()), 30), l2: `${corp} ${h.fecha.slice(0, 4)}`, fx: h.fecha, fy: Y.eje, peso: Math.abs(h.valor) })
    } else if (h.tipo === 'electo_territorio') {
      const quien = resto.match(/^(\d+) elegidos/) ? `${resto.match(/^(\d+)/)[1]} elegidos de aquí` : nombreCorto(resto.split(' (')[0])
      out.push({ h, arriba: false, color: '#5B3A8E', l1: `${corp}: ${corto(quien, 22)}`, l2: `electo ${h.fecha.slice(0, 4)}`, fx: h.fecha, fy: Y.eje, peso: 2 })
    }
  }
  // Keep the strongest few per side, then stack them in rows so boxes never overlap.
  const top = lado => out.filter(n => n.arriba === lado).sort((a, b) => b.peso - a.peso).slice(0, lado ? 6 : 4).sort((a, b) => Date.parse(a.fx) - Date.parse(b.fx))
  for (const grupo of [top(true), top(false)]) {
    const fin = []
    for (const n of grupo) {
      n.w = Math.max(n.l1.length, n.l2.length) * 6.1 + 14
      n.bx = Math.min(W - R - n.w, Math.max(L, x(n.fx) - n.w / 2))
      let fila = fin.findIndex(f => f < n.bx - 6)
      if (fila < 0) fila = fin.length
      fin[fila] = n.bx + n.w; n.fila = fila
    }
  }
  return [...top(true), ...top(false)].filter(n => n.fila < 2) // two rows fit above the pulse and below the lanes
}

// Winner's % next to each pulse point: above if free, else below, else further out; dropped if all collide (the
// point's tooltip still has it). Rounds of the same year sit a few px apart, so a fixed offset made them overlap.
function rotulosPulso(pulso) {
  const usados = [], py = v => Y.pulso1 - v * (Y.pulso1 - Y.pulso0)
  return pulso.flatMap(c => {
    const v = c.lado && c[CLAVE[c.lado]]
    if (v == null || v === false) return []
    const anchor = c.e.endsWith('_1v') ? 'end' : c.e.endsWith('_2v') ? 'start' : 'middle'
    const tx = x(c.f) + (anchor === 'end' ? -6 : anchor === 'start' ? 6 : 0), x0 = anchor === 'end' ? tx - 20 : anchor === 'start' ? tx : tx - 10
    for (const dy of [-8, 15, -19, 26]) {
      const y = py(v) + dy
      if (usados.some(u => Math.abs(u.x0 - x0) < 21 && Math.abs(u.y - y) < 11)) continue
      usados.push({ x0, y })
      return [{ k: c.e + c.c, x: tx, y, anchor, t: pctTxt(v) }]
    }
    return []
  })
}

export function BotonLineaTiempo({ dane, nombre }) {
  const [abierta, setAbierta] = useState(false)
  if (!dane) return null
  return <>
    <button className="btn ghost" onClick={() => setAbierta(!abierta)}>Línea de tiempo</button>
    {abierta && <LineaTiempo dane={dane} nombre={nombre} onClose={() => setAbierta(false)} />}
  </>
}

export default function LineaTiempo({ dane, nombre, onClose }) {
  const data = useJSON(`/data/hitos/${dane}.json`)
  const [pos, setPos] = useState({ x: Math.max(8, innerWidth - 1150), y: 64 })
  const [detalle, setDetalle] = useState(false)
  const drag = useRef(null), svgRef = useRef(null)
  const titulo = `Línea de tiempo · ${data?.n || nombre || dane}`
  const s = data?.serie
  const pulso = useMemo(() => (s?.contiendas || []).filter(c => c.c !== 'gobernador'), [s])
  const ns = useMemo(() => s ? notas(data.hitos, s.contiendas) : [], [data, s])
  const rotulos = useMemo(() => rotulosPulso(pulso), [pulso])

  const movil = innerWidth < 600 // full-screen sheet, no drag/resize; the chart scrolls sideways inside
  const caja = useRef(null), cerrar = useRef(onClose)
  cerrar.current = onClose
  useEffect(() => {
    caja.current?.focus()
    const esc = e => e.key === 'Escape' && cerrar.current()
    addEventListener('keydown', esc); return () => removeEventListener('keydown', esc)
  }, [])
  const onDown = e => { if (movil) return; drag.current = { dx: e.clientX - pos.x, dy: e.clientY - pos.y }; e.currentTarget.setPointerCapture(e.pointerId) }
  // The whole window stays on screen.
  const onMove = e => drag.current && setPos({ x: Math.max(0, Math.min(innerWidth - caja.current.offsetWidth, e.clientX - drag.current.dx)), y: Math.max(0, Math.min(innerHeight - caja.current.offsetHeight, e.clientY - drag.current.dy)) })
  const py = v => Y.pulso1 - v * (Y.pulso1 - Y.pulso0)

  return (
    <div ref={caja} tabIndex={-1} role="dialog" aria-label={titulo} style={{ position: 'fixed', zIndex: 50, display: 'flex', flexDirection: 'column', overflow: 'hidden', outline: 'none',
      background: 'var(--surface)', color: 'var(--text)', border: '1px solid var(--border)', boxShadow: '0 12px 32px rgba(15,26,46,.28)',
      ...(movil ? { inset: 0, borderRadius: 0 } : { left: pos.x, top: pos.y, width: Math.min(1140, innerWidth - 16), height: 'min(640px, 86vh)',
        minWidth: Math.min(480, innerWidth - 16), minHeight: 320, resize: 'both', borderRadius: 10 }) }}>
      <div onPointerDown={onDown} onPointerMove={onMove} onPointerUp={() => (drag.current = null)}
        style={{ cursor: movil ? 'default' : 'move', padding: '8px 14px', background: 'var(--primary)', color: 'var(--on-primary)', display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 8, userSelect: 'none' }}>
        <b style={{ flex: '1 1 200px', fontSize: 14 }}>{titulo}</b>
        <span onPointerDown={e => e.stopPropagation()} className="row" style={{ gap: 4, order: 1 }}>
          {[['PNG', () => png(svgRef.current, titulo)], ['CSV', () => csv(dane, data.hitos)], ['Copiar texto', () => navigator.clipboard?.writeText(texto(titulo, data.hitos))],
            ['Imprimir', () => imprimir(svgRef.current, titulo, data.hitos)], [detalle ? 'Ocultar detalle' : 'Ver detalle', () => setDetalle(!detalle)]].map(([l, f]) => (
            <button key={l} onClick={f} disabled={!s} style={{ background: 'transparent', color: 'inherit', border: '1px solid currentColor', borderRadius: 6, padding: '3px 8px', fontSize: 12, cursor: 'pointer' }}>{l}</button>
          ))}
        </span>
        <button onPointerDown={e => e.stopPropagation()} onClick={onClose} aria-label="Cerrar" style={{ order: movil ? 0 : 2, background: 'none', border: 0, color: 'inherit', fontSize: 18, cursor: 'pointer', marginLeft: 4 }}>×</button>
      </div>
      <div style={{ overflow: 'auto', flex: 1, padding: 10, background: 'var(--surface-2)' }}>
        {data === undefined && <p className="small muted">Cargando…</p>}
        {data === null && <p className="small muted">Sin hitos. Ejecute <span className="code">python -I scripts/hitos.py</span>.</p>}
        {data && !s && <p className="small muted">Regenere los hitos (<span className="code">python -I scripts/hitos.py</span>) para ver la línea horizontal.</p>}
        {s && (
          <svg ref={svgRef} viewBox={`0 0 ${W} ${H}`} width="100%" role="img" aria-label={titulo} xmlns="http://www.w3.org/2000/svg"
            style={{ display: 'block', borderRadius: 8, background: C.papel, minWidth: 900 }} fontFamily="Montserrat, Arial, sans-serif">
            <rect width={W} height={H} fill={C.papel} />
            <defs>
              <marker id="flecha" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L8,4 L0,8 z" fill={C.gris} /></marker>
            </defs>

            {/* year grid */}
            {Array.from({ length: 10 }, (_, i) => 2018 + i).map(y => (
              <g key={y}>
                <line x1={anioX(y)} x2={anioX(y)} y1={Y.pulso0 - 6} y2={Y.asam + 18} stroke={C.reja} />
                <text x={anioX(y) + 4} y={Y.eje - 6} fontSize="11" fontWeight="700" fill={C.eje}>{y}</text>
              </g>
            ))}

            {/* lane labels */}
            {[['Espectros', (Y.pulso0 + Y.pulso1) / 2], ['(% de votos)', (Y.pulso0 + Y.pulso1) / 2 + 12], ['Presidencia', Y.pres + 22], ['(2 primeros)', Y.pres + 34], ['Alcaldía', Y.alc + 16], ['Gobernación', Y.gob + 12], ['(ganó aquí)', Y.gob + 24], ['Concejo', Y.conc + 10], ['Asamblea', Y.asam + 4]].map(([t, y]) => (
              <text key={t} x={L - 10} y={y} fontSize={t.startsWith('(') ? 9 : 11} fontWeight={t.startsWith('(') ? 400 : 700} fill={t.startsWith('(') ? C.gris : C.tinta} textAnchor="end">{t}</text>
            ))}

            {/* pulse: one line per side (% of valid votes in each main contest); the winner's point is larger with a ring */}
            <line x1={L} x2={W - R} y1={py(0.5)} y2={py(0.5)} stroke={C.gris} strokeDasharray="4 4" strokeWidth="0.8" />
            <text x={W - R} y={py(0.5) - 4} fontSize="9" fill={C.gris} textAnchor="end">50%</text>
            {Object.entries(CLAVE).map(([lado, k]) => (
              <g key={lado}>
                <path d={pulso.filter(c => c[k] != null).map((c, i) => `${i ? 'L' : 'M'}${x(c.f)},${py(c[k])}`).join(' ')} fill="none" stroke={LADO[lado]} strokeWidth="2" opacity="0.7" />
                {pulso.map(c => c[k] != null && (
                  <circle key={c.e + c.c} cx={x(c.f)} cy={py(c[k])} r={c.lado === lado ? 5.5 : 3} fill={LADO[lado]} stroke={c.lado === lado ? C.tinta : C.papel} strokeWidth={c.lado === lado ? 1.4 : 1}>
                    <title>{`${c.nom}: izquierda ${pctTxt(c.izq)} · centro ${pctTxt(c.cen)} · derecha ${pctTxt(c.der)}. Gana ${c.g} (${c.p}, ${pctTxt(c.pct)})`}</title>
                  </circle>
                ))}
              </g>
            ))}
            {rotulos.map(t => <text key={t.k} x={t.x} y={t.y} textAnchor={t.anchor} fontSize="8.5" fontWeight="700" fill={C.tinta}>{t.t}</text>)}

            {/* presidency: top two of each round with their votes, a point at the date it happened */}
            {(s.pres || []).map(r => r.cands.map((cd, i) => {
              const yy = Y.pres + (r.ronda - 1) * 30 + i * 13 + 6, xx = x(r.f)
              return (
                <g key={r.e + i}>
                  {i === 0 && <text x={xx - 7} y={yy + 3} fontSize="8.5" fill={C.gris} textAnchor="end">{r.ronda}ª</text>}
                  <circle cx={xx} cy={yy} r="4" fill={LADO[cd.lado] || C.nd} stroke={i === 0 ? C.tinta : C.papel} strokeWidth="1" />
                  <text x={xx + 7} y={yy + 3.5} fontSize="9.5" fill={C.tinta} fontWeight={i === 0 ? 700 : 400}>{apellido(cd.n)} <tspan fill={C.gris} fontWeight="400">{miles(cd.v)} · {pctTxt(cd.pct)}</tspan></text>
                  <title>{`${r.ronda}ª vuelta ${r.f.slice(0, 4)}: ${cd.n} (${cd.p}) ${miles(cd.v)} votos, ${pctTxt(cd.pct)}`}</title>
                </g>
              )
            }))}

            {/* time axis with election ticks */}
            <line x1={L} x2={W - R} y1={Y.eje} y2={Y.eje} stroke={C.eje} strokeWidth="2.5" />
            {s.contiendas.map(c => <path key={c.e + c.c} d={`M${x(c.f)},${Y.eje - 4} l4,4 l-4,4 l-4,-4 z`} fill={C.eje}><title>{c.nom}</title></path>)}

            {/* mayors and governors by term */}
            {[['alcaldes', Y.alc, 36, 12], ['gobernacion', Y.gob, 28, 10.5]].map(([k, y, h, fs]) => s[k].map(m => {
              const x0 = anioX(m.desde) + 2, x1 = anioX(m.hasta + 1) - 2, ancho = x1 - x0, tx = textoSobre(famHex(m.fam))
              return (
                <g key={k + m.desde}>
                  <rect x={x0} y={y} width={ancho} height={h} rx="5" fill={famHex(m.fam)}><title>{`${m.g} (${m.p}) · ${FAMILIAS[m.fam]?.label || 'sin clasificar'} · ${pctTxt(m.pct)}`}</title></rect>
                  <text x={x0 + 8} y={k === 'alcaldes' ? y + 12 : y + h / 2} fontSize={fs} fontWeight="700" fill={tx} dominantBaseline="middle">{corto(nombreCorto(m.g), Math.floor(ancho / (fs * 0.62)))}</text>
                  {k === 'alcaldes' && <text x={x0 + 8} y={y + h - 6} fontSize="9" fill={tx}>{corto(`${m.p} · ${FAMILIAS[m.fam]?.label || 'sin clasificar'} · ${pctTxt(m.pct)}`, Math.floor(ancho / 5.6))}</text>}
                  {k === 'gobernacion' && <text x={x1 - 8} y={y + h / 2} fontSize="9.5" fill={tx} textAnchor="end" dominantBaseline="middle">{pctTxt(m.pct)}</text>}
                </g>
              )
            }))}

            {/* Concejo: one square per seat, coloured by family, at each local election */}
            {s.concejo.map(cj => {
              const orden = Object.keys(FAMILIAS).filter(f => cj.fam[f])
              const cuadros = orden.flatMap(f => Array(cj.fam[f]).fill(f))
              const x0 = x(`${cj.anio}-10-29`) - 4, izq = (cj.fam.progresista || 0) + (cj.fam.verde || 0)
              return (
                <g key={cj.anio}>
                  {cuadros.map((f, i) => <rect key={i} x={x0 + i * 10} y={Y.conc} width="8.5" height="14" rx="1.5" fill={famHex(f)}><title>{FAMILIAS[f]?.label}</title></rect>)}
                  <text x={x0 + cuadros.length * 10 + 4} y={Y.conc + 11} fontSize="9.5" fill={C.gris}>{izq} de {cj.curules} izq./centroizq.</text>
                </g>
              )
            })}

            {/* Asamblea: own deputies */}
            {s.asamblea.map(a => (
              <text key={a.anio} x={x(`${a.anio}-10-29`) - 4} y={Y.asam + 4} fontSize="10" fill={a.propios.length ? C.tinta : C.gris}>
                {a.propios.length ? `★ ${a.propios.length === 1 ? corto(a.propios[0], 34) : `${a.propios.length} diputados con base aquí`}` : '— sin diputado propio'}
                <title>{a.propios.join('; ') || 'Ningún diputado electo con base en el municipio'}</title>
              </text>
            ))}

            {/* callouts with arrows to the point where it happened */}
            {ns.map((n, i) => {
              const by = n.arriba ? Y.notasArriba + n.fila * 34 : Y.notasAbajo + n.fila * 34
              const ax = x(n.fx), ay = n.arriba ? by + 28 : by
              return (
                <g key={i}>
                  <line x1={ax} y1={ay} x2={ax} y2={n.arriba ? n.fy - (n.fy < Y.eje ? 19 : 7) /* above a pulse point's % label */ : Y.eje + 7} stroke={C.gris} strokeWidth="1" markerEnd="url(#flecha)" />
                  <rect x={n.bx} y={by} width={n.w} height="28" rx="5" fill={C.papel} stroke={n.color} strokeWidth="1.4" />
                  <rect x={n.bx} y={by} width="4" height="28" rx="2" fill={n.color} />
                  <text x={n.bx + 9} y={by + 12} fontSize="10.5" fontWeight="700" fill={C.tinta}>{n.l1}</text>
                  <text x={n.bx + 9} y={by + 23} fontSize="9" fill={C.gris}>{n.l2}</text>
                  <title>{n.h.titulo + (n.h.detalle ? '\n' + n.h.detalle : '')}</title>
                </g>
              )
            })}

            {/* legend: sides for the points, families for bars and seats */}
            <g transform={`translate(${L}, ${H - 34})`} fontSize="9.5" fill={C.gris}>
              <text x="0" y="0" fontWeight="700" fill={C.tinta}>Espectro:</text>
              {[['izquierda', C.izq], ['centro', C.centro], ['derecha', C.der], ['sin clasificar', C.nd]].map(([t, c], i) => (
                <g key={t} transform={`translate(${118 + i * 86}, 0)`}><circle cx="5" cy="-3" r="4.5" fill={c} /><text x="13" y="0">{t}</text></g>
              ))}
              <text x="476" y="0">Líneas: % de votos de cada espectro · punto grande: quién ganó · ◆ elecciones · cursor: detalle</text>
              <text x="0" y="18" fontWeight="700" fill={C.tinta}>Barras y curules:</text>
              {Object.entries(FAMILIAS).map(([k, f], i) => (
                <g key={k} transform={`translate(${100 + i * 98}, 18)`}><rect x="0" y="-8" width="9" height="9" rx="1.5" fill={f.hex} /><text x="13" y="0">{corto(f.label.split(' /')[0], 15)}</text></g>
              ))}
            </g>
          </svg>
        )}
        {s && <p className="src" style={{ margin: '6px 2px 0' }}>Fuentes: {fuentes(data.hitos).join('; ')}. Cálculos de Argo (scripts/hitos.py); curules por cifra repartidora, no la declaratoria oficial.</p>}
        {detalle && data?.hitos && <Detalle hitos={data.hitos} />}
      </div>
    </div>
  )
}

// Hito types: label and on-screen color (theme token).
const TIPOS = {
  resultado: ['Resultado', 'var(--primary)'], giro: ['Giro', 'var(--accent)'], crecimiento: ['Crecimiento', 'var(--ok)'],
  caida: ['Caída', 'var(--highlight-text)'], electo_territorio: ['Electos del territorio', 'var(--f-independiente)'],
  concejo: ['Concejo', 'var(--f-centro)'], asamblea: ['Asamblea', 'var(--f-conservador)'], tema: ['Prensa', 'var(--muted)'],
}

// Full written record under the chart: vertical, grouped by year, filterable by type.
function Detalle({ hitos }) {
  const [off, setOff] = useState({})
  const vis = hitos.filter(h => !off[h.tipo])
  const porAnio = Object.entries(vis.reduce((a, h) => ((a[h.fecha.slice(0, 4)] ||= []).push(h), a), {}))
  return (
    <div style={{ marginTop: 10, background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 8, padding: '10px 14px' }}>
      <div className="row small" style={{ gap: 6 }}>
        {Object.entries(TIPOS).map(([k, [l, c]]) => (
          <button key={k} className="chip" onClick={() => setOff({ ...off, [k]: !off[k] })} aria-pressed={!off[k]}
            style={{ cursor: 'pointer', opacity: off[k] ? 0.45 : 1, borderColor: c, display: 'inline-flex', alignItems: 'center', gap: 4 }}>
            <i style={{ width: 8, height: 8, borderRadius: '50%', background: c }} />{l}
          </button>
        ))}
        <span className="muted">{vis.length} hitos</span>
      </div>
      {porAnio.map(([y, hs]) => (
        <section key={y}>
          <h3 style={{ margin: '14px 0 6px', fontSize: 15 }}>{y}</h3>
          <ol style={{ listStyle: 'none', margin: 0, padding: 0, borderLeft: '2px solid var(--border)' }}>
            {hs.map((h, i) => (
              <li key={i} style={{ position: 'relative', padding: '0 0 10px 16px' }}>
                <i style={{ position: 'absolute', left: -6, top: 4, width: 10, height: 10, borderRadius: '50%', background: TIPOS[h.tipo]?.[1] || 'var(--muted)' }} />
                <div style={{ fontSize: 13, fontWeight: 600, textWrap: 'pretty' }}>{h.titulo.replace(/^\d{4} · /, '')}</div>
                {h.detalle && <div className="small muted" style={{ textWrap: 'pretty' }}>{h.detalle}</div>}
                <div className="src">{TIPOS[h.tipo]?.[0]} · {h.fecha}</div>
              </li>
            ))}
          </ol>
        </section>
      ))}
    </div>
  )
}

const fuentes = hs => [...new Set(hs.map(h => h.fuente).filter(Boolean))]

function bajar(nombre, blob) {
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob); a.download = nombre; a.click()
  setTimeout(() => URL.revokeObjectURL(a.href), 1000)
}

function csv(dane, hs) {
  const q = v => `"${String(v ?? '').replace(/"/g, '""')}"`
  const filas = [['fecha', 'tipo', 'titulo', 'detalle', 'fuente'], ...hs.map(h => [h.fecha, h.tipo, h.titulo, h.detalle, h.fuente])]
  bajar(`linea_tiempo_${dane}.csv`, new Blob(['﻿' + filas.map(f => f.map(q).join(',')).join('\r\n')], { type: 'text/csv;charset=utf-8' }))
}

function texto(titulo, hs) {
  return [titulo, '', ...hs.map(h => `${h.fecha.slice(0, 4)} · ${h.titulo.replace(/^\d{4} · /, '')}${h.detalle ? ' — ' + h.detalle : ''}`), '', 'Fuentes: ' + fuentes(hs).join('; ')].join('\n')
}

// The on-screen SVG is the export: serialize it and rasterize at 2×.
function svgTexto(svg) {
  const c = svg.cloneNode(true)
  c.setAttribute('width', W); c.setAttribute('height', H)
  return new XMLSerializer().serializeToString(c)
}

function png(svg, titulo) {
  if (!svg) return
  const img = new Image()
  img.onload = () => {
    const c = document.createElement('canvas'); c.width = W * 2; c.height = H * 2
    const g = c.getContext('2d'); g.scale(2, 2); g.drawImage(img, 0, 0)
    c.toBlob(b => bajar(titulo.replace(/[^\wÀ-ÿ]+/g, '_') + '.png', b), 'image/png')
  }
  img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svgTexto(svg))
}

function imprimir(svg, titulo, hs) {
  const esc = s => String(s ?? '').replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c])
  const w = open('', '_blank')
  if (!w || !svg) return
  w.document.write(`<!doctype html><meta charset="utf-8"><title>${esc(titulo)}</title>
<style>@page{size:landscape;margin:12mm}body{font:12px/1.4 Montserrat,Arial,sans-serif;color:#1B1B1F;margin:0}h1{font-size:16px;color:#22427B;margin:0 0 6px}svg{width:100%;height:auto}.f{color:#6B6B76;font-size:10px;margin-top:6px}</style>
<h1>${esc(titulo)}</h1>${svgTexto(svg)}<p class="f">Fuentes: ${esc(fuentes(hs).join('; '))}. Cálculos de Argo; curules por cifra repartidora.</p>`)
  w.document.close(); w.focus(); setTimeout(() => w.print(), 300)
}
