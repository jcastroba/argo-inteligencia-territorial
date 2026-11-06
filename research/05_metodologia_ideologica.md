# 05 · Metodología de clasificación ideológica de partidos y territorios

Fecha: 2026-11-06. Sustituye la clasificación provisional de `app/src/lib/familias.js`.
Script reproducible: `python scripts/ideologia_partidos.py --cobertura`. Sus salidas son `data/out/ideologia_partidos.csv` y `app/src/lib/ideologia.json`.

**Escala.** Va de −1 (lo más progresista o de izquierda) a +1 (lo más conservador o de derecha). Es la dimensión izquierda-derecha *general* que usan las encuestas a expertos. Combina la dimensión económica (Estado/mercado) con la sociocultural (GAL-TAN). En Colombia ambas están muy correlacionadas: en CHES-LA, `lrecon` y `galtan` tienen r = 0,94 entre los partidos colombianos.

---

## 1. Fuentes revisadas

| Fuente | Qué mide | Escala original | Partidos colombianos | ¿Entra al score? |
|---|---|---|---|---|
| **CHES-LA 2020** (Chapel Hill Expert Survey, América Latina; Martínez-Gallardo, de la Cerda, Hartlyn et al.) | Ubicación del partido según expertos (`lrgen`; 14 expertos por partido en Colombia) | 0–10 | PL, CD, CR, U, PCC, AV, MIRA, PDA, Opción Ciudadana, Lista de la Decencia, Colombia Justa Libres (+ Duque) | **Sí** |
| **PREPPS Latam 2018-19 v3** (Wiesehomeier, Singer y Ruth-Lovell 2022; sucesora de la encuesta Wiesehomeier y Benoit 2006-07) | Expertos, dimensión "Left-Right" general (n ≈ 50 por partido) | 1–20 | AV, CD, Decencia, CR, PCC, FARC, PL, U, OC, MIRA, PDA | **Sí** |
| **V-Party v2** (V-Dem; Lührmann et al. 2020) | Expertos, `v2pariglef` (economía izquierda-derecha), versión `_osp` | 0–6 | CD, PCC, CR, U, PL, AV (2018); PDA (2010); Nuevo Liberalismo (1986); MSN (1991) | **Sí** (última elección codificada) |
| **PELA-USAL** (Élites Parlamentarias, Univ. de Salamanca), Boletín 32 (2008), legislatura 2006-2010 | Autoubicación de los representantes, media por partido | 1–10 | PDA 2,25 · PL 3,61 · CR 5,23 · U 5,60 · PCC 6,60 | No: solo validación (antigua y comprimida hacia el centro) |
| **Manifesto Project (MARPOR)** MPDS2024a | `rile` de programas presidenciales (1998-2018) | −100…+100 | 8 partidos o candidaturas | No: solo validación (validez baja, ver §4) |
| **LAPOP / Barómetro de las Américas 2018** (Observatorio de la Democracia, Uniandes; microdatos) | Ubicación ciudadana de candidatos (`colvb11*`) y autoubicación (`l1`) | 1–10 | Petro, De la Calle, Fajardo, Vargas Lleras, Duque | Solo para calibrar a Fajardo (regla R3) y para la corrección departamental |
| Baker y Greene | Posiciones de partido construidas a partir de PELA y Wiesehomeier-Benoit | — | Derivada | No: es derivada de fuentes ya cubiertas |
| CHES-LA 2023/2024 | Segunda ola anunciada | — | No estaba publicada en chesdata.eu el 2026-11-06 | Pendiente |
| V-Party v3 | — | — | No está publicada: v2 cubre hasta 2019 | Pendiente |
| Registraduría / MOE | No publican una tipología ideológica: solo personería y avales | — | — | No |
| Literatura (Wills-Otero, Gutiérrez Sanín, Batlle, Basset, Pachón) | Cualitativa: sistema de partidos fragmentado, personalista y con baja congruencia programática | — | — | Respalda las limitaciones (§6) |

