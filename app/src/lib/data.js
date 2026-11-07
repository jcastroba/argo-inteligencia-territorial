// Fetch JSON once per URL; failures resolve to null so views can show "sin datos".
const cache = new Map()

export function getJSON(url) {
  if (!cache.has(url)) {
    cache.set(url, fetch(url).then(r => (r.ok ? r.json() : null)).catch(() => null))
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
