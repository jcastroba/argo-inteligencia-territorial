"""Escala ideológica de partidos colombianos (-1 progresista ... +1 conservador).

Genera:
  data/out/ideologia_partidos.csv
  app/src/lib/ideologia.json
Metodología: research/05_metodologia_ideologica.md

Las puntuaciones de las fuentes están copiadas aquí tal como salen de los datasets públicos
(descargados el 2026-11-06); el script no vuelve a descargarlos.
Uso: python scripts/ideologia_partidos.py   (corre la autoverificación al final)
"""
import csv, json, re, sys, unicodedata
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- 1. Fuentes observadas (escala original)
# CHES-LA 2020, lrgen 0-10 (Martínez-Gallardo, de la Cerda, Hartlyn et al. 2023). ches_la_2020_aggregate_level_v01.csv
CHES = {'CD': 9.214, 'PCC': 8.429, 'MIRA': 9.071, 'CJL': 9.200, 'OC': 8.667, 'CR': 7.643, 'U': 6.500,
        'PL': 5.929, 'AV': 3.857, 'DEC': 2.385, 'PDA': 2.357}
# PREPPS Latam 2018-19 v3, dimensión Left-Right 1-20 (Wiesehomeier, Singer & Ruth-Lovell 2022, doi:10.7910/DVN/TYVFC3)
PREPPS = {'CD': 18.84, 'PCC': 17.92, 'MIRA': 16.737, 'OC': 16.733, 'CR': 15.84, 'U': 14.412, 'PL': 11.824,
          'AV': 8.30, 'DEC': 5.510, 'PDA': 4.111, 'FARC': 2.059}
# V-Party v2 (Lührmann et al. 2020), v2pariglef_osp 0-6, última elección codificada (2018; PDA 2010; NL 1986; MSN 1991)
VPARTY = {'CD': 5.053, 'PCC': 4.854, 'CR': 4.309, 'U': 3.482, 'PL': 2.688, 'AV': 2.369, 'PDA': 1.112,
          'NL86': 2.273, 'MSN91': 4.872}
# Validación (no entran al score): PELA-USAL 2006-2010 autoubicación de legisladores 1-10 (Boletín 32, 2008)
PELA = {'PDA': 2.25, 'PL': 3.61, 'CR': 5.23, 'U': 5.60, 'PCC': 6.60}
# MARPOR MPDS2024a, rile de programas presidenciales (último disponible); validez baja en Colombia
MARPOR = {'DEC': -30.155, 'CD': -19.196, 'PCC': -8.850, 'PDA': -38.705, 'AV': -55.263, 'PL': -44.186,
          'CR': -48.000, 'U': -15.966}
# LAPOP 2018 Colombia, ubicación ciudadana de candidatos 1-10 (colvb11*, ponderado)
LAPOP_CAND = {'Petro': 3.44, 'De la Calle': 4.59, 'Fajardo': 5.32, 'Vargas Lleras': 5.43, 'Duque': 7.22}

resc = {'CHES': lambda x: (x - 5) / 5, 'PREPPS': lambda x: (x - 10.5) / 9.5, 'VPARTY': lambda x: (x - 3) / 3}
SRC = {'CHES': CHES, 'PREPPS': PREPPS, 'VPARTY': VPARTY}
NOMBRE_FUENTE = {'CHES': 'CHES-LA 2020', 'PREPPS': 'PREPPS 2018-19', 'VPARTY': 'V-Party v2'}


def obs(code):
    """Media de las fuentes expertas disponibles, cada una reescalada linealmente a [-1, 1]."""
    vals = {k: resc[k](d[code]) for k, d in SRC.items() if code in d}
    return round(mean(vals.values()), 3), vals


O = {c: obs(c)[0] for c in ['CD', 'PCC', 'MIRA', 'CJL', 'OC', 'CR', 'U', 'PL', 'AV', 'DEC', 'PDA', 'FARC']}

# Calibración LAPOP -> escala experta con dos anclas (Petro=Lista Decencia, Duque=CD); solo para Fajardo
_b = (O['CD'] - O['DEC']) / (LAPOP_CAND['Duque'] - LAPOP_CAND['Petro'])
lapop_cal = lambda x: round(O['DEC'] + _b * (x - LAPOP_CAND['Petro']), 3)
FAJARDO = lapop_cal(LAPOP_CAND['Fajardo'])

