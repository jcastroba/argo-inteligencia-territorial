import { useMemo, useState } from 'react'
import { useJSON, useElecciones, go, fmt, pct } from '../lib/data.js'
import { FAMILIAS, textoSobre } from '../lib/familias.js'
import { indices, porFamilia } from '../lib/electoral.js'
import { aplicar, dhondt, backtestSwing } from '../lib/modelos.js'

const FAMS = Object.keys(FAMILIAS)


export default function Escenarios({ params }) {
  const elecciones = useElecciones() || []
  const e = params.e || elecciones[0]?.id
  const el = elecciones.find(x => x.id === e)
  const c = params.c || el?.corps?.[0]?.id
  const data = useJSON(e && c ? `/data/elecciones/${e}/${c}/municipios.json` : null)
  const idx = useMemo(() => indices(data), [data])
  // Backtest: the previous election of the same kind, projected onto this one with the real overall swing.
  const stem = id => id?.replace(/\d{4}/, '')
  const prev = elecciones.filter(x => stem(x.id) === stem(e) && x.fecha < el?.fecha && x.corps?.some(k => k.id === c)).sort((a, b) => (a.fecha < b.fecha ? 1 : -1))[0]
  const dataPrev = useJSON(prev ? `/data/elecciones/${prev.id}/${c}/municipios.json` : null)
  const bt = useMemo(() => {
    if (!data?.mun || !dataPrev?.mun) return null
    const ip = indices(dataPrev), fam = (d, ix) => Object.fromEntries(Object.entries(d.mun).map(([k, r]) => [k, porFamilia(r, ix)]))
    return backtestSwing(fam(dataPrev, ip), fam(data, idx))
  }, [data, dataPrev, idx])
  const [swing, setSwing] = useState({})
  const [alianzas, setAlianzas] = useState([])
  const [turnout, setTurnout] = useState(0)
  const [curules, setCurules] = useState(26)
  const [curTxt, setCurTxt] = useState('26') // raw text while typing; clamped on blur
  const [nueva, setNueva] = useState({ de: 'liberal', a: 'derecha', tasa: 50 })

  const [aviso, setAviso] = useState('')
  // One alliance per pair (re-adding replaces it); a family cannot give away more than 100% of its votes in total.
  const agregar = () => {
    const t = Math.min(100, Math.max(0, +nueva.tasa || 0))
    if (nueva.de === nueva.a) return setAviso('Elija dos familias distintas.')
    const resto = alianzas.filter(x => !(x.de === nueva.de && x.a === nueva.a))
    const ya = resto.filter(x => x.de === nueva.de).reduce((s, x) => s + x.tasa * 100, 0)
    if (ya + t > 100) return setAviso(ya >= 100 ? `${FAMILIAS[nueva.de].label} ya cede el 100% de sus votos.` : `${FAMILIAS[nueva.de].label} ya cede el ${ya}%: como mucho puede ceder otro ${100 - ya}%.`)
    setAviso(''); setNueva({ ...nueva, tasa: t })
    setAlianzas([...resto, { de: nueva.de, a: nueva.a, tasa: t / 100 }])
  }

  const calc = useMemo(() => {
    if (!data?.mun) return null
    const sc = { swing, alianzas, turnout }
    let base = Object.fromEntries(FAMS.map(f => [f, 0])), proy = { ...base }
    const ganaBase = {}, ganaProy = {}, cambios = []
    for (const [d, r] of Object.entries(data.mun)) {
      const f0 = porFamilia(r, idx), f1 = aplicar(f0, sc)
      for (const f of FAMS) { base[f] += f0[f]; proy[f] += f1[f] }
      const w0 = top(f0), w1 = top(f1)
      ganaBase[w0] = (ganaBase[w0] || 0) + 1; ganaProy[w1] = (ganaProy[w1] || 0) + 1
      if (w0 !== w1) cambios.push([d, w0, w1])
    }
    return { base, proy, ganaBase, ganaProy, cambios }
  }, [data, idx, swing, alianzas, turnout])

  const codigos = useJSON('/geo/municipios_codigos.json') || {}
  if (!elecciones.length) return <div className="empty">Se necesitan elecciones procesadas.</div>
  const tb = calc && sum(calc.base), tp = calc && sum(calc.proy)
  const asientos = calc && dhondt(calc.proy, curules)

  return (
    <div className="grid cols-1-2">
      <div className="panel grid" style={{ alignContent: 'start' }}>
        <p className="eyebrow">Línea base</p>
        <select value={e || ''} onChange={x => go('escenarios', { e: x.target.value })} aria-label="Elección base">{elecciones.map(x => <option key={x.id} value={x.id}>{x.nombre}</option>)}</select>
        <select value={c || ''} onChange={x => go('escenarios', { e, c: x.target.value })} aria-label="Corporación">{(el?.corps || []).map(x => <option key={x.id} value={x.id}>{x.n}</option>)}</select>

        <p className="eyebrow" style={{ marginTop: 8 }}>Variación por familia (puntos)</p>
        {FAMS.filter(f => calc?.base[f] > 0).map(f => (
          <label key={f} className="small">
            <span className="row" style={{ justifyContent: 'space-between' }}><span><i className="dot" style={{ background: FAMILIAS[f].hex }} /> {FAMILIAS[f].label}</span><b>{(swing[f] || 0) > 0 ? '+' : ''}{swing[f] || 0}</b></span>
            <input type="range" min={-15} max={15} step={0.5} value={swing[f] || 0} onChange={x => setSwing({ ...swing, [f]: +x.target.value })} style={{ width: '100%' }} />
          </label>
        ))}
        <label className="small">Participación {turnout > 0 ? '+' : ''}{turnout}%
          <input type="range" min={-20} max={20} value={turnout} onChange={x => setTurnout(+x.target.value)} style={{ width: '100%' }} />
        </label>

        <p className="eyebrow" style={{ marginTop: 8 }}>Alianzas (transferencia de votos)</p>
        <div className="row small">
          <select value={nueva.de} onChange={x => setNueva({ ...nueva, de: x.target.value })} aria-label="Familia que transfiere">{FAMS.map(f => <option key={f} value={f}>{FAMILIAS[f].label}</option>)}</select>
          →
          <select value={nueva.a} onChange={x => setNueva({ ...nueva, a: x.target.value })} aria-label="Familia que recibe">{FAMS.map(f => <option key={f} value={f}>{FAMILIAS[f].label}</option>)}</select>
          <input type="number" min={0} max={100} value={nueva.tasa} onChange={x => setNueva({ ...nueva, tasa: x.target.value })} style={{ width: 64 }} aria-label="Tasa %" />%
          <button className="btn ghost" onClick={agregar}>Agregar</button>
        </div>
        {aviso && <p className="small" role="status" style={{ margin: 0, color: 'var(--warn)' }}>{aviso}</p>}
        {alianzas.map((a, i) => (
          <div key={i} className="small row">{FAMILIAS[a.de].label} → {FAMILIAS[a.a].label} ({a.tasa * 100}%)
            <button className="btn ghost" onClick={() => setAlianzas(alianzas.filter((_, j) => j !== i))}>Quitar</button></div>
        ))}
        <button className="btn ghost" onClick={() => { setSwing({}); setAlianzas([]); setTurnout(0); setAviso('') }}>Reiniciar escenario</button>
      </div>

      <div className="grid" style={{ alignContent: 'start' }}>
        {!calc ? <div className="empty">Cargando línea base…</div> : <>
          <div className="panel">
            <p className="eyebrow">Resultado proyectado · Antioquia</p>
            <table>
              <thead><tr><th>Familia</th><th className="n">Base</th><th className="n">Escenario</th><th className="n">Δ pts</th><th className="n">Municipios (base → esc.)</th></tr></thead>
              <tbody>{FAMS.filter(f => calc.base[f] || calc.proy[f]).sort((a, b) => calc.proy[b] - calc.proy[a]).map(f => (
                <tr key={f}>
                  <td><i className="dot" style={{ background: FAMILIAS[f].hex }} /> {FAMILIAS[f].label}</td>
                  <td className="n">{pct(calc.base[f], tb)}</td><td className="n"><b>{pct(calc.proy[f], tp)}</b></td>
                  <td className="n">{((calc.proy[f] / tp - calc.base[f] / tb) * 100).toFixed(1)}</td>
                  <td className="n">{calc.ganaBase[f] || 0} → {calc.ganaProy[f] || 0}</td>
                </tr>
              ))}</tbody>
            </table>
            <p className="src">Votos proyectados: {fmt(Math.round(tp))}. Familias de partido según la clasificación editable en <span className="code">lib/familias.js</span>.</p>
          </div>
          <div className="panel">
            <p className="eyebrow">Curules (cifra repartidora)</p>
            <label className="small row">Curules en juego <input type="number" min={1} max={100} value={curTxt} onChange={x => { setCurTxt(x.target.value); if (+x.target.value >= 1 && +x.target.value <= 100) setCurules(Math.round(+x.target.value)) }}
              onBlur={() => setCurTxt(String(curules))} style={{ width: 70 }} /> <span className="muted">(Asamblea de Antioquia: 26 · Concejo de Medellín: 21)</span></label>
            <div className="row" style={{ marginTop: 8 }}>{Object.entries(asientos).sort((a, b) => b[1] - a[1]).map(([f, n]) => (
              <span key={f} className="chip" style={{ background: FAMILIAS[f].hex, color: textoSobre(FAMILIAS[f].hex) }}>{FAMILIAS[f].label}: {n}</span>
            ))}</div>
            <p className="src">Aproximación por familia: el cálculo real se hace por lista (partido) con umbral del 50% del cociente. En concejos y asamblea, una de las curules es del segundo a la alcaldía o gobernación (Estatuto de la Oposición) si la acepta.</p>
          </div>
          <div className="panel">
            <p className="eyebrow">¿Cuánto fiarse? Prueba hacia atrás</p>
            {bt ? <p className="small">Si se hubiera proyectado esta elección desde {prev.nombre} aplicando a cada municipio la variación departamental real
              (variación uniforme), el error medio habría sido de <b>±{bt.mae.toFixed(1)} puntos</b> por familia y municipio
              (sin aplicar variación: ±{bt.maeSinSwing.toFixed(1)}), y la familia ganadora habría acertado en el <b>{Math.round(bt.aciertoGanador * 100)}%</b> de {bt.unidades} municipios.
              Lea los resultados municipales del escenario con ese margen; las cifras departamentales no tienen ese error porque el escenario las fija.</p>
              : <p className="small muted">{prev ? 'Calculando…' : 'No hay una elección anterior del mismo tipo para la prueba.'}</p>}
            <p className="src">Método y resultados para todas las corporaciones en research/09.</p>
          </div>
          <div className="panel">
            <p className="eyebrow">Municipios que cambian de familia ganadora ({calc.cambios.length})</p>
            <div className="row small">{calc.cambios.map(([d, a, b]) => (
              <span key={d} className="chip" title={codigos[d]?.n}><span className="code">{codigos[d]?.c || d}</span> {FAMILIAS[a].label} → {FAMILIAS[b].label}</span>
            ))}</div>
          </div>
        </>}
      </div>
    </div>
  )
}

const sum = o => Object.values(o).reduce((a, b) => a + b, 0)
const top = o => Object.entries(o).sort((a, b) => b[1] - a[1])[0]?.[0]