Descargas usadas (2026-11-06):
- CHES-LA: `https://github.com/chesdata/chesdata.github.io/releases/download/ches-la/ches_la_2020_aggregate_level_v01.csv`
- PREPPS: `https://doi.org/10.7910/DVN/TYVFC3` (archivo `PREPPS Latam V3.tab`, `dimensionname == "Left-Right"`)
- V-Party: paquete R `vdeminstitute/vdemdata`, archivo `data/vparty.RData`
- PELA: `https://oir.org.es/pela/wp-content/uploads/2019/02/BOLETIN_COLOMBIA_VALORACIONESPARTIDOPOLITICO_2008.pdf`
- MARPOR: MPDS2024a, filtrado por `countryname == "Colombia"`
- LAPOP: `Colombia LAPOP AmericasBarometer 2018 v1.0_W.dta`, ponderado con `wt`

## 2. Reescalado y combinación

Cada fuente experta se lleva a [−1, 1] con una transformación lineal sobre sus extremos teóricos. No se estandariza con z-score, porque eso borraría la información sustantiva de que un partido esté "en el extremo" o "en el centro":

- CHES: s = (x − 5) / 5
- PREPPS: s = (x − 10,5) / 9,5
- V-Party `_osp`: s = (x − 3) / 3

**Score observado = media simple de las fuentes expertas disponibles** (entre 1 y 3), con igual peso. Las tres fuentes concuerdan casi por completo: CHES–PREPPS r = 0,99 (10 partidos), CHES–V-Party r = 0,98 y PREPPS–V-Party r = 0,99. Por eso la media no cambia el orden de ninguna fuente.

| Partido | CHES | PREPPS | V-Party | **Score** | n |
|---|---|---|---|---|---|
| Comunes (FARC) | — | −0,889 | — | **−0,889** | 1 |
| Polo Democrático | −0,529 | −0,673 | −0,629 (2010) | **−0,610** | 3 |
| Lista de la Decencia (Colombia Humana-UP-MAIS) | −0,523 | −0,525 | — | **−0,524** | 2 |
| Alianza Verde | −0,229 | −0,232 | −0,210 | **−0,224** | 3 |
| Partido Liberal | +0,186 | +0,139 | −0,104 | **+0,074** | 3 |
| Partido de la U | +0,300 | +0,412 | +0,161 | **+0,291** | 3 |
| Cambio Radical | +0,529 | +0,562 | +0,436 | **+0,509** | 3 |
| Partido Conservador | +0,686 | +0,781 | +0,618 | **+0,695** | 3 |
| Opción Ciudadana | +0,733 | +0,656 | — | **+0,695** | 2 |
| MIRA | +0,814 | +0,657 | — | **+0,735** | 2 |
| Centro Democrático | +0,843 | +0,878 | +0,684 | **+0,802** | 3 |
| Colombia Justa Libres | +0,840 | — | — | **+0,840** | 1 |

## 3. Reglas de imputación (partidos nuevos o sin medición)

Se aplican en este orden y se documentan en la columna `nota` del CSV:

- **R1 · Coalición.** El score es la media de los scores *observados* de los socios en la coalición o alianza a la que el partido se unió en 2022 o 2026. Ejemplos: Pacto Histórico = media(Decencia, Polo) = **−0,567**; Alianza por Colombia 2026, cuyo único miembro observado es AV, = **−0,224**; Equipo por Colombia 2022 = media(PCC, CR, U, CD) = **+0,574**, y a Creemos se le asigna ese mismo valor; CR-La U-MSN-Oxígeno = media(CR, U) = **+0,400**; Juntos (Concejo de Medellín 2023) = media(CR, MIRA, U) = **+0,512**; Ahora Colombia = media(Dignidad & Compromiso, MIRA) = **+0,345**, con confianza baja.
- **R2 · Sucesión o escisión.** El sucesor hereda el score del predecesor. Así, Colombia Humana toma el de la Lista de la Decencia, Nueva Fuerza Democrática (Pastrana) el del PCC y Comunes el de las FARC. Salvación Nacional = media(V-Party MSN 1991 = +0,62, CD) = **+0,713**. Nuevo Liberalismo = media(V-Party 1986 = −0,24, Centro Esperanza 2022, Gran Consulta 2026) = **+0,134**.
- **R3 · Calibración LAPOP de candidatos.** Si el partido es el vehículo de un candidato que los ciudadanos ubicaron en LAPOP pero no tiene medición experta (Fajardo, por Compromiso Ciudadano y luego Dignidad & Compromiso), la escala ciudadana 1–10 se transforma linealmente a la experta con dos anclas: Petro = Decencia (−0,524) y Duque = CD (+0,802). Fajardo (5,32) queda en **+0,135**. Dignidad & Compromiso y Centro Esperanza = media(Fajardo calibrado, AV) = **−0,044**. La calibración es gruesa: aplicada a Vargas Lleras da +0,17, frente a +0,51 de Cambio Radical.
- **R4 · Etiquetas locales (GSC y coaliciones municipales o departamentales).** El score es la media de los partidos que dieron aval o coaval, con fuente de prensa. Si no hay aval verificable, **no se puntúa** (`score` vacío o `null`, familia `independiente`) y la etiqueta se excluye del índice. No se le asigna 0, porque eso sesgaría el territorio hacia el centro.

Etiquetas locales puntuadas:

| Etiqueta | Candidato | Avales | Score | Fuente |
|---|---|---|---|---|
| POR ANTIOQUIA FIRME (Gob. 2023) | A. J. Rendón | CD + coaval Liberal | +0,438 | Cambio; El Tiempo 2023 |
| UNIDOS POR ANTIOQUIA (Gob. 2023) | L. F. Suárez | Liberal + Cambio Radical | +0,291 | El Colombiano, El Tiempo 2023 |
| PIENSA EN GRANDE (Gob. 2023) | Luis Pérez | Aval ASI + coavales Fuerza de la Paz, Colombia Renaciente, ADA y Gente en Movimiento | −0,388 | La Silla Vacía 2023. Media de los avalistas puntuados; confianza baja (revisado 2026-11-06) |
| ES EL MOMENTO DE ANTIOQUIA (Gob. 2019) | A. Gaviria | Liberal, CR, AV, U (+MAIS) | +0,163 | El Colombiano 2019 |
| INDEPENDIENTES (Medellín 2019/2023; Gob. 2023) | D. Quintero, J. C. Upegui, E. Restrepo | Adhesión del Pacto y la UP a Upegui en 2023 | −0,567 | Noticias Caracol; comunicado UP ago-2023 |
| JUNTOS (Concejo/Asamblea 2023) | lista de M. Á. Iguarán | CR + MIRA + U | +0,512 | Telemedellín 2023 |
| RENACE (Concejo 2023) | lista Fajardo-Robledo | Dignidad & Compromiso | −0,044 | El Espectador 2023 |
| ITAGUI SOMOS TODOS - PARTIDO CONSERVADOR | D. L. Torres | PCC (en el nombre) | +0,695 | Registraduría |

> **Corrección al encargo:** en Medellín 2019, "INDEPENDIENTES" fue el GSC de **Daniel Quintero**, que ganó con 304.034 votos según la Registraduría. No era de Federico Gutiérrez: Gutiérrez no fue candidato en 2019, y en 2023 se presentó por el **Partido Político Creemos**. En 2019 Quintero no tuvo aval del Pacto (el Pacto no existía). Por eso, para 2019 el score −0,567 es una extrapolación hacia atrás de su alineación posterior y está marcada como de baja confianza.

Etiquetas que siguen sin score por falta de aval verificable o por alineaciones contradictorias: Tú Puedes y El Parche (M. Tobón), Seguimos Contando con Vos, Queremos, Todos Juntos, Coalición por Antioquia (J. F. Palau 2019), Coalición Antioquia te Pertenece, Gente en Movimiento, Partido Demócrata Colombiano, Partido Ecologista, Romper el Sistema, Coalición F.A.M.I.L.I.A, AICO, ADA, PRE, las circunscripciones afro y CITREP, y los GSC municipales (Bello Nos Une, Bello en Serio, Envigado Vamos Adelante, Rionegro Nos Une, Tola Primero la Gente, Medellín Nos Une, entre otros). Para puntuarlas hay que añadir una fila con el aval y su fuente.