# ---------------------------------------------------------------- 2. Imputaciones (reglas en la metodología)
m = lambda *xs: round(mean(xs), 3)
I = {}
I['PACTO'] = m(O['DEC'], O['PDA'])                # R1 coalición: Colombia Humana-UP-MAIS (Lista Decencia) + Polo
I['CESP'] = m(FAJARDO, O['AV'])                   # R1+R3 Centro Esperanza 2022: Fajardo (LAPOP calibrado) + AV
I['EQUIPO'] = m(O['PCC'], O['CR'], O['U'], O['CD'])  # R1 Equipo por Colombia 2022 (PCC, CR, U) + adhesión CD
I['APC'] = O['AV']                                # R1 Alianza por Colombia 2026: único miembro observado = AV
I['ASI'] = m(O['DEC'], I['APC'])                  # R1 Lista de la Decencia 2018 (ASI-UP-MAIS) + Alianza por Colombia 2026
I['CCOL'] = m(FAJARDO, O['AV'], O['PDA'])         # R1+R3 Coalición Colombia 2018: Compromiso Ciudadano (Fajardo) + AV + Polo
I['SOMOS'] = m(O['CD'], O['CR'])                  # R1 Somos 2018: adhesión dividida a Duque (CD) y Vargas Lleras (CR)
I['ALMA'] = m(O['CR'], O['CJL'])                  # R1 ALMA 2026: lista conjunta con CR; CJL es miembro de ALMA
I['NL'] = m(resc['VPARTY'](VPARTY['NL86']), I['CESP'], m(O['CD'], I['EQUIPO']))  # V-Party 1986 + CE 2022 + Gran Consulta 2026
I['GRAN'] = m(O['CD'], I['EQUIPO'])               # Gran Consulta 2026: CD (Paloma Valencia, 67% en Antioquia) + resto centroderecha
I['SN'] = m(resc['VPARTY'](VPARTY['MSN91']), O['CD'])  # V-Party MSN 1991 + alianzas con CD/Defensores
I['AHORA'] = m(I['CESP'], O['MIRA'])              # Ahora Colombia 2026: Dignidad & Compromiso + MIRA
I['CRLAU'] = m(O['CR'], O['U'])                   # CR-LAU-MSN-OXI: miembros observados CR y U
I['JUNTOS'] = m(O['CR'], O['MIRA'], O['U'])       # Juntos (Medellín 2023): CR + MIRA + La U
I['FIRME'] = m(O['CD'], O['PL'])                  # Por Antioquia Firme 2023: aval CD + coaval Liberal
I['MOMENTO'] = m(O['PL'], O['CR'], O['AV'], O['U'])  # Es el Momento de Antioquia 2019: avales PL, CR, AV, U
I['UNIDOS_ANT'] = m(O['PL'], O['CR'])             # Unidos por Antioquia 2023 (L. F. Suárez): PL + CR
I['PIENSA'] = m(I['ASI'], I['PACTO'], I['APC'])   # Piensa en Grande 2023: aval ASI + coavales Fuerza de la Paz y Colombia Renaciente

ND = None  # sin evidencia suficiente: no se puntúa y se excluye del índice territorial

# patron_regex, partido, score, familia, fuente_principal, n_fuentes, metodo, nota
def o(code):
    s, vals = obs(code)
    return s, ' + '.join(NOMBRE_FUENTE[k] for k in vals), len(vals)

R = []
def add(rx, partido, familia, score=None, fuente='', n=0, metodo='imputado', nota=''):
    R.append(dict(patron_regex=rx, partido=partido, score=score, familia=familia, fuente_principal=fuente,
                  n_fuentes=n, metodo=metodo, nota=nota))

def addo(rx, partido, familia, code, nota=''):
    s, f, n = o(code)
    add(rx, partido, familia, s, f, n, 'observado', nota)

# --- reglas específicas antes que genéricas ---
add(r'CONSEJO COMUNITARIO|YO SOY URAB|CITREP', 'Circunscripciones especiales (afro/CITREP)', 'otros', ND,
    'n/a', 0, 'imputado', 'Sin medición ideológica; excluir del índice. Va antes de MIRA para no capturar "ALTO MIRA".')
# --- candidaturas y listas nacionales añadidas en la revisión 2026-11-06 ---
add(r'^COALICI[OÓ]N COLOMBIA$', 'Coalición Colombia (S. Fajardo, 2018)', 'centro', I['CCOL'],
    'LAPOP 2018 (calibrado) + CHES/PREPPS/V-Party (AV, Polo)', 3, 'imputado',
    'R1+R3: Compromiso Ciudadano (Fajardo, LAPOP calibrado) + Alianza Verde (C. López) + Polo (J. E. Robledo). '
    'La FM 2017: https://www.lafm.com.co/politica/coalicion-colombia-la-alianza-sergio-fajardo-claudia-lopez-jorge-robledo')
