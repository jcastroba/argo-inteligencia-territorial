// Fetch JSON once per URL; a missing file resolves to null so views can show "sin datos". A network error is retried
// once and never cached: a transient failure must not silently drop a file for the whole session.
const cache = new Map()
const pedir = url => fetch(url).then(r => (r.ok ? r.json() : null))

export function getJSON(url) {
  if (!cache.has(url)) {
    cache.set(url, pedir(url).catch(() => pedir(url)).catch(() => { cache.delete(url); return null }))
  }
  return cache.get(url)
}

import { useEffect, useMemo, useState } from 'react'

export function useJSON(url) {
  const [data, setData] = useState(undefined) // undefined = loading, null = missing
  useEffect(() => {
    if (!url) { setData(null); return }
    let alive = true
    setData(undefined)
    getJSON(url).then(d => alive && setData(d))
    return () => { alive = false }
  }, [url])
  return data
}

// Hash router: #/vista?clave=valor
export function parseHash() {
  const [path, qs = ''] = location.hash.replace(/^#\/?/, '').split('?')
  return { view: path || 'mapa', params: Object.fromEntries(new URLSearchParams(qs)) }
}

export function go(view, params = {}) {
  const qs = new URLSearchParams(Object.entries(params).filter(([, v]) => v != null && v !== '')).toString()
  location.hash = `/${view}${qs ? '?' + qs : ''}`
}

export const fmt = n => (n == null ? '—' : Number(n).toLocaleString('es-CO'))
export const pct = (a, b) => (b ? ((a / b) * 100).toLocaleString('es-CO', { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + '%' : '—')

// Election catalog, newest first: 2026 matters most, 2018 least (user priority).
export function useElecciones() {
  const d = useJSON('/data/elecciones.json')
  return useMemo(() => d && [...d].sort((a, b) => b.fecha.localeCompare(a.fecha) || b.id.localeCompare(a.id)), [d])
}

// Title case for names that arrive in CAPITALS (Registraduría): particles stay lower case, acronyms stay upper case.
const PARTICULAS = new Set(['de', 'del', 'la', 'las', 'los', 'y', 'e', 'en', 'por', 'para', 'con', 'al', 'el'])
const SIGLAS = new Set(['MAIS', 'AICO', 'ALMA', 'ASI', 'MIRA', 'CR', 'LAU', 'MSN', 'OXI', 'PH', 'CD', 'U', 'ADA', 'PRE', 'CITREP', 'JAL', 'UNGRD', 'SAS', 'ESP', 'EPM', 'DNP', 'II', 'III'])
export const titulo = s => String(s ?? '').split(/(\s+|-|\/)/).map((w, i) => {
  if (!w.trim() || /^[-/]$/.test(w)) return w
  if (SIGLAS.has(w.toUpperCase().replace(/[.,()]/g, ''))) return w.toUpperCase()
  const l = w.toLowerCase()
  return i > 0 && PARTICULAS.has(l) ? l : l.replace(/^([("«]?)(\p{L})/u, (_, p, c) => p + c.toUpperCase())
}).join('')
// Only re-case text that is ALL CAPS; leave well-written names alone.
export const nombreLegible = s => (s && s === s.toUpperCase() && /\p{L}{3}/u.test(s) ? titulo(s) : s || '')
// Sentence case for long ALL-CAPS text (contract objects).
export const oracion = s => (s && s === s.toUpperCase() ? s.charAt(0) + s.slice(1).toLowerCase() : s || '')
// Company NIT (9 digits starting with 8 or 9) can be shown; a person's cédula is never shown as text.
export const docVisible = d => (/^[89]\d{8}$/.test(String(d || '').replace(/\D/g, '').slice(0, 9)) ? d : '')
export const dec1 = n => Number(n).toLocaleString('es-CO', { minimumFractionDigits: 1, maximumFractionDigits: 1 })
