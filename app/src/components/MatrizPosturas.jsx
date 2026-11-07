import { useMemo } from 'react'
import { go } from '../lib/data.js'

const COLOR = { 'a favor': 'var(--ok)', 'en contra': 'var(--accent)', matizada: 'var(--highlight-text)' }
// Fold free-text topics into a short canonical list so columns line up across profiles.
const TEMAS = [
  ['Reforma a la salud', /salud/i], ['Reforma laboral', /laboral/i], ['Reforma pensional', /pensi/i],
  ['Paz total', /paz/i], ['Seguridad', /segur|orden p/i], ['Gobierno Petro', /petro|gobierno nacional/i],
  ['Minería', /miner/i], ['Hidroituango', /hidroituango/i], ['Consulta popular', /consulta popular/i],
  ['Constituyente', /constituyente/i], ['Aborto', /aborto/i], ['Vías / 4G', /v[ií]as|4g|t[uú]nel/i],
]
const temaDe = t => TEMAS.find(([, re]) => re.test(t))?.[0]
const posturaDe = p => /contra/i.test(p) ? 'en contra' : /favor/i.test(p) ? 'a favor' : 'matizada'

export default function MatrizPosturas({ actores }) {
  const { cols, rows } = useMemo(() => {
    const rows = actores.map(a => {
      const m = {}
      for (const p of a.posturas || []) { const t = temaDe(p.tema || ''); if (t && !m[t]) m[t] = { ...p, cat: posturaDe(p.postura || '') } }
      return { a, m }
    }).filter(r => Object.keys(r.m).length)
    const cols = TEMAS.map(([t]) => t).filter(t => rows.some(r => r.m[t]))
    return { cols, rows }
  }, [actores])

  if (!rows.length) return <div className="empty">Los perfiles aún no registran posturas.</div>
  return (
    <div className="panel" style={{ overflow: 'auto' }}>
      <p className="eyebrow">Posturas en temas clave ({rows.length} actores)</p>
      <table>
        <thead><tr><th>Actor</th>{cols.map(c => <th key={c} style={{ textAlign: 'center' }}>{c}</th>)}</tr></thead>
        <tbody>{rows.map(({ a, m }) => (
          <tr key={a.id} className="click" tabIndex={0} onClick={() => go('actores', { id: a.id })} onKeyDown={e => e.key === 'Enter' && go('actores', { id: a.id })}>
            <td style={{ minWidth: 240 }}><b>{a.nombre}</b><div className="small muted">{a.partido}</div></td>
            {cols.map(c => (
              <td key={c} style={{ textAlign: 'center' }} title={m[c] ? `${m[c].postura}: ${m[c].evidencia || ''}` : ''}>
                {m[c] ? <span className="chip" style={{ background: COLOR[m[c].cat], color: 'var(--surface)' }}>{m[c].cat}</span> : <span className="muted">·</span>}
              </td>
            ))}
          </tr>
        ))}</tbody>
      </table>
      <p className="src">Pase el cursor por una celda para ver la evidencia. Cada postura tiene su fuente en el perfil.</p>
    </div>
  )
}
