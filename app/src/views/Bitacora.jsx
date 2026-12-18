import { useRef, useState, useSyncExternalStore } from 'react'
import { useJSON } from '../lib/data.js'

// ponytail: notes live in this browser's localStorage, with JSON export/import as backup.
// Move to a shared store (SQLite/Supabase) when more than one analyst edits.
const KEY = 'argo-bitacora-v1'
const subs = new Set()
let cache = null

function read() {
  if (cache) return cache
  try { cache = JSON.parse(localStorage.getItem(KEY) || '[]') } catch { cache = [] }
  return cache
}
function write(list) {
  cache = list
  try { localStorage.setItem(KEY, JSON.stringify(list)) } catch (e) { alert('No se pudo guardar en este navegador: exporte la bitácora. ' + e) }
  subs.forEach(f => f())
}
const subscribe = f => (subs.add(f), () => subs.delete(f))

// Seed rumours gathered from public press (data/out/bitacora_semilla.json) merge once per browser.
const SEED_KEY = 'argo-bitacora-seed-v1'
try {
  if (!localStorage.getItem(SEED_KEY)) {
    fetch('/data/bitacora_semilla.json').then(r => (r.ok ? r.json() : [])).then(seed => {
      const ids = new Set(read().map(n => n.id))
      write([...read(), ...seed.filter(n => n.id && !ids.has(n.id))])
      localStorage.setItem(SEED_KEY, '1')
    }).catch(() => {})
  }
} catch {}
export const useNotas = () => useSyncExternalStore(subscribe, read)
export const notasDe = actorId => read().filter(n => n.actores?.includes(actorId))
export const notasNoVerificadas = () => read().filter(n => !n.verificado && n.actores?.length >= 2)

const TIPOS = ['rumor', 'reunión', 'dato de campo', 'declaración', 'alianza', 'otro']