## 4. Validación externa

- **PELA 2006-10** (5 partidos): Spearman ρ = 0,90 y Pearson r = 0,95 con el score. La única inversión es PL contra PDA en distancia, no en orden. Los legisladores se ubican más al centro que lo que dicen los expertos. Es una compresión conocida de la autoubicación.
- **LAPOP 2018, ubicación ciudadana** de Petro, De la Calle, Vargas Lleras y Duque frente al score de su partido: ρ = 1,0 y r = 0,96.
- **MARPOR:** ρ = 0,43 (8 casos). En Colombia el `rile` de los programas presidenciales casi no discrimina. Todos los programas salen "a la izquierda" (Cambio Radical 2010 = −48, Alianza Verde 2014 = −55) por el peso de las categorías de bienestar y paz. Por eso se excluye del score, en línea con las críticas a MARPOR en sistemas presidenciales y personalistas.

## 5. Índice ideológico territorial

Para un territorio *t* (municipio, comuna o puesto) y una elección o corporación *e*:

```
I(t,e) = Σ_p v(p,t,e) · s(p) / Σ_p v(p,t,e)     con p ∈ etiquetas que tienen score
cobertura(t,e) = Σ_{p con score} v / votos válidos a candidatos o listas (sin blanco, nulo ni no marcado)
```

1. Las etiquetas se asignan con `ideologia.json`. Se normaliza el nombre (mayúsculas, sin tildes: NFD y se quitan las marcas diacríticas) y gana el **primer** patrón que coincide. Por eso los patrones específicos van antes que los genéricos. Al patrón solo se le quitan las tildes, nunca se pasa a mayúsculas: `\b` en mayúscula se convierte en `\B` y cambia de significado. En JS: `new RegExp(sinTildes(r.re)).test(sinTildes(nombre.toUpperCase()))`. Las filas con `score: null` se cuentan en el denominador de cobertura y se excluyen del índice.
2. Los votos por candidato (voto preferente) se suman a su partido. En las consultas se usa la etiqueta de la consulta.
3. **Índice compuesto recomendado:** la media de *I* sobre las elecciones de base partidista (Senado, Cámara y 1.ª vuelta presidencial de 2022 y 2026), con igual peso por elección. Las territoriales (alcaldía, gobernación, concejo, asamblea y JAL) se reportan aparte como **índice local**, porque en ellas pesan los GSC y los avales cruzados (§6).
4. Si `cobertura < 0,60`, el territorio se marca como **"sin dato suficiente"** y no se etiqueta.
5. **Corrección LAPOP opcional (departamental).** I*(t) = I(t) + λ·Δ_dep, con Δ_dep = (l1_Antioquia − l1_nacional) / 4,5. Con LAPOP 2018 (ponderado con `wt`): Antioquia **6,00** (n = 204, IC 95 % ±0,37) y nacional **5,78** (n = 1.555, ±0,13). Eso da Δ = +0,049. **Por defecto λ = 0**, porque la diferencia no es significativa. Además, el índice electoral ya captura la diferencia entre departamentos. Solo conviene usar λ = 1 para comparar Antioquia con otros departamentos en una escala "de opinión" y no "de voto".

Opiniones LAPOP 2018 (medias ponderadas, Antioquia vs. nacional):

| Ítem | Antioquia | Nacional |
|---|---|---|
| Autoubicación izquierda (1) – derecha (10) | 6,00 (25 % en 1-4; 39 % en 7-10) | 5,78 (28 %; 36 %) |
| Aprueba el matrimonio igualitario (`d6`, 1-10) | 4,64 | 4,36 |
| Apoyo al Acuerdo de Paz (`colpropaz1b`, 1-7) | 4,01 | 4,11 |
| Aborto injustificado aun con riesgo para la madre (`w14a`) | 48 % | 38 % |
| "El Estado debe reducir la desigualdad" (`ros4`, 1-7) | 5,46 | 5,37 |
| "El Estado debe ser dueño de las industrias" (`ros1`, 1-7) | 3,87 | 3,82 |