add(r'^(PARTIDO )?SOMOS$', 'Somos (V. Morales, 2018)', 'conservador', I['SOMOS'], 'CHES-LA 2020 + PREPPS 2018-19 + V-Party v2 (CD, CR)', 3,
    'imputado', 'R1: V. Morales declinó y adhirió a Duque; parte del partido apoyó a Vargas Lleras (El Espectador; El Colombiano 2018: '
    'https://www.elcolombiano.com/elecciones-2018-colombia/partido-de-viviane-morales-adhirio-a-german-vargas-lleras-LD8665683). Media CD-CR.')
add(r'ESTAMOS LISTAS', 'Estamos Listas', 'progresista', I['PACTO'], 'Pacto Histórico (imputado)', 0, 'imputado',
    'R1 (adhesión): respaldó a Francia Márquez en la consulta del Pacto 2022, aunque declaró no integrar la coalición '
    '(El Colombiano 2022: https://www.elcolombiano.com/colombia/politica/estamos-listas-apoya-a-francia-marquez-en-consulta-del-pacto-historico-DD16408946). Confianza baja.')
add(r'LISTA DE OVIEDO|CON TODA POR COLOMBIA', 'Con Toda por Colombia (J. D. Oviedo, Senado 2026)', 'centroderecha', I['GRAN'],
    'Gran Consulta (imputado)', 0, 'imputado', 'R1: Oviedo compitió en La Gran Consulta 2026 y fue fórmula vicepresidencial de P. Valencia '
    '(Publimetro 2026-03-12; Cambio 2026). Confianza baja: Oviedo es más moderado que la media de la consulta.')
add(r'OX[IÍ]GENO', 'Verde Oxígeno (I. Betancourt)', 'centroderecha', I['CRLAU'], 'CHES-LA 2020 + PREPPS 2018-19 + V-Party v2 (CR, U)', 3,
    'imputado', 'R1: lista conjunta CR-La U-MSN-Oxígeno 2026; en 2022 Betancourt apoyó a R. Hernández en 2.ª vuelta. '
    'Antes caía por error en el patrón PARTIDO VERDE (Alianza Verde).')
add(r'ROMPER EL SISTEMA', 'Romper el Sistema (S. Botero, 2026)', 'independiente', ND, 'n/a', 0, 'imputado',
    'Sin puntuar: candidatura por firmas sin aval ni coalición; la prensa no coincide (Primicias: extrema derecha; Guarumo: centroderecha; '
    'él se declara de ultraderecha en seguridad y de izquierda en lo social, El País 2026). Sin método reproducible.')
add(r'F\.?A\.?M\.?I\.?L\.?I\.?A', 'Coalición F.A.M.I.L.I.A (M. Lizcano, 2026)', 'independiente', ND, 'n/a', 0, 'imputado',
    'Sin puntuar: ASI + movimiento propio + ALMA; Lizcano fue ministro de Petro y se presenta "contra los extremos" (El País; Cambio 2026).')
add(r'NUEVO LIBERALISMO', 'Nuevo Liberalismo', 'centro', I['NL'], 'V-Party v2 (1986) + coaliciones', 1, 'imputado',
    'R1/R2: media de V-Party 1986 (-0.24), Coalición Centro Esperanza 2022 y Gran Consulta 2026 (J. M. Galán).')
addo(r'CENTRO DEMOCR', 'Centro Democrático', 'derecha', 'CD')
add(r'CENTRO ESPERANZA', 'Coalición Centro Esperanza (2022)', 'centro', I['CESP'], 'LAPOP 2018 (calibrado) + CHES/PREPPS/V-Party (AV)', 2,
    'imputado', f'R1+R3: media de Fajardo según ciudadanos LAPOP calibrado ({FAJARDO}) y Alianza Verde.')
add(r'PACTO HIST', 'Pacto Histórico', 'progresista', I['PACTO'], 'CHES-LA 2020 + PREPPS 2018-19 + V-Party v2', 3, 'imputado',
    'R1: media de Lista de la Decencia 2018 (Colombia Humana-UP-MAIS) y Polo Democrático, sus miembros observados.')
addo(r'INDEPENDIENTES POLO|POLO DEMOCR', 'Polo Democrático Alternativo', 'progresista', 'PDA', 'V-Party: dato de 2010.')
add(r'COLOMBIA HUMANA|LISTA DE LA DECENCIA', 'Colombia Humana', 'progresista', O['DEC'], 'CHES-LA 2020 + PREPPS 2018-19', 2,
    'observado', 'Medido como Lista de la Decencia 2018 (Colombia Humana-UP-MAIS).')
add(r'UNI[OÓ]N PATRI', 'Unión Patriótica', 'progresista', O['DEC'], 'CHES-LA 2020 + PREPPS 2018-19', 2, 'imputado',
    'R1: miembro de Lista de la Decencia 2018 y del Pacto.')
