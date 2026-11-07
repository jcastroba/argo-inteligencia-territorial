import { useMemo, useState } from 'react'
import { useJSON, go, fmt } from '../lib/data.js'
import { FAMILIAS, familiaDe, colorPartido, hexPartido } from '../lib/familias.js'
import Timeline from '../components/Timeline.jsx'
import Fuentes from '../components/Fuentes.jsx'
import Medios from '../components/Medios.jsx'
import BaseElectoral from '../components/BaseElectoral.jsx'
import MatrizPosturas from '../components/MatrizPosturas.jsx'
import { notasDe } from './Bitacora.jsx'
import Avatar from '../components/Avatar.jsx'

export default function Actores({ params }) {
  const actores = useJSON('/data/actores.json')
  const [q, setQ] = useState('')
  const [fam, setFam] = useState('')

  const lista = useMemo(() => (actores || [])
    .filter(a => !q || `${a.nombre} ${a.partido} ${a.rol_actual}`.toLowerCase().includes(q.toLowerCase()))
    .filter(a => !fam || familiaDe(a.partido) === fam)
    .sort((a, b) => maxVotos(b) - maxVotos(a)), [actores, q, fam])

  if (actores === undefined) return <div className="skeleton" role="status">Cargando actores…</div>
  if (!actores?.length) return <div className="empty">Aún no hay perfiles. Ejecute <span className="code">python -I scripts/build_actores.py</span>.</div>

  const sel = actores.find(a => a.id === params.id)
  if (sel) return <Perfil a={sel} />

  return (
    <div className="grid">
      <div className="row">
        <input placeholder="Buscar actor, partido o cargo…" value={q} onChange={e => setQ(e.target.value)} style={{ minWidth: 300 }} aria-label="Buscar actor" />
        <select value={fam} onChange={e => setFam(e.target.value)} aria-label="Familia política">
          <option value="">Todas las familias</option>
          {Object.entries(FAMILIAS).map(([k, v]) => <option key={k} value={k}>{v.label}</option>)}
        </select>
        <span className="small muted">{lista.length} actores</span>
        <button className="btn ghost" onClick={() => go('actores', { vista: params.vista === 'posturas' ? '' : 'posturas' })}>{params.vista === 'posturas' ? 'Ver lista' : 'Matriz de posturas'}</button>
      </div>
      {params.id && <div className="empty" role="status">No hay un actor con el identificador «{params.id}». Elija uno de la lista.</div>}
      {!lista.length ? <div className="empty">Sin coincidencias{q && ` para «${q}»`}{fam && ` en ${FAMILIAS[fam].label}`}. Pruebe otro nombre o quite el filtro de familia.</div>
        : params.vista === 'posturas' ? <MatrizPosturas actores={lista} /> :
      <div className="panel">
        <table>
          <thead><tr><th>Actor</th><th>Partido</th><th>Rol actual</th><th className="n">Votos</th><th className="n">Alertas</th></tr></thead>
          <tbody>
            {lista.map(a => (
              <tr key={a.id} className="click" tabIndex={0} onClick={() => go('actores', { id: a.id })} onKeyDown={e => e.key === 'Enter' && go('actores', { id: a.id })}>
                <td><span className="row" style={{ flexWrap: 'nowrap' }}><Avatar id={a.id} nombre={a.nombre} color={hexPartido(a.partido)} /><b>{a.nombre}</b></span></td>
                <td><span className="dot" style={{ background: colorPartido(a.partido) }} /> {a.partido}</td>
                <td className="small">{a.rol_actual}</td>
                <td className="n">{fmt(maxVotos(a))}</td>
                <td className="n">{a.alertas?.length ? <span className="chip alert">{a.alertas.length}</span> : '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>}
    </div>
  )
}

const maxVotos = a => Math.max(0, ...(a.electoral || []).map(e => e.votos || 0))

function Perfil({ a }) {
  const notas = notasDe(a.id)
  const fam = FAMILIAS[familiaDe(a.partido)]
  return (
    <div className="grid cols-2-1">
      <div className="grid" style={{ alignContent: 'start' }}>
        <div className="panel">
          <div className="row">
            <button className="btn ghost" onClick={() => go('actores')}>← Todos</button>
            <button className="btn ghost" onClick={() => go('red', { foco: a.id })}>Ver en la red</button>
          </div>
          <div className="row" style={{ marginTop: 16, alignItems: 'flex-start', gap: 16 }}>
            <Avatar id={a.id} nombre={a.nombre} size={96} color={hexPartido(a.partido)} credito />
            <div style={{ flex: '1 1 220px', minWidth: 0 }}>
              <p className="eyebrow">{a.rol_actual}</p>
              <h2 className="title">{a.nombre}</h2>
              <p className="row small" style={{ gap: 6 }}><span className="dot" style={{ background: fam.color }} /> <b>{a.partido}</b> <span className="muted">· {fam.label}</span></p>
            </div>
          </div>
          <p>{a.resumen}</p>
          <Redes r={a.redes} />
        </div>

        <div className="panel">
          <p className="eyebrow">Trayectoria</p>
          <Timeline items={a.timeline} />
          <details><summary className="small">Detalle y fuentes</summary>
            <table><tbody>{(a.timeline || []).map((t, i) => (
              <tr key={i}><td className="small">{t.desde}–{t.hasta || 'hoy'}</td><td>{t.cargo}<div className="small muted">{t.entidad}</div></td><td><Fuentes f={t.fuentes} /></td></tr>
            ))}</tbody></table>
          </details>
        </div>

        <BaseElectoral nombre={a.nombre} />
        <Seccion titulo="Resultados electorales" rows={a.electoral} cols={[['eleccion', 'Elección'], ['corporacion', 'Corporación'], ['votos', 'Votos', fmt], ['elegido', 'Electo', v => (v ? 'Sí' : 'No')]]} />
        <Seccion titulo="Actividad legislativa" rows={a.legislativo} cols={[['periodo', 'Periodo'], ['proyecto', 'Proyecto'], ['rol', 'Rol'], ['estado', 'Estado'], ['tema', 'Tema']]} />
        <Seccion titulo="Posturas en temas clave" rows={a.posturas} cols={[['tema', 'Tema'], ['postura', 'Postura'], ['evidencia', 'Evidencia']]} />
        <Seccion titulo="Contratos públicos vinculados (SECOP)" rows={a.contratos} cols={[['entidad', 'Entidad'], ['contratista', 'Contratista'], ['objeto', 'Objeto', v => String(v || '').slice(0, 120)], ['valor', 'Valor', v => '$ ' + fmt(v)], ['fecha_firma', 'Firma'], ['vinculo', 'Vínculo']]} urlKey="url" />
        <Seccion titulo="Financiación de campaña (Cuentas Claras)" rows={a.financiacion} cols={[['campana', 'Campaña'], ['donante', 'Aportante'], ['tipo', 'Tipo'], ['valor', 'Valor', v => '$ ' + fmt(v)]]} urlKey="url" />
      </div>

      <div className="grid" style={{ alignContent: 'start' }}>
        <Pildora a={a} notas={notas} />
        <div className="panel">
          <p className="eyebrow">Alertas para revisar</p>
          {a.alertas?.length ? a.alertas.map((x, i) => (
            <div key={i} style={{ marginBottom: 10 }}>
              <span className="chip alert">{x.severidad || 'media'}</span> <b className="small">{x.patron}</b>
              <div className="small">{x.descripcion} <Fuentes f={x.fuentes} /></div>
            </div>
          )) : <p className="small muted">Sin patrones detectados con la información actual.</p>}
          <p className="src">Una alerta es un hecho verificable que merece revisión, no una acusación.</p>
        </div>
        <div className="panel">
          <p className="eyebrow">Relaciones</p>
          {(a.relaciones || []).map((r, i) => (
            <div key={i} className="small" style={{ marginBottom: 6 }}>
              <b>{r.con}</b> <span className="muted">· {r.relacion}</span>{' '}
              {r.confianza !== 'verificado' && <span className="chip">{r.confianza}</span>}
              <div>{r.detalle} <Fuentes f={r.fuentes} /></div>
            </div>
          ))}
          {!a.relaciones?.length && <p className="small muted">Sin relaciones documentadas.</p>}
        </div>
        <Medios actor={a.id} />
        <div className="panel">
          <p className="eyebrow">Controversias</p>
          {(a.controversias || []).map((c, i) => (
            <div key={i} className="small" style={{ marginBottom: 6 }}><span className="chip">{c.estado}</span> {c.titulo} <span className="muted">{c.fecha}</span> <Fuentes f={c.fuentes} /></div>
          ))}
          {!a.controversias?.length && <p className="small muted">Ninguna documentada.</p>}
        </div>
        <div className="panel">
          <p className="eyebrow">Bitácora</p>
          {notas.map(n => (
            <div key={n.id} className="small" style={{ marginBottom: 6 }}>
              <span className={'chip ' + (n.verificado ? 'ok' : '')}>{n.verificado ? 'verificado' : 'no verificado'}</span> {n.texto}
              <div className="muted">{n.fecha} · {n.fuente || 'sin fuente'}</div>
            </div>
          ))}
          {!notas.length && <p className="small muted">Sin notas.</p>}
          <button className="btn ghost" onClick={() => go('bitacora', { actor: a.id })}>Agregar nota</button>
        </div>
        <p className="src">Actualizado {a.actualizado || '—'}. Solo información pública con fuente.</p>
      </div>
    </div>
  )
}

// One-screen brief before a meeting: who they are, where their votes are, what they care about, who they move with.
function Pildora({ a, notas }) {
  const codigos = useJSON('/geo/municipios_codigos.json') || {}
  const terr = (a.territorio_base || []).map(d => codigos[d] ? `${codigos[d].c} ${codigos[d].n}` : d === '05' ? 'todo Antioquia' : d)
  const ult = (a.electoral || []).slice().sort((x, y) => String(y.eleccion).localeCompare(String(x.eleccion)))[0]
  const aliados = (a.relaciones || []).filter(r => /aliado|padrino/.test(r.relacion)).map(r => r.con).slice(0, 4)
  const rivales = (a.relaciones || []).filter(r => r.relacion === 'rival').map(r => r.con).slice(0, 3)
  const familia = (a.relaciones || []).filter(r => r.relacion === 'familiar').map(r => `${r.con} (${r.detalle || 'familiar'})`).slice(0, 3)
  const texto = [
    `${a.nombre}: ${a.rol_actual || ''} (${a.partido || 'sin partido'}).`,
    ult && `Última elección: ${ult.eleccion}, ${fmt(ult.votos)} votos${ult.elegido ? ', electo' : ''}.`,
    terr.length && `Territorio base: ${terr.slice(0, 8).join(', ')}${terr.length > 8 ? ` y ${terr.length - 8} más` : ''}.`,
    a.posturas?.length && `Posturas: ${a.posturas.slice(0, 4).map(p => `${p.tema}: ${p.postura}`).join('; ')}.`,
    aliados.length && `Se mueve con: ${aliados.join(', ')}.`,
    rivales.length && `Rivales: ${rivales.join(', ')}.`,
    familia.length && `Familia en lo público: ${familia.join('; ')}.`,
    a.alertas?.length && `Alertas para revisar: ${a.alertas.length}.`,
    notas.length && `Notas de bitácora: ${notas.length} (${notas.filter(n => !n.verificado).length} no verificadas).`,
  ].filter(Boolean)
  return (
    <div className="panel">
      <p className="eyebrow">Píldora para reunión</p>
      <ul className="small" style={{ paddingLeft: 18, margin: 0 }}>{texto.map((t, i) => <li key={i}>{t}</li>)}</ul>
      <button className="btn ghost" style={{ marginTop: 8 }} onClick={() => navigator.clipboard?.writeText(texto.join('\n'))}>Copiar</button>
    </div>
  )
}

function Redes({ r = {} }) {
  const items = Object.entries(r || {}).filter(([, v]) => v)
  if (!items.length) return null
  return <p className="row small">{items.map(([k, v]) => <a key={k} href={v.startsWith('http') ? v : `https://${k === 'x' ? 'x.com' : k + '.com'}/${v.replace('@', '')}`} target="_blank" rel="noreferrer noopener">{k}</a>)}</p>
}

function Seccion({ titulo, rows, cols, urlKey }) {
  if (!rows?.length) return null
  return (
    <div className="panel">
      <p className="eyebrow">{titulo}</p>
      <table>
        <thead><tr>{cols.map(([k, l]) => <th key={k}>{l}</th>)}<th>Fuente</th></tr></thead>
        <tbody>{rows.map((r, i) => (
          <tr key={i}>
            {cols.map(([k, , f]) => <td key={k}>{f ? f(r[k]) : r[k]}</td>)}
            <td><Fuentes f={urlKey ? (r[urlKey] ? [{ url: r[urlKey], medio: r.fuente }] : []) : r.fuentes} /></td>
          </tr>
        ))}</tbody>
      </table>
    </div>
  )
}