Con n ≈ 200 en Antioquia, las únicas diferencias que vale la pena mencionar son la del aborto y, con cautela, la de la autoubicación. No se encontraron microdatos públicos posteriores a 2018 con el departamento abiertos (las olas 2021 y 2023 requieren registro en LAPOP). Esa actualización queda pendiente.

### Etiquetas territoriales

Los umbrales están anclados en partidos de referencia: AV −0,22, Liberal +0,07, U +0,29, CR +0,51.

| I | Etiqueta |
|---|---|
| ≤ −0,40 | **Fuerte progresista** |
| (−0,40, −0,15] | Progresista |
| (−0,15, +0,15) | Centro / mixto |
| [+0,15, +0,40) | Conservador |
| ≥ +0,40 | **Fuerte conservador** |

Variante relativa, útil dentro de Antioquia porque casi todo el departamento queda a la derecha de cero: z = (I − media ponderada de Antioquia) / desviación estándar ponderada de Antioquia. Los cortes son ±0,5 y ±1,5 DE ("más progresista / más conservador que el promedio antioqueño").

## 6. Limitaciones

1. **Candidatos vs. partidos en lo local.** En alcaldías y gobernaciones se vota por personas. El aval suele ser pragmático, a veces con avales cruzados (ASI, AICO y MAIS avalan a candidatos de cualquier signo). El índice local mide el *partido avalista*, no la persona.
2. **Coaliciones.** Una coalición recibe la media de sus socios, sin ponderar por peso interno. Ahora Colombia (D&C + MIRA) es el caso más heterogéneo.
3. **GSC por firmas.** No tienen ubicación propia. Se excluyen salvo que haya un aval documentado (R4), lo que baja la cobertura en municipios dominados por GSC. Hay que reportar siempre la cobertura.
4. **Temporalidad.** Las fuentes expertas son de 2018-2020. V-Party usa 2010 para el PDA, y 1986 y 1991 para NL y MSN. Los partidos se movieron después: el Liberal y La U se acercaron al gobierno Petro en 2022-23 y luego volvieron a alejarse. CHES-LA 2024 y V-Party v3 deberían reemplazar estos valores en cuanto se publiquen.
5. **Unidimensionalidad.** Un solo eje mezcla economía con valores. MIRA y Colombia Justa Libres son conservadores en lo moral y menos en lo económico (CHES `lrecon` 8,2 y 7,8 frente a `galtan` 9,4 y 9,2).
6. **Imputaciones en cadena** (Piensa en Grande ← ASI ← Decencia y Alianza por Colombia; Estamos Listas y Oviedo ← adhesiones): son de baja confianza y están marcadas en `nota`.
7. **Familia vs. score.** `familia` conserva la tradición partidista para los colores de la app. El `score` es la medida y es lo que debe usarse en cualquier cálculo.

## 7. Cómo actualizar

Para añadir una fila se edita la lista `R` en `scripts/ideologia_partidos.py`: el patrón va **antes** de cualquier patrón más genérico que pueda capturarlo, y la fila lleva fuente y regla. Después se corre `python scripts/ideologia_partidos.py --cobertura`. El script verifica el orden de los patrones y el orden de la escala, y lista las etiquetas sin regla entre las 60 más votadas. Cobertura actual (2026-11-06): 106 reglas (61 manuales + 45 coaliciones explícitas generadas, ver §8), 0 etiquetas sin regla entre las 60 más votadas de Antioquia 2019-2026, y 94 % de los votos a etiquetas con score.

## 8. Revisión 2026-11-06