export default function Bitacora({ params }) {
  const notas = useNotas()
  const actores = useJSON('/data/actores.json') || []
  const [f, setF] = useState({ tipo: 'rumor', texto: '', fuente: '', territorio: '', actores: params.actor ? [params.actor] : [], verificado: false })
  const [filtro, setFiltro] = useState('')
  const [msg, setMsg] = useState('')
  const archivo = useRef(null)

  const add = e => {
    e.preventDefault()
    if (!f.texto.trim()) return
    write([{ ...f, id: crypto.randomUUID(), fecha: new Date().toISOString().slice(0, 16).replace('T', ' ') }, ...notas])
    setF({ ...f, texto: '', fuente: '' })
  }
  const toggle = id => write(notas.map(n => (n.id === id ? { ...n, verificado: !n.verificado } : n)))
  const del = id => confirm('¿Eliminar la nota?') && write(notas.filter(n => n.id !== id))

  const exportar = () => {
    const url = URL.createObjectURL(new Blob([JSON.stringify(notas, null, 2)], { type: 'application/json' }))
    Object.assign(document.createElement('a'), { href: url, download: `bitacora-argo-${new Date().toISOString().slice(0, 10)}.json` }).click()
    URL.revokeObjectURL(url)
  }
  const importar = async e => {
    const file = e.target.files?.[0]; if (!file) return
    e.target.value = '' // the same file can be picked again
    try {
      const nuevas = JSON.parse(await file.text())
      if (!Array.isArray(nuevas)) throw new Error()
      const ids = new Set(notas.map(n => n.id)), sumar = nuevas.filter(n => n?.id && !ids.has(n.id))
      write([...sumar, ...notas])
      setMsg(`Se importaron ${sumar.length} notas nuevas (${nuevas.length - sumar.length} ya estaban).`)
    } catch { setMsg(`«${file.name}» no es una exportación válida de la Bitácora (se espera el JSON que genera «Exportar JSON»).`) }
  }

  const nombre = id => actores.find(a => a.id === id)?.nombre || id
  const vis = notas.filter(n => !filtro || JSON.stringify(n).toLowerCase().includes(filtro.toLowerCase()))

  return (
    <div className="grid cols-1-2">
      <form className="panel grid sticky-col" onSubmit={add} style={{ alignContent: 'start', position: 'sticky', top: 0 }}>
        <p className="eyebrow">Nueva nota</p>
        <select value={f.tipo} onChange={e => setF({ ...f, tipo: e.target.value })} aria-label="Tipo">{TIPOS.map(t => <option key={t}>{t}</option>)}</select>
        <textarea rows={5} placeholder="Qué se dice, quién lo dice, contexto…" value={f.texto} onChange={e => setF({ ...f, texto: e.target.value })} aria-label="Texto" />
        <input placeholder="Fuente (persona, medio, URL)" value={f.fuente} onChange={e => setF({ ...f, fuente: e.target.value })} aria-label="Fuente" />
        <input placeholder="Territorio (municipio, comuna)" value={f.territorio} onChange={e => setF({ ...f, territorio: e.target.value })} aria-label="Territorio" />
        <label className="small">Actores involucrados (2 o más crean un vínculo no verificado en la Red)
          <select multiple size={6} value={f.actores} onChange={e => setF({ ...f, actores: [...e.target.selectedOptions].map(o => o.value) })} style={{ width: '100%' }}>
            {actores.map(a => <option key={a.id} value={a.id}>{a.nombre}</option>)}
          </select>
        </label>
        <label className="small row"><input type="checkbox" checked={f.verificado} onChange={e => setF({ ...f, verificado: e.target.checked })} /> Verificado con fuente pública</label>
        <button className="btn">Guardar</button>
        <p className="src">Lo no verificado nunca se mezcla con los hechos: se marca en gris y se oculta por defecto en la Red.</p>
      </form>

      <div className="grid" style={{ alignContent: 'start' }}>
        <div className="row">
          <input placeholder="Filtrar notas…" value={filtro} onChange={e => setFiltro(e.target.value)} aria-label="Filtrar" />
          <span className="spacer" style={{ flex: 1 }} />
          <button className="btn ghost" onClick={exportar}>Exportar JSON</button>
          <button className="btn ghost" onClick={() => archivo.current.click()}>Importar</button>
          <input ref={archivo} type="file" accept="application/json" hidden onChange={importar} />
        </div>
        {msg && <p className="small" role="status" style={{ margin: 0 }}>{msg}</p>}
        {!vis.length && <div className="empty">Sin notas todavía.</div>}
        {vis.map(n => (
          <div key={n.id} className="panel">
            <div className="row small">
              <span className={'chip ' + (n.verificado ? 'ok' : '')}>{n.verificado ? 'verificado' : 'no verificado'}</span>
              <b>{n.tipo}</b><span className="muted">{n.fecha}{n.territorio && ' · ' + n.territorio}</span>
              <span style={{ flex: 1 }} />
              <button className="btn ghost" onClick={() => toggle(n.id)}>{n.verificado ? 'Marcar no verificado' : 'Marcar verificado'}</button>
              <button className="btn ghost" onClick={() => del(n.id)}>Eliminar</button>
            </div>
            <p style={{ margin: '8px 0' }}>{String(n.texto || '').replace(/^\[no verificado\]\s*/i, '')}</p>
            <div className="small muted">Fuente: <FuenteNota f={n.fuente} />{n.actores?.length ? ' · Actores: ' + n.actores.map(nombre).join(', ') : ''}</div>
          </div>
        ))}
      </div>
    </div>
  )
}

// 'El Colombiano https://…' -> link labelled with the outlet (or the site) instead of the raw URL.
function FuenteNota({ f }) {
  const m = String(f || '').match(/^(.*?)\s*(https?:\/\/\S+)\s*$/)
  if (!m) return f || 'sin fuente'
  const sitio = m[1] || new URL(m[2]).hostname.replace(/^www\./, '')
  return <a href={m[2]} target="_blank" rel="noreferrer noopener">{sitio} ↗</a>
}