add(r'\bMAIS\b|MOVIMIENTO ALTERNATIVO IND', 'MAIS', 'progresista', O['DEC'], 'CHES-LA 2020 + PREPPS 2018-19', 2, 'imputado',
    'R1: miembro de Lista de la Decencia 2018; Frente Amplio 2026.')
addo(r'\bCOMUNES\b|FUERZA ALTERNATIVA REVOLUCIONARIA', 'Comunes (ex-FARC)', 'progresista', 'FARC', 'Solo PREPPS.')
add(r'FUERZA DE LA PAZ', 'La Fuerza de la Paz', 'progresista', I['PACTO'], 'Pacto Histórico (imputado)', 0, 'imputado',
    'R1: aliado del Pacto (2022-23) y del Frente Amplio 2026 (R. Barreras).')
add(r'FRENTE AMPLIO', 'Frente Amplio Unitario (2026)', 'progresista', I['PACTO'], 'Pacto Histórico (imputado)', 0, 'imputado',
    'R1: coalición de La Fuerza, MAIS, Demócrata y Agenda Progresista que respaldó a I. Cepeda (Cambio, 2025).')
add(r'FRENTE POR LA VIDA', 'Consulta Frente por la Vida (2026)', 'progresista', I['PACTO'], 'Pacto Histórico (imputado)', 0,
    'imputado', 'R1: consulta de D. Quintero y R. Barreras, alineada con el Pacto.')
add(r'FUERZA CIUDADANA', 'Fuerza Ciudadana', 'progresista', I['PACTO'], 'Pacto Histórico (imputado)', 0, 'imputado',
    'R1: integró el Pacto en 2022 (C. Caicedo). Confianza media.')
add(r'^(PARTIDO |MOVIMIENTO )?INDEPENDIENTES$', 'Independientes (D. Quintero)', 'progresista', I['PACTO'],
    'Pacto Histórico (imputado)', 0, 'imputado',
    'R1: el Pacto y la UP adhirieron a Upegui (Independientes) en 2023 (Noticias Caracol; comunicado UP ago-2023). '
    'En 2019 fue GSC de Quintero sin aval de partido: aplicar con cautela a 2019.')
add(r'CONSULTA DE LAS SOLUCIONES|CLAUDIA L[OÓ]PEZ|CON CLAUDIA', 'Claudia López (2026)', 'verde', O['AV'], 'CHES-LA 2020 + PREPPS 2018-19 + V-Party v2', 3,
    'imputado', 'R2: trayectoria en Alianza Verde.')
add(r'ALIANZA VERDE, EN MARCHA', 'Coalición AV-En Marcha-ASI (2026)', 'verde', I['APC'], 'CHES-LA 2020 + PREPPS 2018-19 + V-Party v2', 3,
    'imputado', 'R1: único miembro observado = Alianza Verde.')
add(r'ALIANZA POR COLOMBIA', 'Alianza por Colombia (2026)', 'verde', I['APC'], 'CHES-LA 2020 + PREPPS 2018-19 + V-Party v2', 3,
    'imputado', 'R1: AV, En Marcha, Demócrata, Colombia Renaciente y ASÍ (Valora Analitik); único observado = AV.')
addo(r'ALIANZA VERDE|PARTIDO VERDE', 'Alianza Verde', 'verde', 'AV')
add(r'EN MARCHA', 'En Marcha', 'verde', I['APC'], 'Alianza Verde (imputado)', 0, 'imputado',
    'R1: Centro Esperanza 2022 y Alianza por Colombia 2026.')
add(r'ECOLOGISTA', 'Partido Ecologista Colombiano', 'otros', ND, 'n/a', 0, 'imputado',
    'Sin puntuar: avaló a M. Polo Polo (oposición) en 2022 y se declaró de gobierno en 2023 (Semana; El País 2023). Evidencia contradictoria.')
add(r'COLOMBIA RENACIENTE', 'Colombia Renaciente', 'verde', I['APC'], 'Alianza Verde (imputado)', 0, 'imputado',
    'R1: Alianza por Colombia 2026; confianza baja.')
add(r'DEM[OÓ]CRATA COLOMBIANO', 'Partido Demócrata Colombiano', 'otros', ND, 'n/a', 0, 'imputado',
    'Sin puntuar: aparece en el Frente Amplio (Cambio) y en Alianza por Colombia (Valora) y en 2026 avaló a Miguel Uribe Londoño, ex-CD '
    '(El Espectador; Asuntos Legales 2026). Alineaciones contradictorias.')
add(r'PIENSA EN GRANDE', 'Piensa en Grande (L. Pérez, 2023)', 'verde', I['PIENSA'], 'avales (ASI, Fuerza de la Paz, C. Renaciente)', 0,
    'imputado', 'R4: aval ASI y coavales Fuerza de la Paz, Colombia Renaciente, ADA y Gente en Movimiento (La Silla Vacía 2023); '
    'se promedian los puntuados. Cadena de imputación: confianza baja.')