Auditoría de las reglas de `ideologia.json` y de los fallbacks de `familias.js`, más etiquetas nacionales y departamentales que no tenían score. **No** se tocan los GSC ni las coaliciones municipales con nombre propio (Bello Nos Une, Todos Juntos, etc.): se clasifican aparte, municipio por municipio. Todo se regenera con `python scripts/ideologia_partidos.py --cobertura`. El script tiene aserciones nuevas para cada caso.

### 8.1 Errores de patrón corregidos

| Etiqueta | Antes | Después | Motivo |
|---|---|---|---|
| ALMA (Cámara 2026) y COALICIÓN CAMBIO RADICAL - ALMA | El patrón tenía caracteres de retroceso (`\x08`) en vez de `\b`, así que ALMA nunca coincidía. La coalición recibía +0,509 (CR) | `\bALMA\b`, +0,674 | Error de escritura. El score se recalculó (ver 8.2) |
| PARTIDO VERDE OXIGENO (I. Betancourt 2022; Oxígeno 2026) | −0,224: lo capturaba por error el patrón `PARTIDO VERDE` de Alianza Verde | Fila propia, +0,400 | Falso positivo. R1: lista conjunta CR-La U-MSN-Oxígeno 2026. En 2022 Betancourt apoyó a R. Hernández en la 2.ª vuelta |
| PARTIDO LIGA GOBERNANTES ANTICORRUPCION - LIGA (2023) | Sin regla: el patrón exigía "LIGA DE" | `LIGA (DE )?GOBERNANTES`, +0,574 | Variante del nombre |
| Coaliciones que nombran a sus partidos (45 etiquetas; p. ej. "PARTIDO CONSERVADOR COLOMBIANO - POLO DEMOCRATICO", "COALICION CAMBIO RADICAL - MIRA", "COALICION MIRA - COLOMBIA JUSTA LIBRES") | Heredaban el score del primer patrón que coincidía. Ejemplos: Conservador-Polo = −0,610 (Polo); CR-MIRA = +0,509; CR-CJL-MIRA = +0,509; MIRA-CJL = +0,840 | R1: media de los socios con score. Conservador-Polo = +0,042; CR-MIRA = +0,622; CR-CJL-MIRA = +0,695; MIRA-CJL = +0,787 | El orden de los patrones decidía la ideología de la coalición. Las filas se generan desde los datos con `coaliciones_explicitas()`: patrón exacto `^etiqueta$` y familia del primer socio. Los socios sin medición (AICO, ADA, Gente en Movimiento, Partido Demócrata) no entran a la media, igual que en CR-La U-MSN-Oxígeno |
| Fallbacks de `familias.js` | `PACTO`, `MIRA`, `VERDE`, `ASI\b`, `LIGA` y `COALICI` sin anclar. "UN PACTO POR LA GENTE" quedaba progresista (−1), "+ POR BELMIRA" de derecha (+1) y cualquier "COALICI…" de centro (0). AICO y ASI eran progresistas; MIRA, CJL y Creemos, "derecha" | Solo nombres de partido completos. `COALICI` pasa a independiente (sin score). Las familias se alinean con `ideologia.json`: ASI y Alianza por Colombia → verde, MIRA y CJL → conservador, Creemos y Liga → centroderecha, AICO → sin fallback | En la app, un fallback **sí** da score (el `eje` de la familia), así que estos falsos positivos entraban al índice |

### 8.2 Scores revisados

