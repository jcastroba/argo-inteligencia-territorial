// SECOP II "Contratos Electrónicos" (datos.gov.co, Socrata, CORS enabled).
// ponytail: anonymous requests are throttled; set VITE_SOCRATA_APP_TOKEN in app/.env.local to lift it.
const URL_SECOP2 = 'https://www.datos.gov.co/resource/jbjy-vk9h.json'
const TOKEN = import.meta.env?.VITE_SOCRATA_APP_TOKEN

const esc = s => String(s).replace(/'/g, "''").toUpperCase()

export async function buscarContratos({ texto = '', ciudad = '', desde = '', valorMin = 0, soloAntioquia = true, limit = 500 }) {
  const w = []
  if (soloAntioquia) w.push("departamento='Antioquia'")
  if (texto.trim()) {
    const t = esc(texto.trim())
    w.push(/^\d{5,}$/.test(t)
      ? `(documento_proveedor='${t}' OR nit_entidad='${t}')`
      : `(upper(proveedor_adjudicado) like '%${t}%' OR upper(nombre_entidad) like '%${t}%' OR upper(nombre_representante_legal) like '%${t}%')`)
  }
  if (ciudad) w.push(`ciudad='${ciudad.replace(/'/g, "''")}'`)
  if (desde) w.push(`fecha_de_firma >= '${desde}T00:00:00'`)
  if (valorMin) w.push(`valor_del_contrato::number >= ${Number(valorMin)}`)
  const qs = new URLSearchParams({ $where: w.join(' AND ') || '1=1', $order: 'valor_del_contrato::number DESC', $limit: limit })
  const r = await fetch(`${URL_SECOP2}?${qs}`, { headers: TOKEN ? { 'X-App-Token': TOKEN } : {} })
  if (!r.ok) throw new Error(`SECOP respondió ${r.status}: ${(await r.text()).slice(0, 200)}`)
  return (await r.json()).map(c => ({
    id: c.id_contrato, entidad: c.nombre_entidad, nit_entidad: c.nit_entidad, ciudad: c.ciudad,
    contratista: c.proveedor_adjudicado, doc: c.documento_proveedor, rep: c.nombre_representante_legal,
    objeto: c.descripcion_del_proceso || c.objeto_del_contrato || '', tipo: c.tipo_de_contrato, modalidad: c.modalidad_de_contratacion,
    valor: +c.valor_del_contrato || 0, firma: (c.fecha_de_firma || '').slice(0, 10),
    inicio: (c.fecha_de_inicio_del_contrato || '').slice(0, 10), fin: (c.fecha_de_fin_del_contrato || '').slice(0, 10),
    adicion: +c.dias_adicionados || 0, estado: c.estado_contrato, url: c.urlproceso?.url || '',
  }))
}

const dias = (a, b) => (a && b ? Math.round((new Date(b) - new Date(a)) / 864e5) : null)
export const duracion = c => dias(c.inicio, c.fin)

// Heuristic flags. Each is a verifiable fact plus a threshold, never a judgment.
export function detectarAlertas(contratos, donantes = []) {
  const out = []
  const byPair = {}
  for (const c of contratos) (byPair[`${c.nit_entidad}|${c.doc}`] ??= []).push(c)
  for (const list of Object.values(byPair)) {
    const directos = list.filter(c => /directa/i.test(c.modalidad)).sort((a, b) => a.firma.localeCompare(b.firma))
    for (let i = 0; i + 2 < directos.length; i++) {
      if (dias(directos[i].firma, directos[i + 2].firma) <= 60) {
        out.push({ patron: 'fraccionamiento_posible', severidad: 'media', contratos: directos.slice(i, i + 3).map(c => c.id),
          descripcion: `${directos.length} contratos directos entre ${directos[0].entidad} y ${directos[0].contratista}; 3 de ellos en 60 días o menos.` })
        break
      }
    }
  }
  for (const c of contratos) {
    const d = duracion(c)
    if (d > 0 && c.adicion > d * 0.5) out.push({ patron: 'adicion_alta', severidad: 'baja', contratos: [c.id],
      descripcion: `Contrato ${c.id}: ${c.adicion} días adicionados sobre ${d} pactados.` })
  }
  const norm = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toUpperCase().replace(/\s+/g, ' ').trim()
  const idx = new Map(donantes.map(d => [norm(d.donante), d]))
  for (const c of contratos) {
    const d = idx.get(norm(c.contratista)) || idx.get(norm(c.rep))
    if (d) out.push({ patron: 'donante_contratista', severidad: 'alta', contratos: [c.id],
      descripcion: `${c.contratista} aportó a la campaña de ${d.actor} (${d.campana}) y tiene contrato con ${c.entidad} por $${c.valor.toLocaleString('es-CO')}.` })
  }
  return out
}
