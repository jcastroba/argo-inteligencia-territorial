import { useEffect, useState } from 'react'
import { parseHash, go, useJSON } from './lib/data.js'
import Mapa from './views/Mapa.jsx'
import Actores from './views/Actores.jsx'
import Red from './views/Red.jsx'
import Contratos from './views/Contratos.jsx'
import Transferencia from './views/Transferencia.jsx'
import Escenarios from './views/Escenarios.jsx'
import Bitacora from './views/Bitacora.jsx'
import Tablero2027 from './views/Tablero2027.jsx'

const VIEWS = [
  ['mapa', 'Mapa', Mapa, '¿Quién tiene fuerza en cada territorio?'],
  ['tablero', 'Tablero 2027', Tablero2027, '¿Quién se mueve para 2027?'],
  ['actores', 'Actores', Actores, '¿Quién es quién?'],
  ['red', 'Red', Red, '¿Cómo se conectan?'],
  ['contratos', 'Contratos', Contratos, '¿Quién contrata con quién?'],
  ['transferencia', 'Transferencia', Transferencia, '¿A dónde se fueron los votos?'],
  ['escenarios', 'Escenarios', Escenarios, '¿Qué pasa si…?'],
  ['bitacora', 'Bitácora', Bitacora, 'Lo que se dice en territorio'],
]

function useTheme() {
  const [theme, setTheme] = useState(() => {
    try { return localStorage.getItem('argo-theme') || 'light' } catch { return 'light' }
  })
  useEffect(() => {
    document.documentElement.dataset.theme = theme
    try { localStorage.setItem('argo-theme', theme) } catch {}
  }, [theme])
  return [theme, setTheme]
}

const MES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
const fechaCorta = iso => { const [y, m, d] = String(iso).split('-'); return d ? `${+d} ${MES[m - 1]} ${y}` : '…' }

export default function App() {
  const corte = fechaCorta(useJSON('/data/meta.json')?.corte)
  const [route, setRoute] = useState(parseHash)
  const [theme, setTheme] = useTheme()
  useEffect(() => {
    const on = () => setRoute(parseHash())
    addEventListener('hashchange', on)
    return () => removeEventListener('hashchange', on)
  }, [])

  const [, , View, question] = VIEWS.find(v => v[0] === route.view) || VIEWS[0]

  return (
    <div className="shell">
      <aside className="side">
        <div className="brand"><div>ARGO<small>INTELIGENCIA 2027</small></div></div>
        <nav className="nav" aria-label="Vistas">
          {VIEWS.map(([id, label]) => (
            <button key={id} aria-current={route.view === id || (!VIEWS.some(v => v[0] === route.view) && id === 'mapa') ? 'page' : undefined}
              onClick={() => go(id)}>{label}</button>
          ))}
        </nav>
        <div className="side-foot">
          <p>Uso interno · fuentes públicas citadas</p>
          <button onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}>
            Tema {theme === 'dark' ? 'claro' : 'oscuro'}
          </button>
          {' · '}<a href="/logout" style={{ color: 'inherit' }}>Salir</a>
        </div>
      </aside>
      <main className="main">
        <header className="topbar">
          <h1>{question}</h1>
          <span className="spacer" />
          <span className="small muted">Corte de datos: {corte}</span>
          <button className="btn ghost theme-top" aria-label={`Cambiar a tema ${theme === 'dark' ? 'claro' : 'oscuro'}`}
            onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}>{theme === 'dark' ? 'Claro' : 'Oscuro'}</button>
        </header>
        <div className="content"><View params={route.params} /></div>
      </main>
    </div>
  )
}
