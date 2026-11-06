import { useMemo } from 'react'
import * as d3 from 'd3'

const LANES = { electo: 'Electo', designado: 'Designado', partido: 'Partido', privado: 'Privado', academico: 'Académico' }
const LANE_COLOR = { electo: 'var(--primary)', designado: 'var(--highlight-text)', partido: 'var(--f-verde)', privado: 'var(--muted)', academico: 'var(--f-independiente)' }

const year = s => {
  const m = String(s || '').match(/(19|20)\d\d/)
  return m ? +m[0] : null
}

// Career timeline: one lane per type of post; bars go from `desde` to `hasta` (or today).
export default function Timeline({ items = [], width = 760 }) {
  const rows = useMemo(() => items
    .map(t => ({ ...t, a: year(t.desde), b: year(t.hasta) ?? (/(actual|presente|hoy)/i.test(t.hasta || '') || !t.hasta ? 2026 : null) }))
    .filter(t => t.a), [items])
  if (!rows.length) return <div className="empty small">Sin trayectoria documentada todavía.</div>

  const lanes = Object.keys(LANES).filter(l => rows.some(r => (r.tipo || 'privado') === l))
  const laneH = 34, top = 8, left = 90, h = top + lanes.length * laneH + 24
  const x = d3.scaleLinear().domain([d3.min(rows, r => r.a), 2027]).range([left, width - 10])
  const ticks = x.ticks(Math.min(10, 2027 - x.domain()[0]))

  // Stack overlapping bars within a lane.
  const placed = []
  for (const r of rows) {
    const lane = lanes.indexOf(r.tipo || 'privado')
    const sub = placed.filter(p => p.lane === lane && p.a < (r.b ?? r.a + 1) && r.a < (p.b ?? p.a + 1)).length
    placed.push({ ...r, lane, sub })
  }

  return (
    <svg className="tl-svg" viewBox={`0 0 ${width} ${h}`} width="100%" role="img" aria-label="Línea de tiempo de cargos">
      {lanes.map((l, i) => (
        <g key={l}>
          <text x={0} y={top + i * laneH + 18} fontWeight="700">{LANES[l]}</text>
          <line x1={left} x2={width - 10} y1={top + (i + 1) * laneH} y2={top + (i + 1) * laneH} stroke="var(--border)" />
        </g>
      ))}
      {placed.map((r, i) => {
        const x0 = x(r.a), x1 = Math.max(x(r.b ?? r.a + 1), x0 + 4)
        const y = top + r.lane * laneH + 4 + (r.sub % 2) * 13
        return (
          <g key={i}>
            <title>{`${r.cargo} · ${r.entidad || ''} (${r.desde}–${r.hasta || 'hoy'})`}</title>
            <rect x={x0} y={y} width={x1 - x0} height={11} rx={2} fill={LANE_COLOR[r.tipo] || 'var(--muted)'} opacity=".85" />
            {x1 - x0 > 60 && <text x={x0 + 4} y={y + 9} fontSize="9" style={{ fill: '#fff' }}>{r.cargo.slice(0, Math.floor((x1 - x0) / 5.5))}</text>}
          </g>
        )
      })}
      <g className="axis">
        {ticks.map(t => <text key={t} x={x(t)} y={h - 6} textAnchor="middle">{t}</text>)}
      </g>
    </svg>
  )
}
