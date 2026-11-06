import { useMemo, useRef, useState } from 'react'
import { useJSON } from '../lib/data.js'

// Hito types: label, on-screen color (theme token) and print/PNG color (fixed hex, light background).
const TIPOS = {
  resultado: ['Resultado', 'var(--primary)', '#22427B'],
  giro: ['Giro', 'var(--accent)', '#CE1F44'],
  crecimiento: ['Crecimiento', 'var(--ok)', '#1B7F4C'],
  caida: ['Caída', 'var(--highlight-text)', '#A8661F'],
  electo_territorio: ['Electos del territorio', 'var(--f-independiente)', '#5B3A8E'],
  concejo: ['Concejo', 'var(--f-centro)', '#B07400'],
  asamblea: ['Asamblea', 'var(--f-conservador)', '#0072B2'],
  tema: ['Prensa', 'var(--muted)', '#4A4A4A'],
}
const sinAnio = t => t.replace(/^\d{4} · /, '')

// Button for the map's side panel; the timeline opens as a floating, draggable window over the map.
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
  const [pos, setPos] = useState({ x: Math.max(16, innerWidth - 980), y: 72 })
  const [off, setOff] = useState({})
  const drag = useRef(null)

  const hitos = useMemo(() => (data?.hitos || []).filter(h => !off[h.tipo]), [data, off])
  const porAnio = useMemo(() => Object.entries(hitos.reduce((a, h) => ((a[h.fecha.slice(0, 4)] ||= []).push(h), a), {})), [hitos])
  const titulo = `Línea de tiempo · ${data?.n || nombre || dane} (${dane})`

  const onDown = e => { drag.current = { dx: e.clientX - pos.x, dy: e.clientY - pos.y }; e.currentTarget.setPointerCapture(e.pointerId) }
  const onMove = e => drag.current && setPos({ x: Math.max(0, e.clientX - drag.current.dx), y: Math.max(0, e.clientY - drag.current.dy) })

  return (
    <div role="dialog" aria-label={titulo} style={{ position: 'fixed', left: pos.x, top: pos.y, zIndex: 50, width: 560, height: '72vh', minWidth: 360, minHeight: 280,
      resize: 'both', overflow: 'hidden', display: 'flex', flexDirection: 'column', background: 'var(--surface)', color: 'var(--text)',
      border: '1px solid var(--border)', borderRadius: 10, boxShadow: '0 12px 32px rgba(15,26,46,.28)' }}>
      <div onPointerDown={onDown} onPointerMove={onMove} onPointerUp={() => (drag.current = null)}
        style={{ cursor: 'move', padding: '10px 14px', background: 'var(--primary)', color: 'var(--on-primary)', display: 'flex', alignItems: 'center', gap: 8, userSelect: 'none' }}>
        <b style={{ flex: 1, fontSize: 14 }}>{titulo}</b>
        <button onPointerDown={e => e.stopPropagation()} onClick={onClose} aria-label="Cerrar" style={{ background: 'none', border: 0, color: 'inherit', fontSize: 18, cursor: 'pointer' }}>×</button>
      </div>
      <div style={{ padding: '10px 14px', borderBottom: '1px solid var(--border)', display: 'grid', gap: 8 }}>
        <div className="row small" style={{ gap: 6 }}>
          {Object.entries(TIPOS).map(([k, [l, c]]) => (
            <button key={k} className="chip" onClick={() => setOff({ ...off, [k]: !off[k] })} aria-pressed={!off[k]}
              style={{ cursor: 'pointer', opacity: off[k] ? 0.45 : 1, borderColor: c, display: 'inline-flex', alignItems: 'center', gap: 4 }}>
              <i style={{ width: 8, height: 8, borderRadius: '50%', background: c }} />{l}
            </button>
          ))}
        </div>
        <div className="row small" style={{ gap: 6 }}>
          <button className="btn ghost" onClick={() => png(titulo, porAnio)} disabled={!hitos.length}>PNG</button>
          <button className="btn ghost" onClick={() => csv(dane, hitos)} disabled={!hitos.length}>CSV</button>
          <button className="btn ghost" onClick={() => navigator.clipboard?.writeText(texto(titulo, porAnio))} disabled={!hitos.length}>Copiar texto</button>
          <button className="btn ghost" onClick={() => imprimir(titulo, porAnio)} disabled={!hitos.length}>Imprimir</button>
          <span className="muted">{hitos.length} hitos</span>
        </div>
      </div>
      <div style={{ overflow: 'auto', padding: '6px 14px 14px', flex: 1 }}>
        {data === undefined && <p className="small muted">Cargando…</p>}
        {data === null && <p className="small muted">Sin hitos. Ejecute <span className="code">python -I scripts/hitos.py</span>.</p>}
        {porAnio.map(([y, hs]) => (
          <section key={y}>
            <h3 style={{ margin: '14px 0 6px', fontSize: 15 }}>{y}</h3>
            <ol style={{ listStyle: 'none', margin: 0, padding: 0, borderLeft: '2px solid var(--border)' }}>
              {hs.map((h, i) => (
                <li key={i} style={{ position: 'relative', padding: '0 0 10px 16px' }}>
                  <i style={{ position: 'absolute', left: -6, top: 4, width: 10, height: 10, borderRadius: '50%', background: TIPOS[h.tipo]?.[1] || 'var(--muted)' }} />
                  <div style={{ fontSize: 13, fontWeight: 600, textWrap: 'pretty' }}>{sinAnio(h.titulo)}</div>
                  {h.detalle && <div className="small muted" style={{ textWrap: 'pretty' }}>{h.detalle}</div>}
                  <div className="src">{TIPOS[h.tipo]?.[0]} · {h.fecha}</div>
                </li>
              ))}
            </ol>
          </section>
        ))}
        {hitos.length > 0 && <p className="src" style={{ marginTop: 12 }}>Fuentes: {fuentes(hitos).join('; ')}. Hitos calculados por Argo (scripts/hitos.py); curules por cifra repartidora, no la declaratoria oficial.</p>}
      </div>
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
  const filas = [['fecha', 'tipo', 'titulo', 'detalle', 'fuente'], ...hs.map(h => [h.fecha, TIPOS[h.tipo]?.[0] || h.tipo, h.titulo, h.detalle, h.fuente])]
  bajar(`linea_tiempo_${dane}.csv`, new Blob(['﻿' + filas.map(f => f.map(q).join(',')).join('\r\n')], { type: 'text/csv;charset=utf-8' }))
}

