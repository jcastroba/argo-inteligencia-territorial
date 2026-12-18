import { useJSON } from '../lib/data.js'

const TONO = { negativo: 'var(--accent)', neutral: 'var(--muted)', positivo: 'var(--ok)' }

// Recent press for a municipio (mun) or an actor (actor slug), from app/public/data/medios.json.
export default function Medios({ mun, actor, max = 8 }) {
  const m = useJSON('/data/medios.json')
  if (!m?.items) return null
  const items = m.items.filter(i => (mun ? i.mun === mun : i.actores?.includes(actor))).sort((a, b) => b.f.localeCompare(a.f))
  const res = mun ? m.resumen_mun?.[mun] : m.resumen_actor?.[actor]
  const temas = Object.entries(res?.temas || {}).sort((a, b) => b[1] - a[1]).slice(0, 5)
  return (
    <div className="panel">
      <p className="eyebrow">Lo que dicen los medios ({m.dias || 30} días)</p>
      {temas.length > 0 && <div className="row small" style={{ marginBottom: 8 }}>{temas.map(([t, n]) => <span key={t} className="chip">{t} · {n}</span>)}</div>}
      {res?.tono && <p className="small muted">Tono: {Object.entries(res.tono).map(([t, n]) => `${t} ${n}`).join(' · ')}</p>}
      {items.slice(0, max).map(i => (
        <div key={i.u} className="small" style={{ marginBottom: 6, borderLeft: `2px solid ${TONO[i.tono] || 'var(--border)'}`, paddingLeft: 8 }}>
          <a href={i.u} target="_blank" rel="noreferrer noopener">{i.t}</a>
          <div className="muted">{i.m} · {i.f} · {i.tema}</div>
        </div>
      ))}
      {!items.length && <p className="small muted">Sin notas recientes.</p>}
      <p className="src">Fuentes: {m.fuentes || 'Google News'}. Actualizado el {m.generado?.slice(0, 10)}. Solo se cuentan notas cuyo título nombra al actor o al municipio; el tono y el tema son una clasificación automática aproximada.</p>
    </div>
  )
}
