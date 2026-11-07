// Familias políticas: clasificación provisional, decisión editorial de Argo (ver research/03_diseno.md).
// Cambiar aquí reclasifica toda la app.
export const FAMILIAS = {
  progresista:   { label: 'Progresista', color: 'var(--f-progresista)', hex: '#CC79A7', eje: -1 },
  verde:         { label: 'Verde / centroizquierda', color: 'var(--f-verde)', hex: '#009E73', eje: -0.6 },
  liberal:       { label: 'Liberal', color: 'var(--f-liberal)', hex: '#D55E00', eje: 0 },
  centro:        { label: 'Centro / coaliciones', color: 'var(--f-centro)', hex: '#E69F00', eje: 0 },
  centroderecha: { label: 'Centroderecha', color: 'var(--f-centroderecha)', hex: '#B8A200', eje: 0.5 },
  conservador:   { label: 'Conservador', color: 'var(--f-conservador)', hex: '#0072B2', eje: 0.7 },
  derecha:       { label: 'Derecha', color: 'var(--f-derecha)', hex: '#56B4E9', eje: 1 },
  independiente: { label: 'Independientes / firmas', color: 'var(--f-independiente)', hex: '#5B3A8E', eje: 0 },
  otros:         { label: 'Otros / sin clasificar', color: 'var(--f-otros)', hex: '#8C8C8C', eje: 0 },
}

// Orden importa: la primera regla que coincide gana. Solo nombres de partido completos: un fallback da score (eje de la
// familia), así que "PACTO", "MIRA", "VERDE" o "COALICI" sueltos clasificaban GSC municipales (revisión 2026-11-06).
const REGLAS = [
  [/PACTO ?HIST|COLOMBIA HUMANA|POLO DEMOCR|UNI[OÓ]N PATRI|\bCOMUNES\b|FUERZA DE LA PAZ|\bMAIS\b/i, 'progresista'],
  [/ALIANZA VERDE|EN MARCHA|DIGNIDAD Y COMPROMISO|\bASI\b|ALIANZA SOCIAL INDEP|ALIANZA POR COLOMBIA/i, 'verde'],
  [/CENTRO DEMOCR|SALVACI[OÓ]N NACIONAL|DEFENSORES DE LA PATRIA/i, 'derecha'],
  [/CONSERVADOR|\bMIRA\b|COLOMBIA JUSTA/i, 'conservador'],
  [/CAMBIO RADICAL|PARTIDO DE LA U\b|UNI[OÓ]N POR LA GENTE|AHORA COLOMBIA|^(PARTIDO POL[IÍ]TICO )?CREEMOS$|LIGA (DE )?GOBERNANTES/i, 'centroderecha'],
  [/NUEVO LIBERALISMO|CENTRO ESPERANZA/i, 'centro'],
  [/PARTIDO LIBERAL/i, 'liberal'],
  [/GRUPO SIGNIFICATIVO|FIRMAS|MOVIMIENTO|COALICI/i, 'independiente'],
]

// Academic scores (research/05_metodologia_ideologica.md) win when present; the rules above are the fallback.
const IDEO = (Object.values(import.meta.glob('./ideologia.json', { eager: true, import: 'default' }))[0] || [])
  .map(x => ({ ...x, rx: new RegExp(x.re, 'i') }))
const sinTildes = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '')
const ideo = p => { const q = sinTildes(p); return IDEO.find(x => x.rx.test(q) || x.rx.test(p)) }

export function familiaDe(partido = '') {
  const i = ideo(partido)
  if (i && FAMILIAS[i.familia]) return i.familia
  for (const [re, f] of REGLAS) if (re.test(partido)) return f
  return 'otros'
}

// Left (-1) ↔ right (+1) score: academic score if known, else the family's default.
export function scoreDe(partido = '') {
  const i = ideo(partido)
  if (i) return typeof i.score === 'number' ? i.score : null // null = endorsement unknown: excluded, not centred
  const f = familiaDe(partido)
  return f === 'otros' || f === 'independiente' ? null : FAMILIAS[f].eje
}

// Ink or white text, whichever contrasts more with a hex background (WCAG relative luminance).
const lum = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255).map(c => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)).reduce((s, c, i) => s + c * [0.2126, 0.7152, 0.0722][i], 0)
export const textoSobre = h => (!/^#[0-9a-f]{6}$/i.test(h) || 1.05 / (lum(h) + 0.05) >= (lum(h) + 0.05) / 0.0556 ? '#fff' : '#111')

export const colorPartido = p => FAMILIAS[familiaDe(p)].color
export const hexPartido = p => FAMILIAS[familiaDe(p)].hex
