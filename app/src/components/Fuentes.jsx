// Compact source links: [1] [2] … with the outlet in the tooltip.
export default function Fuentes({ f = [] }) {
  const list = (Array.isArray(f) ? f : [f]).filter(x => x && (x.url || typeof x === 'string'))
  if (!list.length) return <span className="chip" title="Sin fuente: no usar en informe">sin fuente</span>
  return (
    <span className="small fuentes">
      {list.map((s, i) => {
        const url = typeof s === 'string' ? s : s.url
        const label = typeof s === 'string' ? url : [s.medio, s.fecha].filter(Boolean).join(' · ') || url
        return <a key={i} href={url} target="_blank" rel="noreferrer noopener" title={label} style={{ marginRight: 4 }}>[{i + 1}]</a>
      })}
    </span>
  )
}
