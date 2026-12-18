import { useMemo, useRef, useState } from 'react'
import * as d3 from 'd3'
import { useJSON, go, fmt, pct, nombreLegible, docVisible } from '../lib/data.js'
import DonantesContratistas from '../components/DonantesContratistas.jsx'
import { buscarContratos, detectarAlertas, duracion } from '../lib/secop.js'

const money = v => (v >= 1e9 ? `$ ${(v / 1e9).toLocaleString('es-CO', { maximumFractionDigits: 1 })} mil M` : `$ ${(v / 1e6).toLocaleString('es-CO', { maximumFractionDigits: 0 })} M`)

export default function Contratos({ params }) {
  const actores = useJSON('/data/actores.json') || []
  const [f, setF] = useState({ texto: params.q || '', ciudad: '', desde: '2020-01-01', valorMin: 0 })
  const [res, setRes] = useState(null)
  const [estado, setEstado] = useState('')
  const resultados = useRef(null)

  const donantes = useMemo(() => actores.flatMap(a => (a.financiacion || []).map(d => ({ ...d, actor: a.nombre }))), [actores])

  const buscar = async e => {
    e?.preventDefault()
    setEstado('Consultando SECOP II…')
    try {
      const r = await buscarContratos(f)
      setRes(r); setEstado(!r.length ? 'SECOP II no devolvió contratos con esos filtros. Pruebe otro nombre, otra ciudad o una fecha anterior.'
        : r.length === 500 ? 'Se muestran los 500 contratos de mayor valor; afine la búsqueda.' : `${fmt(r.length)} contratos encontrados.`)
      go('contratos', { q: f.texto })
      requestAnimationFrame(() => resultados.current?.scrollIntoView({ behavior: 'smooth', block: 'start' }))
    } catch (err) {
      setEstado(err instanceof TypeError ? 'No se pudo consultar SECOP II: revise la conexión a internet e intente de nuevo.' : err.message); setRes(null)
    }
  }

  const resumen = useMemo(() => {
    if (!res?.length) return null
    const total = d3.sum(res, c => c.valor)
    const directa = d3.sum(res.filter(c => /directa/i.test(c.modalidad)), c => c.valor)
    const ent = d3.rollups(res, v => [d3.sum(v, c => c.valor), v.length], c => c.entidad).sort((a, b) => b[1][0] - a[1][0]).slice(0, 8)
    const con = d3.rollups(res, v => [d3.sum(v, c => c.valor), v.length], c => c.contratista).sort((a, b) => b[1][0] - a[1][0]).slice(0, 8)
    const dur = d3.median(res.map(duracion).filter(d => d > 0))
    return { total, directa, ent, con, dur, alertas: detectarAlertas(res, donantes) }
  }, [res, donantes])

  // Contracts already linked to profiled actors.
  const vinculados = actores.flatMap(a => (a.contratos || []).map(c => ({ ...c, actor: a.nombre, actorId: a.id })))

  return (
    <div className="grid">
      <form className="row panel" onSubmit={buscar}>
        <input placeholder="Contratista, entidad, representante legal o NIT/cédula" value={f.texto} onChange={e => setF({ ...f, texto: e.target.value })} style={{ minWidth: 340 }} aria-label="Búsqueda" />
        <input placeholder="Ciudad (ej. Medellín)" value={f.ciudad} onChange={e => setF({ ...f, ciudad: e.target.value })} aria-label="Ciudad" />
        <label className="small row">Desde <input type="date" value={f.desde} onChange={e => setF({ ...f, desde: e.target.value })} /></label>
        <label className="small row">Valor mínimo <input type="number" step={10000000} value={f.valorMin} onChange={e => setF({ ...f, valorMin: +e.target.value })} style={{ width: 140 }} /></label>
        <button className="btn">Buscar en SECOP II</button>
        {estado && <span className="small muted" role="status">{estado}</span>}
      </form>

      {resumen && <>
        <div className="kpis" ref={resultados} style={{ scrollMarginTop: 8 }}>
          <div className="kpi"><span>Contratos</span><b>{fmt(res.length)}</b></div>
          <div className="kpi"><span>Valor total</span><b>{money(resumen.total)}</b></div>
          <div className="kpi"><span>Contratación directa</span><b>{pct(resumen.directa, resumen.total)}</b><span>del valor</span></div>
          <div className="kpi"><span>Duración mediana</span><b>{resumen.dur ? `${Math.round(resumen.dur)} días` : '—'}</b></div>
        </div>
        <div className="grid cols-2">
          <Ranking titulo="Entidades que más contratan" rows={resumen.ent} total={resumen.total} onPick={t => setF({ ...f, texto: t })} />
          <Ranking titulo="Contratistas con más valor" rows={resumen.con} total={resumen.total} onPick={t => setF({ ...f, texto: t })} />
        </div>
        <div className="panel">
          <p className="eyebrow">Alertas para revisar ({resumen.alertas.length})</p>
          {resumen.alertas.slice(0, 30).map((a, i) => <div key={i} className="small" style={{ marginBottom: 6 }}><span className="chip alert">{a.severidad}</span> <b>{a.patron.replace(/_/g, ' ')}</b>: {String(a.descripcion || '').replace(/\s*\(?\b(doc|documento|c\.?c\.?|cédula)\.?\s*\d[\d.]{5,}\)?/gi, '')}</div>)}
          {!resumen.alertas.length && <p className="small muted">Sin patrones con las reglas actuales.</p>}
          <p className="src">Reglas: 3 o más contratos directos con la misma pareja entidad-contratista en 60 días; adiciones de más del 50% del plazo; contratista o representante que figura como aportante de campaña en un perfil. Son hechos más un umbral, no acusaciones.</p>
        </div>
        <div className="panel" style={{ overflow: 'auto' }}>
          <p className="eyebrow">Contratos</p>
          <table>
            <thead><tr><th>Firma</th><th>Entidad</th><th>Contratista</th><th>Objeto</th><th>Modalidad</th><th className="n">Valor</th><th className="n">Días</th><th /></tr></thead>
            <tbody>{res.slice(0, 200).map(c => (
              <tr key={c.id}><td className="small">{c.firma}</td><td className="small">{nombreLegible(c.entidad)}</td><td className="small"><b>{nombreLegible(c.contratista)}</b>{docVisible(c.doc) && <div className="muted code">NIT {docVisible(c.doc)}</div>}</td>
                <td className="small">{c.objeto.slice(0, 140)}</td><td className="small">{c.modalidad}</td><td className="n">{money(c.valor)}</td><td className="n">{duracion(c) ?? '—'}</td>
                <td>{c.url && <a href={c.url} target="_blank" rel="noreferrer noopener">SECOP</a>}</td></tr>
            ))}</tbody>
          </table>
          <p className="src">Fuente: SECOP II, Contratos Electrónicos (datos.gov.co, jbjy-vk9h), consulta en vivo.</p>
        </div>
      </>}

      <DonantesContratistas />

      <div className="panel">
        <p className="eyebrow">Contratos ya vinculados a actores perfilados ({vinculados.length})</p>
        {!vinculados.length ? <p className="small muted">Se llenan con los perfiles de actores.</p> : (
          <table>
            <thead><tr><th>Actor</th><th>Entidad</th><th>Contratista</th><th>Vínculo</th><th className="n">Valor</th><th /></tr></thead>
            <tbody>{vinculados.map((c, i) => (
              <tr key={i} className="click" tabIndex={0} onClick={() => go('actores', { id: c.actorId })} onKeyDown={e => e.key === 'Enter' && go('actores', { id: c.actorId })}><td>{c.actor}</td><td className="small">{nombreLegible(c.entidad)}</td><td className="small">{nombreLegible(c.contratista)}</td><td className="small">{c.vinculo}</td><td className="n">{money(c.valor || 0)}</td>
                <td>{c.url && <a href={c.url} target="_blank" rel="noreferrer noopener" onClick={e => e.stopPropagation()}>fuente</a>}</td></tr>
            ))}</tbody>
          </table>
        )}
      </div>
    </div>
  )
}

function Ranking({ titulo, rows, total, onPick }) {
  return (
    <div className="panel">
      <p className="eyebrow">{titulo}</p>
      {rows.map(([n, [v, k]]) => (
        <div key={n} role="button" tabIndex={0} style={{ marginBottom: 6, cursor: 'pointer' }} onClick={() => onPick(n)} onKeyDown={e => e.key === 'Enter' && onPick(n)} title="Usar como búsqueda">
          <div className="row small" style={{ justifyContent: 'space-between' }}><span>{n} <span className="muted">({k})</span></span><b>{money(v)}</b></div>
          <div className="bar"><i style={{ width: (v / total) * 100 + '%', background: 'var(--highlight-text)' }} /></div>
        </div>
      ))}
    </div>
  )
}