| Etiqueta | Antes | Después | Regla y fuente |
|---|---|---|---|
| Alianza Social Independiente (ASI) | −0,224 (centro) | **−0,374** (verde) | R1: también fue miembro de la Lista de la Decencia 2018 (ASI-UP-MAIS, la etiqueta misma del tarjetón); media(Decencia, Alianza por Colombia) |
| Cambio Radical-ALMA / ALMA | +0,509 / sin score | **+0,674** | R1: ALMA agrupa a Colombia Justa Libres (L. Ríos, n.º 2 de la lista al Senado), Liga, ADA, Gente en Movimiento y Dignidad Liberal. Media de los miembros observados, CR y CJL. El Espectador, "Cambio Radical y ALMA arman coalición" (2025); Blu Radio, "Nace coalición ALMA con partidos cristianos y minoritarios" (2025) |
| Partido Demócrata Colombiano | −0,395 (verde) | **sin score** (otros) | Alineaciones contradictorias: Frente Amplio (Cambio) y Alianza por Colombia (Valora) en 2026, y aval presidencial 2026 a Miguel Uribe Londoño, ex-CD (El Espectador; Asuntos Legales, "Partido Demócrata avaló a Miguel Uribe Londoño") |
| Piensa en Grande (L. Pérez 2023) | −0,395 (cadena vía Partido Demócrata) | **−0,388** | R4 con los avales reales: ASI + coavales Fuerza de la Paz, Colombia Renaciente, ADA y Gente en Movimiento (La Silla Vacía 2023). Se promedian los tres que tienen score. El valor casi no cambia, pero ya no depende del Partido Demócrata |
| Partido Ecologista Colombiano | −0,224 ("plataforma ambientalista") | **sin score** (otros) | El nombre no es evidencia. Avaló a M. Polo Polo (oposición) en 2022 y se declaró de gobierno en 2023 (Semana; El País 2023) |

### 8.3 Etiquetas nuevas con score (todas `imputado`)