add(r'DIGNIDAD|COMPROMISO CIUDADANO|\bRENACE\b', 'Dignidad & Compromiso / Compromiso Ciudadano / Renace', 'centro',
    I['CESP'], 'LAPOP 2018 (calibrado) + Alianza Verde', 0, 'imputado',
    'R1+R3: partido de S. Fajardo y J. Robledo (Centro Esperanza 2022). Renace = lista Fajardo-Robledo al Concejo de Medellín 2023.')
add(r'AHORA COLOMBIA', 'Ahora Colombia (2026)', 'centroderecha', I['AHORA'], 'coalición', 0, 'imputado',
    'R1: Dignidad & Compromiso + MIRA. Coalición heterogénea: confianza baja.')
add(r'ES EL MOMENTO DE ANTIOQUIA', 'Es el Momento de Antioquia (A. Gaviria, 2019)', 'centroderecha', I['MOMENTO'], 'avales', 0,
    'imputado', 'R4: avales Liberal, Cambio Radical, Alianza Verde y La U (El Colombiano 2019).')
add(r'UNIDOS POR ANTIOQUIA', 'Unidos por Antioquia (L. F. Suárez, 2023)', 'centroderecha', I['UNIDOS_ANT'], 'avales', 0,
    'imputado', 'R4: respaldo de Partido Liberal y Cambio Radical.')
add(r'^LIBERAL|PARTIDO LIBERAL', 'Partido Liberal', 'liberal', O['PL'], 'CHES-LA 2020 + PREPPS 2018-19 + V-Party v2', 3, 'observado')
add(r'CR-LAU', 'Coalición CR-La U-MSN-Oxígeno (Cámara Antioquia 2026)', 'centroderecha', I['CRLAU'],
    'CHES-LA 2020 + PREPPS 2018-19 + V-Party v2', 3, 'imputado', 'R1: miembros observados CR y La U (Salvación y Verde Oxígeno sin medición).')
add(r'CAMBIO RADICAL.{0,5}ALMA|\bALMA\b', 'Cambio Radical-ALMA (2026)', 'centroderecha', I['ALMA'],
    'CHES-LA 2020 + PREPPS 2018-19 + V-Party v2 (CR) + CHES-LA (CJL)', 3, 'imputado',
    'R1: lista conjunta con CR; ALMA agrupa a Colombia Justa Libres (L. Ríos, n.º 2 de la lista), Liga, ADA y Gente en Movimiento '
    '(El Espectador; Blu Radio 2025). Media de los miembros observados CR y CJL.')
add(r'^JUNTOS$', 'Juntos (Medellín 2023)', 'centroderecha', I['JUNTOS'], 'coalición', 0, 'imputado',
    'R1: coalición Cambio Radical + MIRA + La U (Telemedellín 2023).')
addo(r'CAMBIO RADICAL', 'Cambio Radical', 'centroderecha', 'CR')
addo(r'PARTIDO DE LA U\b|UNI[OÓ]N POR LA GENTE|UNIDAD NACIONAL', 'Partido de la U', 'centroderecha', 'U')
add(r'LIGA (DE )?GOBERNANTES', 'Liga de Gobernantes Anticorrupción (R. Hernández)', 'centroderecha', I['EQUIPO'],
    'coalición 2.ª vuelta 2022', 0, 'imputado', 'R1: en la 2.ª vuelta de 2022 lo respaldaron CD, PCC, CR y La U.')
add(r'EQUIPO POR COLOMBIA', 'Equipo por Colombia (F. Gutiérrez, 2022)', 'centroderecha', I['EQUIPO'], 'coalición', 0, 'imputado',
    'R1: PCC, CR y La U + adhesión del CD.')
add(r'^(PARTIDO POL[IÍ]TICO )?CREEMOS$', 'Creemos', 'centroderecha', I['EQUIPO'], 'coalición', 0, 'imputado',
    'R1: partido de F. Gutiérrez; coalición que respaldó su candidatura presidencial de 2022.')
add(r'GRAN CONSULTA', 'La Gran Consulta por Colombia (2026)', 'derecha', I['GRAN'], 'coalición', 0, 'imputado',
    'R1: CD (Paloma Valencia, 67 % en Antioquia) + resto de centroderecha (Equipo por Colombia).')
add(r'POR ANTIOQUIA FIRME', 'Por Antioquia Firme (A. J. Rendón, 2023)', 'centroderecha', I['FIRME'], 'avales', 0, 'imputado',
    'R4: GSC con respaldo del CD y coaval del Partido Liberal (Cambio; El Tiempo 2023). El candidato es militante del CD.')
