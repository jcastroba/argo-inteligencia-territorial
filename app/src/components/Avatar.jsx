import { useJSON } from '../lib/data.js'

// Ink or white initials, whichever reads better on the family color (WCAG relative luminance).
const lum = h => /^#[0-9a-f]{6}$/i.test(h) ? [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255).map(c => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)).reduce((s, c, i) => s + c * [0.2126, 0.7152, 0.0722][i], 0) : 0
const tinta = h => (lum(h) > 0.18 ? '#1B1B1B' : '#fff')
const iniciales = s => String(s || '').split(/\s+/).filter(w => w.length > 2 || /^[A-ZÁÉÍÓÚÑ]/.test(w)).slice(0, 2).map(w => w[0]).join('').toUpperCase()

// Photo or logo (scripts/fotos.py): Wikimedia Commons with its license, or an official portrait / party
// logo used for academic purposes with its source cited. Initials when there is none.
export function useFotos() { return useJSON('/data/fotos.json') || {} }

export default function Avatar({ id, nombre, size = 32, color = 'var(--primary)', logo, credito }) {
  const f = useFotos()[id]
  const box = { width: size, height: size, borderRadius: logo ? 8 : '50%', flex: 'none', border: `2px solid ${color}` }
  const img = f
    ? <img src={f.src} alt={nombre} loading="lazy" style={{ ...box, objectFit: logo ? 'contain' : 'cover', background: '#fff', padding: logo ? 2 : 0 }} />
    : <span aria-hidden="true" style={{ ...box, display: 'inline-grid', placeItems: 'center', background: color, color: tinta(color), fontSize: size * 0.38, fontWeight: 700 }}>{iniciales(nombre)}</span>
  if (!credito || !f) return img
  return (
    <figure style={{ margin: 0, display: 'grid', gap: 4, justifyItems: 'center' }}>
      {img}
      <figcaption className="src" style={{ maxWidth: size + 40, textAlign: 'center' }}>
        {f.fuente
          ? <span title={f.licencia}>Fuente: <a href={f.pagina} target="_blank" rel="noreferrer noopener">{f.autor}</a></span>
          : <><a href={f.pagina} target="_blank" rel="noreferrer noopener">{f.autor || 'Wikimedia Commons'}</a>{f.licencia && ` · ${f.licencia}`}</>}
      </figcaption>
    </figure>
  )
}