function texto(titulo, porAnio) {
  return [titulo, '', ...porAnio.flatMap(([y, hs]) => [y, ...hs.map(h => `• ${sinAnio(h.titulo)}${h.detalle ? ' — ' + h.detalle : ''}`), '']),
    'Fuentes: ' + fuentes(porAnio.flatMap(([, hs]) => hs)).join('; ')].join('\n')
}

function imprimir(titulo, porAnio) {
  const esc = s => String(s ?? '').replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c])
  const w = open('', '_blank')
  if (!w) return
  w.document.write(`<!doctype html><meta charset="utf-8"><title>${esc(titulo)}</title>
<style>body{font:13px/1.45 Montserrat,Arial,sans-serif;color:#1B1B1B;margin:24px}h1{font-size:18px;color:#22427B}h2{font-size:15px;margin:16px 0 4px}
li{margin:0 0 6px;break-inside:avoid}b{font-weight:600}.d{color:#4A4A4A}.f{color:#4A4A4A;font-size:11px;margin-top:16px}</style>
<h1>${esc(titulo)}</h1>${porAnio.map(([y, hs]) => `<h2>${y}</h2><ul>${hs.map(h => `<li><b style="color:${TIPOS[h.tipo]?.[2]}">●</b> <b>${esc(sinAnio(h.titulo))}</b><div class="d">${esc(h.detalle)}</div></li>`).join('')}</ul>`).join('')}
<p class="f">Fuentes: ${esc(fuentes(porAnio.flatMap(([, hs]) => hs)).join('; '))}</p>`)
  w.document.close(); w.focus(); w.print()
}

// PNG for documents: plain SVG laid out here (fixed light colors), rasterized at 2× on a canvas.
function png(titulo, porAnio) {
  const W = 900, X = 60, wrap = (s, n) => String(s || '').split(' ').reduce((ls, w) => { const l = ls[ls.length - 1]; (l + ' ' + w).trim().length > n ? ls.push(w) : (ls[ls.length - 1] = (l + ' ' + w).trim()); return ls }, [''])
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c])
  let y = 56; const out = [`<text x="24" y="34" font-size="20" font-weight="700" fill="#22427B">${esc(titulo)}</text>`]
  for (const [anio, hs] of porAnio) {
    y += 18; out.push(`<text x="24" y="${y}" font-size="16" font-weight="700" fill="#1B1B1B">${anio}</text>`); y += 10
    const y0 = y
    for (const h of hs) {
      y += 18
      out.push(`<circle cx="${X - 14}" cy="${y - 5}" r="5" fill="${TIPOS[h.tipo]?.[2] || '#4A4A4A'}"/>`)
      for (const l of wrap(sinAnio(h.titulo), 95)) { out.push(`<text x="${X}" y="${y}" font-size="13" font-weight="600" fill="#1B1B1B">${esc(l)}</text>`); y += 17 }
      for (const l of wrap(h.detalle, 115)) { if (!l) continue; out.push(`<text x="${X}" y="${y}" font-size="11.5" fill="#4A4A4A">${esc(l)}</text>`); y += 15 }
    }
    out.unshift(`<line x1="${X - 14}" y1="${y0}" x2="${X - 14}" y2="${y}" stroke="#E2D6C4" stroke-width="2"/>`)
  }
  y += 20
  for (const l of wrap('Fuentes: ' + fuentes(porAnio.flatMap(([, hs]) => hs)).join('; '), 140)) { out.push(`<text x="24" y="${y}" font-size="10.5" fill="#4A4A4A">${esc(l)}</text>`); y += 14 }
  const H = y + 16
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" font-family="Montserrat, Arial, sans-serif"><rect width="100%" height="100%" fill="#FFFFFF"/>${out.join('')}</svg>`
  const img = new Image()
  img.onload = () => {
    const c = document.createElement('canvas'); c.width = W * 2; c.height = H * 2
    const g = c.getContext('2d'); g.scale(2, 2); g.drawImage(img, 0, 0)
    c.toBlob(b => bajar(titulo.replace(/[^\w]+/g, '_') + '.png', b), 'image/png')
  }
  img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg)
}