add(r'DEFENSORES DE LA PATRIA', 'Defensores de la Patria', 'derecha', O['CD'], 'Centro Democrático (imputado)', 0, 'imputado',
    'R1: partido de A. de la Espriella; fusión pedida con Salvación Nacional y alianza con CD (research/04).')
add(r'SALVACI[OÓ]N NACIONAL', 'Salvación Nacional', 'derecha', I['SN'], 'V-Party v2 (1991) + alianzas', 1, 'imputado',
    'R2: media de V-Party MSN 1991 (0.62) y CD (aliado 2022-2026).')
add(r'ITAGUI SOMOS TODOS - PARTIDO CONSERVADOR|PARTIDO CONSERVADOR|CONSERVADOR COLOMBIANO', 'Partido Conservador', 'conservador',
    O['PCC'], 'CHES-LA 2020 + PREPPS 2018-19 + V-Party v2', 3, 'observado', 'También cubre coaliciones con "PARTIDO CONSERVADOR" en el nombre.')
add(r'NUEVA FUERZA DEMOCR', 'Nueva Fuerza Democrática', 'conservador', O['PCC'], 'Partido Conservador (imputado)', 0, 'imputado',
    'R2: partido de A. Pastrana, escisión conservadora.')
addo(r'COLOMBIA JUSTA LIBRES', 'Colombia Justa Libres', 'conservador', 'CJL', 'Solo CHES-LA.')
addo(r'\bMIRA\b|RENOVACI[OÓ]N ABSOLUTA', 'MIRA', 'conservador', 'MIRA')
addo(r'OPCI[OÓ]N CIUDADANA', 'Opción Ciudadana', 'centroderecha', 'OC')
add(r'ALIANZA SOCIAL INDEPENDIENTE|\(ASI\)|\bASI\b', 'Alianza Social Independiente (ASI)', 'verde', I['ASI'],
    'CHES-LA 2020 + PREPPS 2018-19 (Decencia, AV)', 2, 'imputado',
    'R1: miembro de la Lista de la Decencia 2018 (ASI-UP-MAIS) y de Alianza por Colombia 2026. Avales locales muy heterogéneos.')
# --- etiquetas locales sin aval verificable: no se puntúan ---
for rx, nom, nota in [
    (r'\bAICO\b|AUTORIDADES IND', 'AICO', 'Movimiento étnico con avales pragmáticos; sin medición experta ni coalición nacional estable.'),
    (r'PARTIDO ADA|ALIANZA DEMOCR[AÁ]TICA AMPLIA|AFROCOLOMBIANA|REIVINDICACI[OÓ]N [EÉ]TNICA', 'ADA / PRE',
     'Sin medición. ADA coavaló a L. Pérez 2023 y luego integró ALMA 2026; PRE es étnico. Alineaciones contradictorias.'),
    (r'GENTE EN MOVIMIENTO', 'Gente en Movimiento', 'Partido de M. Lizcano (ministro de Petro 2022-25) que en 2026 integró ALMA con CR. Alineación contradictoria.'),
    (r'TODOS SOMOS COLOMBIA', 'Todos Somos Colombia (J. A. Trujillo, 2018)', 'Movimiento cristiano pequeño sin coalición verificada.'),
    (r'TU PUEDES|EL PARCHE', 'Mauricio Tobón (2019, 2023)', 'GSC sin aval de partido.'),
    (r'SEGUIMOS CONTANDO CON VOS|^QUEREMOS$|^TODOS JUNTOS$', 'GSC Medellín 2019', 'GSC sin aval verificado.'),
    (r'GRUPO SIGNIFICATIVO|COALICI[OÓ]N|NOS UNE|BELLO EN SERIO|ENVIGADO|RIONEGRO|ITAGUI|TOLA PRIMERO|AQUI SUMAMOS|^UNIDOS POR|ALCALDE$', 'GSC y coaliciones locales',
     'Genérico: sin aval verificable. Revisar caso a caso (punto 5 de la metodología).'),
]:
    add(rx, nom, 'independiente', ND, 'n/a', 0, 'imputado', 'Sin puntuar; excluir del índice. ' + nota)