| Etiqueta | Elección | Score | Regla y fuente |
|---|---|---|---|
| COALICION COLOMBIA (S. Fajardo) | Presidencia 2018, 1.ª vuelta (733 mil votos en Antioquia) | **−0,233** (centro) | R1+R3: media(Fajardo con LAPOP calibrado +0,135, Alianza Verde, Polo). La coalición fue Compromiso Ciudadano + AV (C. López) + Polo (J. E. Robledo): La FM 2017, https://www.lafm.com.co/politica/coalicion-colombia-la-alianza-sergio-fajardo-claudia-lopez-jorge-robledo . Es coherente con Centro Esperanza (−0,044), que no tiene al Polo |
| SOMOS (V. Morales) | Cámara/Senado/Presidencia 2018 | **+0,655** (conservador) | R1: Morales declinó y adhirió a Duque; parte del partido apoyó a Vargas Lleras. Media(CD, CR). El Colombiano 2018: https://www.elcolombiano.com/elecciones-2018-colombia/partido-de-viviane-morales-adhirio-a-german-vargas-lleras-LD8665683 ; El Espectador 2018 |
| ESTAMOS LISTAS | Concejo 2019, Senado 2022 | **−0,567** (progresista) | R1 (adhesión): respaldó a Francia Márquez en la consulta del Pacto 2022 (El Colombiano: https://www.elcolombiano.com/colombia/politica/estamos-listas-apoya-a-francia-marquez-en-consulta-del-pacto-historico-DD16408946). Confianza baja, porque declaró no integrar la coalición |
| CON CLAUDIA IMPARABLES | Presidencia 2026 | **−0,224** (verde) | R2: la misma fila de Claudia López (trayectoria en AV) que ya puntuaba su consulta |
| LA LISTA DE OVIEDO - CON TODA POR COLOMBIA | Senado 2026 | **+0,688** (centroderecha) | R1: Oviedo compitió en La Gran Consulta y fue fórmula vicepresidencial de P. Valencia (Publimetro, 2026-03-12). Confianza baja: Oviedo es más moderado que la media de la consulta |
| PARTIDO VERDE OXIGENO / OXÍGENO | Presidencia 2022, Senado 2026 | **+0,400** | Ver 8.1 |

### 8.4 Revisadas y dejadas sin score (evidencia insuficiente o contradictoria)

| Etiqueta | Motivo |
|---|---|
| ROMPER EL SISTEMA (S. Botero, Presidencia 2026, 30 mil votos) | Candidatura por firmas, sin aval ni coalición. La prensa no coincide: Primicias habla de "extrema derecha", Guarumo de "centroderecha" y él se declara "ultraderecha en seguridad, izquierda en lo social" (El País 2026). No hay un método reproducible |
| COALICION F.A.M.I.L.I.A (M. Lizcano, Presidencia 2026) | ASI + movimiento propio + ALMA. Lizcano fue ministro de Petro y se presenta "contra los extremos" (El País; Cambio 2026) |
| GENTE EN MOVIMIENTO | Partido de M. Lizcano: de gobierno en 2022-25, coavaló a L. Pérez en 2023 y en 2026 entró a ALMA con CR. Su personería fue anulada en 2025 (Consejo de Estado) |
| AICO, ADA, PRE | Étnicos, con avales pragmáticos y sin medición experta. ADA coavaló a L. Pérez en 2023 y luego integró ALMA en 2026 |
| TODOS SOMOS COLOMBIA (J. A. Trujillo 2018) | Movimiento cristiano pequeño, sin coalición verificada |
| COALICION POR ANTIOQUIA (J. F. Palau, Gob. 2019), COALICION ANTIOQUIA TE PERTENECE (Asamblea 2023), QUEREMOS (Asamblea 2019), TU PUEDES / EL PARCHE (M. Tobón) | No se encontraron en prensa los partidos que integraban estas coaliciones o que dieron aval. Hay fuentes que contradicen la filiación de Palau (Telemedellín lo pone en el Polo; La Silla Vacía lo describe como exliberal) |
| CITREP y circunscripciones afro | Organizaciones de víctimas y consejos comunitarios: sin dimensión izquierda-derecha |

### 8.5 Efecto en la cobertura (votos válidos a etiquetas sin score)

Se mide con el mismo clasificador antes y después (los fallbacks cuentan como sin score). Los cambios relevantes son estos: Presidencia 2018 1.ª v. 29,7 % → 0,5 %; Senado 2018 1,9 % → 0,9 %; Cámara 2018 1,6 % → 0,0 %; Senado 2022 2,6 % → 0,6 %; Cámara 2026 0,8 % → 0,0 %; Senado 2026 0,5 % → 0,1 %; Presidencia 2026 1.ª v. 1,6 % → 1,3 %; Concejos 2019 12,9 % → 11,6 %. En 2023 la cobertura **baja** un poco porque el Partido Demócrata y el Ecologista dejan de puntuar: Gobernación 2,9 % → 4,4 %, Asamblea 1,8 % → 2,2 %, Concejos 10,5 % → 11,3 %, Alcaldías 41,8 % → 42,4 %. El índice compuesto (Senado, Cámara y Presidencia) queda con cobertura ≥ 98,7 % en todas las elecciones nacionales (CITREP aparte).

## Referencias

- Martínez-Gallardo, C., de la Cerda, N., Hartlyn, J., Hooghe, L., Marks, G. y Bakker, R. (2023). Revisiting party system structuration in Latin America and Europe. *Party Politics*. Datos CHES-LA 2020: chesdata.eu/ches-la.
- Wiesehomeier, N., Singer, M. y Ruth-Lovell, S. (2022). *PREPPS Latam 2018-2019*, v3. Harvard Dataverse, doi:10.7910/DVN/TYVFC3.
- Wiesehomeier, N. y Benoit, K. (2009). Presidents, parties, and policy competition. *Journal of Politics* 71(4).
- Lührmann, A. et al. (2020). *Varieties of Party Identity and Organization (V-Party) Dataset v2*. V-Dem Institute.
- Alcántara, M. (dir.). PELA-USAL, *Boletín Datos de Opinión* n.º 32, Colombia 2006-2010 (2008).
- Lehmann, P. et al. (2024). *Manifesto Project Dataset* MPDS2024a. WZB.
- LAPOP Lab / Observatorio de la Democracia (Uniandes). *Barómetro de las Américas Colombia 2018*.
- Baker, A. y Greene, K. (2011). The Latin American left's mandate. *World Politics* 63(1).
- Prensa usada para los avales (2019-2026): El Colombiano, El Tiempo, Cambio, Noticias Caracol, Telemedellín, El Espectador, La Silla Vacía, Valora Analitik, Bloomberg Línea. Los detalles de cada caso están en la columna `nota` del CSV.
