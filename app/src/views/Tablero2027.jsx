import { useMemo, useState } from 'react'
import * as d3 from 'd3'
import { useJSON, go } from '../lib/data.js'
import { FAMILIAS } from '../lib/familias.js'
import Avatar from '../components/Avatar.jsx'

const ESTADO = { declarada: ['Declarada', 'ok'], mencionada: ['Mencionada', ''], rumor_prensa: ['Rumor de prensa', ''], no_aplica: ['Padrino / actor', ''] }
const slug = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')
const famKey = f => (f || '').toLowerCase().includes('izquierda') && !f.includes('centro') ? 'progresista'
  : /centro-izquierda|centroizquierda/i.test(f) ? 'verde' : /centro-derecha|centroderecha/i.test(f) ? 'centroderecha'
  : /derecha/i.test(f) ? 'derecha' : /centro/i.test(f) ? 'centro' : 'otros'

export default function Tablero2027() {
  const asp = useJSON('/data/aspirantes2027.json')
  const actores = useJSON('/data/actores.json') || []
  const [estado, setEstado] = useState('')
  const ids = new Set(actores.map(a => a.id))

  const grupos = useMemo(() => {
    const rows = (asp || []).filter(a => !estado || a.estado_aspiracion === estado)
    const key = a => a.estado_aspiracion === 'no_aplica' ? 'Padrinos y actores de poder' : `${a.aspiracion_cargo.replace(/\s*\(.*\)/, '')} · ${a.aspiracion_municipio}`
    return d3.groups(rows, key).sort((a, b) => order(a[0]) - order(b[0]) || b[1].length - a[1].length)
  }, [asp, estado])

  if (asp === undefined) return <div className="skeleton" role="status">Cargando aspirantes…</div>
  if (!asp) return <div className="empty">Sin base de aspirantes.</div>
  const porFam = d3.rollups(asp.filter(a => a.estado_aspiracion !== 'no_aplica'), v => v.length, a => famKey(a.familia_politica))

  return (
    <div className="grid">
      <div className="row">
        <select value={estado} onChange={e => setEstado(e.target.value)} aria-label="Estado de la aspiración">
          <option value="">Todos los estados</option>
          {Object.entries(ESTADO).map(([k, [l]]) => <option key={k} value={k}>{l}</option>)}
        </select>
        <span className="small muted">{asp.length} personas · </span>
        {porFam.map(([f, n]) => <span key={f} className="row small" style={{ gap: 4 }}><i className="dot" style={{ background: FAMILIAS[f].hex }} />{FAMILIAS[f].label}: {n}</span>)}
      </div>
      <p className="small muted" style={{ margin: 0 }}>Nadie está inscrito todavía para 2027: todo es precandidatura, mención o rumor, y está marcado así. Fuente y fecha en cada fila.</p>
      {grupos.map(([g, rows]) => (
        <div key={g} className="panel">
          <p className="eyebrow">{g} ({rows.length})</p>
          <table>
            <thead><tr><th>Persona</th><th>Partido / movimiento</th><th>Cargo actual o último</th><th>Padrino / aliado</th><th>Estado</th><th>Fuentes</th></tr></thead>
            <tbody>{rows.map(a => {
              const f = famKey(a.familia_politica), id = slug(a.nombre)
              return (
                <tr key={a.nombre} className={ids.has(id) ? 'click' : ''} tabIndex={ids.has(id) ? 0 : undefined} onClick={() => ids.has(id) && go('actores', { id })} onKeyDown={e => e.key === 'Enter' && ids.has(id) && go('actores', { id })}>
                  <td><span className="row" style={{ flexWrap: 'nowrap' }}><Avatar id={id} nombre={a.nombre} color={FAMILIAS[f].hex} /><span><b>{a.nombre}</b>{ids.has(id) && <div className="small" style={{ color: 'var(--primary)' }}>ver perfil →</div>}</span></span></td>
                  <td className="small">{a.partido_movimiento}<div className="muted">{a.familia_politica}</div></td>
                  <td className="small">{a.cargo_actual_o_ultimo}</td>
                  <td className="small">{a.padrino_o_aliado}</td>
                  <td><span className={'chip ' + ESTADO[a.estado_aspiracion]?.[1]}>{ESTADO[a.estado_aspiracion]?.[0] || a.estado_aspiracion}</span></td>
                  <td className="small fuentes">{[1, 2, 3].map(i => a[`fuente_${i}_url`] && <a key={i} href={a[`fuente_${i}_url`]} target="_blank" rel="noreferrer noopener" onClick={e => e.stopPropagation()} title={a[`fuente_${i}_fecha`]} style={{ marginRight: 4 }}>[{i}]</a>)}</td>
                </tr>
              )
            })}</tbody>
          </table>
        </div>
      ))}
    </div>
  )
}

const order = g => (g.startsWith('Gobernación') ? 0 : g.includes('Medellín') ? 1 : g.startsWith('Padrinos') ? 9 : 2)