def sin_tildes(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')


def norm(s):
    return sin_tildes((s or '').upper()).strip()


def match(name):
    n = norm(name)
    for r in R:
        if re.search(sin_tildes(r['patron_regex']), n):  # acentos opcionales: se comparan sin tildes
            return r
    return None


# R1 para coaliciones que nombran a sus partidos ("PARTIDO CONSERVADOR COLOMBIANO - POLO DEMOCRATICO"): antes ganaba el
# primer patrón y la coalición heredaba el score de un solo socio. Ahora: media de los socios puntuados (como CR-LAU).
SOCIOS = [  # patrón del socio dentro de la etiqueta, score (None = socio sin medición: no entra a la media)
    (r'CENTRO DEMOCR', O['CD']), (r'CONSERVADOR', O['PCC']), (r'NUEVO LIBERALISMO', I['NL']),
    (r'(?<!NUEVO )\bLIBERAL\b', O['PL']), (r'CAMBIO RADICAL', O['CR']),
    (r'PARTIDO DE LA U\b|\bLA U\b|UNIDAD NACIONAL|SOCIAL DE (LA )?UNIDAD', O['U']),
    (r'ALIANZA VERDE|PARTIDO (ALIANZA )?VERDE(?! OXIGENO)', O['AV']), (r'POLO DEMOCR', O['PDA']),
    (r'\bMIRA\b', O['MIRA']), (r'COLOMBIA JUSTA', O['CJL']), (r'\bASI\b|ALIANZA SOCIAL INDEP', I['ASI']),
    (r'\bMAIS\b', O['DEC']), (r'UNION PATRI|\bUP\b', O['DEC']), (r'COLOMBIA HUMANA', O['DEC']), (r'\bCOMUNES\b', O['FARC']),
    (r'PACTO HIST', I['PACTO']), (r'FUERZA DE LA PAZ', I['PACTO']), (r'COLOMBIA RENACIENTE', I['APC']),
    (r'EN MARCHA', I['APC']), (r'DIGNIDAD', I['CESP']), (r'\bCREEMOS\b', I['EQUIPO']), (r'SALVACION NACIONAL', I['SN']),
    (r'OPCION CIUDADANA', O['OC']), (r'\bAICO\b', None), (r'\bA\.?D\.?A\b', None), (r'GENTE EN MOVIMIENTO', None),
    (r'DEMOCRATA COLOMBIANO', None),
]
COAL_MANUAL = r'DECENCIA|CENTRO ESPERANZA|ALIANZA VERDE, EN MARCHA|CR-LAU|ALMA'  # ya tienen fila propia


def coaliciones_explicitas():
    """Antepone a R una fila exacta (^etiqueta$) por cada etiqueta de los datos que nombra 2+ partidos."""
    labels = set()
    for f in (ROOT / 'app/public/data/elecciones').glob('*/*/municipios.json'):
        d = json.loads(f.read_text(encoding='utf-8'))
        labels |= {x.get('p') or x.get('n') for x in d.get('parts', []) + d.get('cands', [])}
    fam = {r['score']: r['familia'] for r in reversed(R) if r['score'] is not None}
    nuevas = []
    for lab in sorted(filter(None, labels)):
        n = norm(lab)
        if re.search(COAL_MANUAL, n):
            continue
        socios = sorted((mt.start(), s) for rx, s in SOCIOS if (mt := re.search(rx, n)))
        if len(socios) < 2:
            continue
        sc = [s for _, s in socios if s is not None]
        nuevas.append(dict(patron_regex='^' + re.sub(r'([.^$*+?()\[\]{}|\\])', r'\\\1', n) + '$', partido=f'Coalición explícita: {lab}',
                           score=m(*sc) if sc else ND, familia=fam.get(sc[0], 'centro') if sc else 'independiente',
                           fuente_principal='socios nombrados en la etiqueta', n_fuentes=0, metodo='imputado',
                           nota=f'R1: media de {len(sc)} de {len(socios)} socios puntuados.'))
    R[:0] = nuevas
    return len(nuevas)


def write():
    out = ROOT / 'data/out/ideologia_partidos.csv'
    with open(out, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(R[0]))
        w.writeheader()
        for r in R:
            w.writerow({**r, 'score': '' if r['score'] is None else f"{r['score']:.3f}"})
    js = [{'re': r['patron_regex'], 'partido': r['partido'], 'score': r['score'], 'familia': r['familia'],
           'fuente': r['fuente_principal'] or 'n/a', 'metodo': r['metodo']} for r in R]
    (ROOT / 'app/src/lib/ideologia.json').write_text(json.dumps(js, ensure_ascii=False, indent=1), encoding='utf-8')


def check():
    # orden: lo específico gana
    assert match('NUEVO LIBERALISMO')['partido'] == 'Nuevo Liberalismo'
    assert match('PARTIDO LIBERAL COLOMBIANO')['partido'] == 'Partido Liberal'
    assert match('COLOMBIA RENACIENTE')['partido'] == 'Colombia Renaciente'
    assert match('RENACE')['familia'] == 'centro'
    assert match('CONSEJO COMUNITARIO ALTO MIRA Y FRONTERA')['familia'] == 'otros'
    assert match('PARTIDO CENTRO DEMOCRÁTICO')['partido'] == 'Centro Democrático'
    assert match('PARTIDO POLITICO CREEMOS')['partido'] == 'Creemos'
    assert match('COALICION PROFE PIOLO CREAMOS')['familia'] == 'independiente'
    assert match('ALIANZA SOCIAL INDEPENDIENTE (ASI)')['partido'].startswith('Alianza Social')
    assert match('INDEPENDIENTES')['familia'] == 'progresista'
    assert match('PACTO HISTÓRICO SENADO')['partido'] == 'Pacto Histórico'
    assert match('COALICIÓN CAMBIO RADICAL - ALMA')['partido'] == 'Cambio Radical-ALMA (2026)'
    assert match('CR-LAU-MSN-OXI')['partido'].startswith('Coalición CR-La U')
    assert match('ITAGUI SOMOS TODOS - PARTIDO CONSERVADOR')['partido'] == 'Partido Conservador'
    # revisión 2026-11-06
    assert match('PARTIDO LIGA GOBERNANTES ANTICORRUPCION - LIGA')['partido'].startswith('Liga')
    assert match('PARTIDO VERDE OXIGENO')['partido'].startswith('Verde Oxígeno')
    assert match('ALMA')['partido'] == 'Cambio Radical-ALMA (2026)' and match('PALMAS UNIDAS') is None
    assert match('COALICION COLOMBIA')['partido'].startswith('Coalición Colombia')
    assert match('COALICION COLOMBIA HUMANA')['partido'] == 'Colombia Humana'
    assert match('SOMOS')['partido'].startswith('Somos') and match('SOMOS SABANETA') is None
    assert match('CON CLAUDIA IMPARABLES')['partido'].startswith('Claudia')
    assert match('ASI VERDE')['partido'].startswith('Alianza Social')
    assert match('PARTIDO DEMOCRATA COLOMBIANO')['score'] is None
    c = match('PARTIDO CONSERVADOR COLOMBIANO - POLO DEMOCRATICO')
    assert c['metodo'] == 'imputado' and abs(c['score'] - mean([O['PCC'], O['PDA']])) < 1e-3, c
    assert abs(match('COALICION PARTIDOS CAMBIO RADICAL - COLOMBIA JUSTA LIBRES - MIRA')['score']
               - mean([O['CR'], O['CJL'], O['MIRA']])) < 1e-3
    assert match('COALICION LISTA DE LA DECENCIA (ASI,UP,MAIS)')['score'] == O['DEC']
    # orden de la escala: izquierda < centro < derecha
    assert O['FARC'] < O['PDA'] < O['DEC'] < O['AV'] < O['PL'] < O['U'] < O['CR'] < O['PCC'] < O['CD']
    assert all(r['score'] is None or -1 <= r['score'] <= 1 for r in R)


def coverage(top=60):
    """Cobertura sobre las etiquetas más votadas en Antioquia 2019-2026 (canon + archivos pedidos)."""
    import duckdb
    tot = {}
    q = f"""select coalesce(partido_nombre, partido_norm) p, sum(votos) v
            from read_parquet('{(ROOT / 'data/canon').as_posix()}/*.parquet', union_by_name=true)
            where eleccion_id is not null and coalesce(partido_nombre, partido_norm) is not null group by 1"""
    for p, v in duckdb.sql(q).fetchall():
        tot[norm(p)] = tot.get(norm(p), 0) + v
    for f in (ROOT / 'app/public/data/elecciones').glob('*/*/municipios.json'):
        d = json.loads(f.read_text(encoding='utf-8'))
        for x in d.get('parts', []) + d.get('cands', []):
            tot.setdefault(norm(x.get('p') or x.get('n')), 0)
    with open(ROOT / 'data/out/congreso2026_antioquia_municipio_candidato.csv', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            tot.setdefault(norm(r['partidoNombre']), 0)
    ranked = sorted(tot.items(), key=lambda kv: -kv[1])
    miss = [(p, v) for p, v in ranked[:top] if match(p) is None]
    scored = sum(v for p, v in ranked if (r := match(p)) and r['score'] is not None)
    print(f'reglas={len(R)}  top{top} sin regla={len(miss)}  votos con score={scored / sum(tot.values()):.1%}')
    for p, v in miss:
        print('  SIN REGLA', v, p)
    return ranked


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print('coaliciones explícitas:', coaliciones_explicitas())
    check()
    write()
    for k, v in sorted(O.items(), key=lambda kv: kv[1]):
        print(f'{k:5s} {v:+.3f}', {s: round(x, 3) for s, x in obs(k)[1].items()})
    print('Fajardo LAPOP calibrado', FAJARDO, ' imputados:', I)
    if '--cobertura' in sys.argv:
        coverage()
