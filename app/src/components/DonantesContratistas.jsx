import { useMemo, useState } from 'react'
import * as d3 from 'd3'
import { useJSON, fmt, nombreLegible, oracion, docVisible } from '../lib/data.js'

const money = v => `$ ${(Number(v || 0) / 1e6).toLocaleString('es-CO', { maximumFractionDigits: 0 })} M`

// 2019 campaign donors who later contracted with the entity their elected candidate governed (research/06).
export default function DonantesContratistas() {
  const rows = useJSON('/data/donante_contratista.json')
  const [q, setQ] = useState('')
  const vis = useMemo(() => (rows || []).filter(r => !q || JSON.stringify(r).toLowerCase().includes(q.toLowerCase())), [rows, q])
  const porCand = useMemo(() => d3.rollups(vis, v => [d3.sum(v, r => +r.valor || 0), new Set(v.map(r => r.documento)).size, v.length], r => r.candidato_apoyado)
    .sort((a, b) => b[1][0] - a[1][0]).slice(0, 8), [vis])
  if (!rows?.length) return null
  return (
    <div className="panel">
      <p className="eyebrow">Donantes de campaña 2019 que luego contrataron con la entidad de su candidato electo</p>
      <p className="small">{fmt(new Set(rows.map(r => r.documento)).size)} donantes · {fmt(rows.length)} contratos · <b>{money(d3.sum(rows, r => +r.valor || 0))}</b> firmados durante el periodo del candidato apoyado.</p>
      <div className="grid cols-1-2">
        <div>
          <p className="small muted" style={{ margin: '0 0 6px' }}>Por candidato apoyado</p>
          {porCand.map(([c, [v, nd, nc]]) => (
            <div key={c} className="small" style={{ marginBottom: 6, cursor: 'pointer' }} onClick={() => setQ(c)}>
              <div className="row" style={{ justifyContent: 'space-between' }}><span>{c}</span><b>{money(v)}</b></div>
              <div className="muted">{nd} donantes · {nc} contratos</div>
            </div>
          ))}
        </div>
        <div style={{ overflow: 'auto', maxHeight: 420 }}>
          <input placeholder="Filtrar por donante, candidato, entidad…" value={q} onChange={e => setQ(e.target.value)} style={{ width: '100%', marginBottom: 8 }} aria-label="Filtrar" />
          <table>
            <thead><tr><th>Donante</th><th>Candidato (cargo)</th><th className="n">Aporte</th><th>Entidad</th><th className="n">Contrato</th><th>Firma</th><th /></tr></thead>
            <tbody>{vis.slice(0, 150).map(r => (
              <tr key={r.documento + r.contrato_id}>
                <td className="small"><b>{nombreLegible(r.donante)}</b>{docVisible(r.documento) && <div className="code muted">NIT {docVisible(r.documento)}</div>}</td>
                <td className="small">{nombreLegible(r.candidato_apoyado)}<div className="muted">{r.cargo} · {nombreLegible(r.municipio_campana)}</div></td>
                <td className="n">{money(r.aporte_cop)}</td>
                <td className="small">{nombreLegible(r.entidad_contratante)}<div className="muted">{oracion(String(r.objeto || '').slice(0, 90))}</div></td>
                <td className="n"><b>{money(r.valor)}</b></td>
                <td className="small" style={{ whiteSpace: 'nowrap' }}>{String(r.fecha_firma || '').slice(0, 10)}</td>
                <td>{r.url && <a href={r.url} target="_blank" rel="noreferrer noopener">SECOP</a>}{+r.similitud_nombre < 60 && <span className="chip" title="El nombre en SECOP no se parece al del donante: posible error de documento">revisar</span>}</td>
              </tr>
            ))}</tbody>
          </table>
        </div>
      </div>
      <p className="src">Cruce por número de documento entre Cuentas Claras 2019 (datos.gov.co jgra-rz2t, valores ÷100) y SECOP I/II. Es un patrón para revisar, no una acusación: aportar a una campaña y contratar con el Estado es legal dentro de los topes de ley. Método y límites en research/06_donantes_contratistas.md.</p>
    </div>
  )
}
