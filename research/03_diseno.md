---
version: alpha
name: Argo Inteligencia
description: Tablero interno de inteligencia política de Corporación Argo / ARGO SAS (mapa, actores, red, contratos, transferencia de votos, escenarios y bitácora). Antioquia, regionales 2027.
colors:
  # Marca Argo (extraído del PDF "Portafolio Argo", colores reales de texto y relleno)
  argo-navy: "#22427B"
  argo-red: "#CE1F44"
  argo-sand: "#EBAA66"
  argo-cream: "#F9F3EA"
  argo-ink: "#1B1B1B"
  argo-gray: "#4A4A4A"
  # Tema claro (por defecto)
  background: "#F9F3EA"
  surface: "#FFFFFF"
  surface-2: "#F1E8DA"
  border: "#E2D6C4"
  on-surface: "#1B1B1B"
  on-surface-muted: "#4A4A4A"
  primary: "#22427B"
  on-primary: "#F9F3EA"
  accent: "#CE1F44"
  on-accent: "#F9F3EA"
  highlight: "#EBAA66"
  highlight-text: "#A8661F"
  # Tema oscuro
  dark-background: "#0F1A2E"
  dark-surface: "#16233D"
  dark-surface-2: "#1E2F50"
  dark-border: "#2C3D5E"
  dark-on-surface: "#F9F3EA"
  dark-on-surface-muted: "#B9B2A6"
  dark-primary: "#8FA9DD"
  dark-accent: "#F0647F"
  dark-highlight: "#EBAA66"
  # Familias políticas (Okabe-Ito, apto para daltónicos)
  fam-progresista: "#CC79A7"
  fam-verde-centroizq: "#009E73"
  fam-liberal: "#D55E00"
  fam-centro: "#E69F00"
  fam-conservador: "#0072B2"
  fam-derecha: "#56B4E9"
  fam-cristiano: "#B8A200"
  fam-independiente: "#5B3A8E"
  fam-independiente-dark: "#A98BD6"
  fam-otros: "#8C8C8C"
  # Escala divergente (progresista <-> conservador), ColorBrewer RdBu 7
  div-1: "#B2182B"
  div-2: "#EF8A62"
  div-3: "#FDDBC7"
  div-0: "#F7F7F7"
  div-5: "#D1E5F0"
  div-6: "#67A9CF"
  div-7: "#2166AC"
  # Escala secuencial (participación, % de un actor) derivada del navy
  seq-1: "#EEF1F7"
  seq-2: "#C9D3E6"
  seq-3: "#93A7CC"
  seq-4: "#5B78AE"
  seq-5: "#22427B"
  seq-6: "#132849"
  # Estados
  ok: "#1B7F4C"
  warn: "#A8661F"
  alert: "#CE1F44"
  unverified: "#8C8C8C"
typography:
  display:
    fontFamily: Montserrat
    fontSize: 2.25rem
    fontWeight: 800
    lineHeight: 1.1
    letterSpacing: -0.01em
  h1:
    fontFamily: Montserrat
    fontSize: 1.5rem
    fontWeight: 700
    lineHeight: 1.2
  h2:
    fontFamily: Montserrat
    fontSize: 1.125rem
    fontWeight: 700
    lineHeight: 1.3
  eyebrow:
    fontFamily: Montserrat
    fontSize: 0.6875rem
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: 0.18em
  body:
    fontFamily: Montserrat
    fontSize: 0.9375rem
    fontWeight: 400
    lineHeight: 1.5
  body-sm:
    fontFamily: Montserrat
    fontSize: 0.8125rem
    fontWeight: 400
    lineHeight: 1.45
  kpi:
    fontFamily: Montserrat
    fontSize: 2rem
    fontWeight: 700
    lineHeight: 1
    fontFeature: "\"tnum\" 1, \"lnum\" 1"
  data:
    fontFamily: Montserrat
    fontSize: 0.8125rem
    fontWeight: 500
    lineHeight: 1.3
    fontFeature: "\"tnum\" 1"
  code:
    fontFamily: JetBrains Mono
    fontSize: 0.75rem
    fontWeight: 600
    lineHeight: 1
    letterSpacing: 0.02em
rounded:
  none: 0px
  sm: 2px
  md: 4px
  lg: 8px
  pill: 999px
spacing:
  "0": 0px
  "1": 4px
  "2": 8px
  "3": 12px
  "4": 16px
  "5": 24px
  "6": 32px
  "7": 48px
  "8": 64px
components:
  sidebar:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    width: 220px
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.md}"
    padding: 8px 14px
  button-primary-hover:
    backgroundColor: "#1A3463"
  button-ghost:
    backgroundColor: transparent
    textColor: "{colors.primary}"
    rounded: "{rounded.md}"
    padding: 8px 14px
  chip-unverified:
    backgroundColor: "{colors.surface-2}"
    textColor: "{colors.on-surface-muted}"
    typography: "{typography.eyebrow}"
    rounded: "{rounded.pill}"
    padding: 2px 8px
  kpi-tile:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.kpi}"
    rounded: "{rounded.lg}"
    padding: 16px
  panel:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    rounded: "{rounded.lg}"
    padding: 16px
  map-label:
    textColor: "{colors.on-surface}"
    typography: "{typography.code}"
---

# Argo Inteligencia: sistema de diseño

> Formato: [google-labs-code/design.md](https://github.com/google-labs-code/design.md) (front matter YAML con tokens normativos + secciones en el orden canónico). Validar con `npx @google/design.md lint research/03_diseno.md`.
> Fecha: 6 nov 2026. Uso: interno y local (ver PROGRESO.md, reglas de datos).

## Overview

### Marca Argo (lo que dicen los archivos)

Fuentes revisadas: `Oreja de Gato (CONSULTRA POLITICA)/Portafolio Argo.pdf` (versión azul, 13 págs.), `Portafolio Argo - Rojo.pdf` (misma pieza con el rojo como color de bloque), `Productos y Servicios Politicos.pdf` (documento de texto sin diseño) y `Portafolio servicios electorales.docx` (borrador 2026 con otra paleta, descartado).

| Rol | Hex | Evidencia en el PDF |
|---|---|---|
| Navy Argo (primario) | `#22427B` | Color de casi todo el texto y de los bloques laterales en la versión azul |
| Rojo Argo (acento) | `#CE1F44` | Rótulos "QUÉ LOGRA", subrayados cortos bajo los títulos, viñetas, bloques en la versión roja |
| Arena / ocre (apoyo) | `#EBAA66` | Barras verticales en el borde, rótulos y viñetas secundarias |
| Crema (fondo) | `#F9F3EA` | Fondo de todas las páginas interiores y texto sobre bloques de color |
| Tinta (texto en versión roja) | `#1B1B1B` | Cuerpo de texto en la versión roja |
| Gris | `#4A4A4A` | Texto secundario en la versión roja |

- **Tipografía:** Montserrat en toda la pieza (Regular, Medium, SemiBold, Bold, ExtraBold). Títulos en Bold/ExtraBold; el "eyebrow" (`PORTAFOLIO DE SERVICIOS ELECTORALES · EDICIÓN 2027`, `Q U É  L O G R A`) va en mayúsculas pequeñas con mucho tracking.
- **Iconos:** Phosphor, variante Duotone (la fuente `Phosphor-Duotone` va embebida). Usar `@phosphor-icons/web` o SVG sueltos de Phosphor, siempre en Duotone o Regular.
- **Logo:** el PDF no trae un logotipo gráfico. La marca se expresa con el nombre "Argo", el rótulo de edición y un **cuadro rojo pequeño** antes del eyebrow. Hasta tener el logo: wordmark "ARGO" en Montserrat ExtraBold, color navy (o crema sobre navy), con el cuadro rojo de 6 px como sello. **Pendiente:** pedir el archivo del logo vectorial.
- **Composición:** columna lateral de color (navy o rojo) con el nombre de la sección y una navegación de subsecciones (cuadro relleno = activa, cuadro vacío = inactiva); contenido sobre crema; separadores finos color arena; paginación `n / 13`. Esa misma estructura sirve de patrón para la app: barra lateral navy + lienzo crema.
- **Tono de voz:** de usted, directo, orientado a resultados y a reducir el riesgo. Cada servicio sigue la plantilla **Qué logra / Incluye / Evita**. Frases cortas y concretas: "Cada voto que usted ganó, contado y defendido mesa por mesa"; "Que sus rivales intenten ganar en los despachos lo que no pueden ganar en las urnas". En la app conviene el mismo registro: rótulos que responden una pregunta ("¿Quién ganó aquí?") y avisos que dicen qué se evita ("Dato sin fuente: no usar en informe").
- **Servicios que ofrece Argo** (portafolio 2027): Blindaje legal y financiero (Cuentas Claras, Jurídica electoral) · Territorio y datos (Recolección de firmas, Encuestas y diagnóstico) · Posicionamiento (Estrategia digital, Prensa y manejo de crisis) · Jornada electoral (Logística del Día D, Testigos / Custodia del voto con preconteo paralelo). El documento de productos agrega: escrutinio, software de extracción de E-14 en tiempo real, sondeos territoriales, validador de firmas, software de base electoral y **análisis de datos y contexto político-electoral** (este tablero es la evolución de ese producto).

**Otras marcas revisadas (no son la de este producto):**
- G4T0L (`GeoCamara/Datos/Paleta de colores G4T0L.png`): `#E92062` magenta, `#63C9DC` cian, `#F06936` naranja, `#F5E0D4` crema rosada, `#202543` navy, `#FDB615` amarillo. Fuentes (`Brand G4T0L/G4T0L Fuentes Web/LEEME.txt`): Anton G4T0L (títulos), Barlow Condensed (UI), Barlow o Kanit (párrafos), JetBrains Mono (datos). Se usa solo **JetBrains Mono** para códigos e IDs. Si se quiere firmar "hecho por G4T0L", va en el pie, en gris.
- El `.docx` del portafolio usa `#1A365D` / `#2B6CB0` / `#F7FAFC`, una paleta genérica (de plantilla) que no coincide con los PDF. Se descarta.

### Carácter del producto

Herramienta de analista, no de campaña: sobria, densa en datos y "de papel" (fondo crema, tinta navy). El color fuerte se reserva para **los datos** (familias, partidos) y para **las alertas**. Nada de degradados, glassmorphism ni tarjetas dentro de tarjetas (anti-"AI slop", ver Do's and Don'ts).

### Recurso que compartió midudev

El tuit `x.com/midudev/status/2117981377878524133` (4 nov 2026, leído vía `api.fxtwitter.com` porque x.com responde 402) presenta **Impeccable** (`github.com/pbakaus/impeccable`, Apache-2.0). Es una *skill* de diseño para agentes de código (Claude Code, Cursor, Codex) que da vocabulario de diseño y revisa layout, usabilidad, contraste y accesibilidad para evitar el "AI slop". Se instala con `npx impeccable install`. Comandos útiles: `/impeccable critique`, `/impeccable audit` (hallazgos P0–P3), `/impeccable document` (genera DESIGN.md), `quieter`, `distill`, `typeset`, `layout`, `polish`. Trae un detector de 62 reglas deterministas (`npx impeccable detect app/`). **Uso recomendado:** como verificación en desarrollo (cero dependencias en runtime). Correr `detect` y `audit` antes de cada demo.

## Colors

### Interfaz (chrome)

| Token | Claro | Oscuro | Uso | Contraste sobre el fondo |
|---|---|---|---|---|
| background | `#F9F3EA` | `#0F1A2E` | Lienzo | — |
| surface | `#FFFFFF` | `#16233D` | Paneles | — |
| surface-2 | `#F1E8DA` | `#1E2F50` | Filas alternas, chips | — |
| border | `#E2D6C4` | `#2C3D5E` | Separadores de 1 px | — |
| on-surface | `#1B1B1B` | `#F9F3EA` | Texto | 15.6 : 1 / 15.8 : 1 |
| on-surface-muted | `#4A4A4A` | `#B9B2A6` | Texto secundario, ejes | 8.0 : 1 / 8.3 : 1 |
| primary | `#22427B` | `#8FA9DD` | Barra lateral, enlaces, foco, selección | 8.9 : 1 / 7.4 : 1 |
| accent | `#CE1F44` | `#F0647F` | Alertas, estado activo, el sello de marca | 4.9 : 1 / 5.7 : 1 |
| highlight | `#EBAA66` | `#EBAA66` | Solo decorativo (barras, separadores); **no** como texto en claro (1.8 : 1) | — |
| highlight-text | `#A8661F` | `#EBAA66` | Arena legible como texto | 4.2 : 1 (solo texto ≥ 14 px bold) |

Reglas:
1. **El navy y el rojo de la marca no se usan como colores de datos.** Chocan con Conservador (azul) y Liberal (rojo). En vistas de datos la marca solo aparece en la barra lateral, en el sello y en los estados.
2. El rojo de la marca significa **alerta o activo**. Nunca significa "partido".
3. Modo oscuro con `@media (prefers-color-scheme: dark)` + `[data-theme]`, tokens en `:root` como variables CSS (`--color-background`, …).

### Familias políticas (categórico)

Se colorea por **familia** (lente analítica asignada a mano y documentada) y el partido va como etiqueta. Hay más de 9 partidos en Antioquia y ninguna paleta de más de 8 colores es segura para daltónicos. Base Okabe-Ito:

| Familia | Hex | Partidos de referencia (asignación provisional, a validar) | Contraste claro / oscuro |
|---|---|---|---|
| Progresista | `#CC79A7` | Pacto Histórico, Colombia Humana, Polo, UP, Comunes | 2.8 / 5.7 |
| Verde / centroizquierda | `#009E73` | Alianza Verde, En Marcha | 3.1 / 5.1 |
| Liberal | `#D55E00` | Partido Liberal | 3.5 / 4.5 |
| Centro / coaliciones | `#E69F00` | Dignidad y Compromiso, Nuevo Liberalismo, coaliciones locales | 2.0 / 7.7 |
| Conservador | `#0072B2` | Partido Conservador | 4.7 / 3.4 |
| Derecha | `#56B4E9` | Centro Democrático, Creemos, Salvación Nacional | 2.1 / 7.5 |
| Centroderecha | `#B8A200` | Cambio Radical, La U | 2.3 / 6.8 |
| Independientes / firmas | `#5B3A8E` (oscuro `#A98BD6`) | Grupos significativos de ciudadanos | 7.8 / 2.0 → usar la variante |
| Otros / sin clasificar | `#8C8C8C` | Resto, blanco y nulo | 3.1 / 5.2 |

> Nota: los nombres y la asignación de familias son una decisión editorial de Argo; deben quedar documentados para mantener la neutralidad (CONTEXTO.md §4).

Reglas de accesibilidad:
- Algunos colores quedan por debajo de 3 : 1 sobre crema. Por eso **toda marca de datos lleva trazo**: polígonos con borde `#FFFFFF` de 0.75 px en claro y `#0F1A2E` en oscuro; nodos y puntos con borde `on-surface` de 1.5 px.
- El color **nunca** es el único canal: el mapa lleva el código de 3 letras, el ranking el nombre y los nodos la forma por tipo.
- Máximo 6 familias visibles a la vez. El resto se agrupa en "Otros".
- Validar con un simulador (deuteranopia y protanopia) antes de la presentación. Okabe-Ito está diseñada para eso, pero `#B8A200` es un ajuste propio.

### Escalas
- **Secuencial** (participación, % de un actor): `seq-1 … seq-6`, ramp del navy. En oscuro se invierte el orden (claro = más alto).
- **Divergente** (balance progresista ↔ conservador, swing): RdBu de 7 clases (`div-1 … div-7`) con el centro en `#F7F7F7`. Es segura para daltónicos. Rojo = progresista, azul = conservador, como en la tradición histórica de los colores. No se combina con la leyenda categórica en la misma vista.
- **Contratos (valor):** el ancho codifica el valor, nunca el color.

## Typography

- **Montserrat** (Google Fonts, pesos 400/500/600/700/800). Es la fuente de la marca y tiene cifras tabulares: usar `font-variant-numeric: tabular-nums` en tablas, KPI y ejes.
- **JetBrains Mono** 600 solo para los códigos de municipio (`MED`), IDs (`ANT-05001-0001`), DANE y radicados de SECOP.
- Jerarquía: `display` (portada o título de vista) → `h1` (nombre del actor o del territorio) → `h2` (título de panel) → `eyebrow` (rótulo del panel, MAYÚSCULAS, tracking 0.18em, color accent: es la firma visual de "QUÉ LOGRA") → `body`/`body-sm` → `data`.
- Números: separador de miles con punto y decimal con coma (`es-CO`). Usar `Intl.NumberFormat('es-CO')`. Pesos en forma compacta: `$ 1.250 M`.
- No usar Montserrat Thin ni Light en tamaños menores de 16 px (en el proyector se pierden).

## Layout

- Rejilla de 4 px (`spacing`). Barra lateral navy de 220 px (colapsable a 56 px con solo iconos) + lienzo crema. Es el patrón de bloque lateral del portafolio.
- Desktop/proyector primero (1440×900 y 1920×1080), usable hasta 1280. Es una herramienta interna: en móvil solo se garantiza lectura (paneles apilados), no la edición.
- Paneles: `padding 16`, separación `16`, un solo nivel (sin tarjetas anidadas).
- Barra superior fija con: selector de elección (2019 → 2026) · buscador global (territorio, actor, empresa) · tema · fecha de corte de los datos.
- Pie de cada panel: **fuente + fecha** ("Registraduría, escrutinio · 2023-11-06") y, si aplica, el chip `NO VERIFICADO`.

### Estilo de mapa
- **Plano, sin mapa base** (sin calles ni relieve). Proyección `d3.geoMercator().fitExtent()` sobre `antioquia-municipios.json`, que ya está simplificado y trae `code`, `name`, `subregion` y `zona`.
- Bordes municipales de 0.75 px, bordes de subregión de 1.5 px en `on-surface-muted`, y borde del departamento de 2 px en `primary`.
- **Etiquetas: código de 3 letras** (tabla abajo, CSV en `data/out/codigos_municipios_antioquia.csv`) en JetBrains Mono 600 de 9–11 px, con un halo (`paint-order: stroke`, 3 px, color del fondo). Con zoom ≥ 2× se pasa al nombre completo. En el Valle de Aburrá, donde los municipios son pequeños, se usan callouts con líneas guía o un inset ampliado.
- Recorrido (drill-down): Antioquia → subregión (9) → municipio → comuna/corregimiento → puestos (puntos). Breadcrumb arriba a la izquierda (ya existe `MapBreadcrumb.jsx`). La transición es un zoom de 400 ms (`d3.zoom` + `transition`).
- Hover: tooltip con el nombre, el ganador y su %, la participación y la fuente. Click: fija la selección y abre el panel lateral.

### Códigos de municipio (esquema)
Siempre **3 letras A–Z**, únicos y estables (no dependen de la Divipole).

1. Se quitan las palabras vacías (`EL, LA, LOS, LAS, DE, DEL`) y las tildes.
2. Una palabra → las 3 primeras letras (`MED` Medellín, `BEL` Bello, `ENV` Envigado).
3. Dos palabras → la inicial más las 2 primeras letras de la segunda (`PBE` Puerto Berrío, `SLU` San Luis, `CVI` El Carmen de Viboral).
4. Tres palabras o más → las iniciales (`SFA` Santa Fe de Antioquia, `SPM` San Pedro de los Milagros, `SRO` Santa Rosa de Osos).
5. Colisión: gana el municipio con **más potencial electoral 2026**. El otro toma la siguiente combinación: la inicial fija y luego consonantes posteriores (`BEL` Bello → `BLM` Belmira, `SRO` Santa Rosa → `SRQ` San Roque).
6. `SAN` queda reservado porque se confunde con el prefijo "San …". Por eso El Santuario es `SNT`.

El generador es reproducible y verifica que haya 125 códigos únicos: `python -I data/codigos_municipios.py "<Proyectos 2026>" data/out/codigos_municipios_antioquia.csv`. El CSV trae `dane, cod_registraduria, municipio (Registraduría), nombre_dane, subregion, codigo, potencial_2026`. Los códigos de la Registraduría `008` (La Primavera) y `011` (Bojayá) de la Divipole son puestos especiales fuera de Antioquia y se excluyen.

## Elevation & Depth

- Plano. Sin sombras en los paneles: la separación se logra con `border` de 1 px y el contraste entre surface y background.
- Solo los elementos flotantes llevan sombra: tooltip, menú y popover (`0 4px 16px rgba(15,26,46,.12)`). En oscuro se usa borde en vez de sombra.
- El orden z del mapa es: polígonos < bordes < puntos < etiquetas < selección.

## Shapes

- Radios pequeños (`md` 4 px en controles, `lg` 8 px en paneles). Las píldoras se reservan para chips de estado.
- Viñeta de marca: cuadro de 6×6 px (rojo = activo, borde navy = inactivo), igual que la navegación del portafolio.
- Subrayado de título: barra de 24×2 px en `accent` bajo los `h1` de cada vista (firma del PDF).

### Nodos de la red (por tipo de entidad)

La forma codifica el tipo, el relleno la familia política (cuando aplica) y el tamaño el grado o el peso. Los nombres de forma son los de Cytoscape.js.

| Tipo | Forma | Relleno | Borde | Tamaño | Icono (Phosphor) |
|---|---|---|---|---|---|
| **persona** | `ellipse` | color de su familia política actual; gris `#8C8C8C` si no tiene partido | 1.5 px `on-surface`; 3 px `accent` si es electo vigente | 24–56 px según votos o grado | `user` |
| **partido** | `round-hexagon` | color de la familia | 2 px `on-surface` | 48 px fijo | `flag` |
| **empresa** | `round-rectangle` | `surface` | 1.5 px `highlight-text` (`#A8661F`) | 20–48 px según el valor contratado (escala log) | `buildings` |
| **entidad** (pública: alcaldía, gobernación, ESE…) | `diamond` | `surface-2` | 2 px `primary` | 28–56 px según el presupuesto o el n.º de contratos | `bank` |
| **medio** | `round-triangle` | `surface` | 1.5 px `on-surface-muted` | 24 px | `newspaper` |
| **familia** (clan o grupo familiar) | **nodo compuesto** (contenedor `round-rectangle`) que agrupa a sus personas; colapsado se ve como `round-octagon` | `color-mix(familia, 12%)` | 1.5 px discontinuo `on-surface-muted` | según los miembros | `users-three` |

- Etiquetas: el nombre corto bajo el nodo (`body-sm`, halo del fondo) se muestra solo si el nodo es grande, está seleccionado o es vecino del seleccionado. Así se evita la sopa de etiquetas.
- Estados: al seleccionar un nodo, el resto baja a opacidad 0.15 y él y sus vecinos quedan en 1. Una búsqueda que encuentra un nodo lo anima con un pulso de 600 ms.

### Aristas (por tipo de relación)

| Relación | Línea | Color | Grosor | Flecha | Fuente típica |
|---|---|---|---|---|---|
| militancia / aval (persona → partido) | sólida | familia del partido | 2 px | no | Registraduría (inscripción) |
| parentesco (persona ↔ persona) | discontinua | `on-surface` | 1.5 px | no | Ley 2013, prensa citada |
| cargo / nombramiento (persona → entidad) | punteada | `primary` | 1.5 px | sí | SIGEP, decretos |
| contrato (entidad → empresa) | sólida | `highlight-text` | 1–8 px, ∝ log(valor) | sí | SECOP I/II |
| representación legal o socio (persona → empresa) | sólida | `on-surface-muted` | 1.5 px | sí | RUES, SECOP |
| financiación (aportante → candidato) | sólida | `ok` `#1B7F4C` | 1–6 px, ∝ log(valor) | sí | Cuentas Claras |
| alianza / adhesión (persona o partido ↔ persona o partido) | doble (`double`) | `on-surface` | 3 px | no | prensa, actas |
| mención en medio (medio → persona) | punteada | `on-surface-muted` | 1 px | sí | URL de la nota |
| **no verificado** (cualquier tipo que venga de la Bitácora) | discontinua | `unverified` | 1 px | según el tipo | Bitácora. **Oculta por defecto**: se activa con el interruptor "Mostrar no verificado" y lleva la etiqueta `NO VERIFICADO` |

Toda arista guarda `fuente_url` y `fecha`. Al pasar el cursor se muestran. Una arista sin fuente no se dibuja como sólida.

## Components

- **Barra lateral** (navy): vistas Mapa · Actor · Red · Contratos · Transferencia · Escenarios · Bitácora, con iconos Phosphor Duotone y la viñeta cuadrada en la activa.
- **KPI tile**: eyebrow + cifra `kpi` + delta con flecha (▲ en `ok`, ▼ en `alert`; el texto lleva signo, no solo color) + fuente.
- **Chip** `NO VERIFICADO` (gris, mayúsculas) y `ALERTA PARA REVISAR` (borde `accent`, texto `accent`). Las alertas nunca dicen "irregular" ni "corrupto".
- **Tabla**: cabecera `eyebrow`, cifras alineadas a la derecha, filas de 32 px, zebra con `surface-2`.
- **Tooltip**: `surface` con sombra, máximo 5 líneas, con la fuente en la última línea.
- **Leyenda**: siempre visible, con interacción (click para aislar una familia).

### Librerías recomendadas (mínimas)

El punto de partida es el fork de DashboardAnAGain, que ya trae `react 19`, `d3 7.9`, `d3-geo`, `topojson-client`, `papaparse` y `framer-motion 11`.

| Necesidad | Elección | Nuevas dependencias | Por qué / descartes |
|---|---|---|---|
| **Grafo de nodos** | **Cytoscape.js** (+ `cytoscape-fcose` para el layout) | 2 | Hojas de estilo por selector (forma, borde y color por tipo = la tabla de arriba, sin código), **nodos compuestos** para "familia", algoritmos incluidos (centralidad, caminos más cortos, vecindario) para "¿cómo se conecta A con B?". Canvas fluido hasta unos miles de nodos, que es la escala esperada (cientos a 2–3 mil). **Sigma.js + graphology**: WebGL, ideal para 10 mil nodos o más, pero estilizar formas por tipo exige programas de nodo a medida. **react-force-graph**: rápido de montar, pero sin compuestos ni formas por selector, y la versión 3D arrastra three.js. **vis-network**: API antigua, pesado y poco mantenido. **d3-force** (cero dependencias) sirve de plan B si no se quiere añadir nada, a costa de programar el zoom, la selección, el vecindario y la búsqueda |
| **Mapa plano con drill-down** | **D3** (`d3-geo` + `d3-zoom`), ya instalado | 0 | DashboardAnAGain ya tiene la coropleta de Antioquia y las comunas de Medellín. **MapLibre** solo haría falta para calles o mapa base, lo que contradice el estilo plano. Se pospone |
| **Sankey** (transferencia de votos) | **d3-sankey** | 1 (~10 kB) | Mismo ecosistema que D3, layout puro y render propio en SVG. Para la transferencia 2023 → 2026 se usa `nodeAlign: sankeyJustify` y los enlaces se colorean con la familia de origen |
| **Timelines** (actor, bitácora) | **SVG propio con D3** (`scaleTime` + carriles) | 0 | Unas 100 líneas. vis-timeline o librerías similares añaden mucho peso para lo que es una línea de eventos con carriles (cargos, elecciones, contratos, notas) |
| **Gráficos** (barras, líneas, KPI, sparklines) | **D3 directo** o **Observable Plot** si se quiere escribir menos | 0 (o 1) | Plot reduce mucho el código de barras y líneas y hereda la fuente y los colores de CSS. Si no se quiere sumar nada, basta con D3 |
| **Animación** | **framer-motion** (ya instalado; es motion.dev) + transiciones CSS | 0 | Para entrar y salir de paneles y para la presencia de componentes. No añadir animejs, motion-primitives ni kokonutui |
| **Iconos** | **Phosphor** (`@phosphor-icons/react`), variante Duotone | 1 | Es la familia de iconos de la marca |
| **Revisión de diseño** | **Impeccable** (`npx impeccable detect app/`) | 0 en runtime | Ver Overview |

**Revisión de `Papagayos Web/Kits_Initial_Web.md`:**
- **motion-primitives, kokonutui:** componentes de React + Tailwind + Motion pensados para landings. No aportan nada a un tablero denso y obligan a usar Tailwind y shadcn. **No usar.**
- **animejs:** duplica framer-motion. **No usar.**
- **motion.dev:** ya está instalado como `framer-motion`. **Usar con moderación.**
- **haikei:** generador de fondos SVG (blobs, ondas). Choca con la regla "sin gráficos decorativos". A lo sumo, una textura para la portada o el login, exportada como SVG estático. **Opcional y sin dependencia.**
- **morphicons:** iconos animados que se transforman. Es decorativo, y la marca ya usa Phosphor. **No usar.**
- **bklit:** biblioteca de 211 gráficos (área, barras, choropleth, sankey, radar…) que se instala por el registro de shadcn (`npx shadcn add @bklit/...`), con lo que trae shadcn y Tailwind. Es buena referencia visual para los estados de hover y los tooltips, pero **no la adopto**: obliga a cambiar de stack y D3 ya cubre lo mismo. La documentación no indica la licencia.
- **amicro mono-charts:** no pude leer el sitio (HTTP 429/403). **Sin verificar.** Por el nombre, son gráficos monocromáticos. Si sirve, se toma solo como referencia de estilo.
- **google-labs-code/design.md:** adoptado. Este archivo sigue su formato.

## Do's and Don'ts

**Do**
- Citar **fuente y fecha** en cada número, arista y evento.
- Usar el color solo para datos y estados. La interfaz es crema, navy y tinta.
- Etiquetar el mapa con códigos de 3 letras y colorear por familia con el partido como texto.
- Mostrar lo no verificado solo bajo demanda, con chip gris y aristas discontinuas.
- Formular los patrones como "Alerta para revisar: 3 contratos con la misma empresa en 60 días" (hecho + umbral), nunca como juicio.
- Usar cifras tabulares y separadores `es-CO`.
- Correr `npx impeccable detect` y `/impeccable audit` antes de cada demo.

**Don't**
- Usar el rojo o el navy de Argo para representar a un partido.
- Usar degradados morados o azules, glassmorphism, tarjetas anidadas, el icono en cuadrito redondeado sobre cada título, o gris sobre fondos de color (los "tells" de AI slop que señala Impeccable).
- Tener más de 6 colores categóricos en una vista, o usar el color como único canal.
- Mostrar datos personales de personas que no son figuras públicas, ni bases de votantes (Ley 1581).
- Poner etiquetas en todos los nodos a la vez.
- Usar mapa base con calles en las vistas analíticas.

## Wireframes (ASCII)

Marco común: barra lateral navy (`▌`) + barra superior + lienzo. `■` = viñeta activa, `□` = inactiva.

### 1. Mapa
```
┌────────┬──────────────────────────────────────────────────────────────────────┐
│ ■ ARGO │ Elección [Gobernación 2023 ▾]  Comparar con [Ninguna ▾]  🔍 Buscar…  ☾ │
│        ├──────────────────────────────────────────────────────────────────────┤
│■ Mapa  │ PARTICIPACIÓN   GANADOR          MARGEN         BLANCO+NULO          │
│□ Actor │ 58,2 % ▲3,1     Rendón 41,0 %    +12,4 pp       4,8 % ▼0,6           │
│□ Red   ├───────────────────────────────────────────┬──────────────────────────┤
│□ Contr.│ Antioquia › Oriente › Rionegro            │ RIONEGRO (RIO) · Oriente │
│□ Transf│   ┌───────────────────────────────┐       │ Potencial 2026: 113.000  │
│□ Escen.│   │      URR  FRO  CAN   YAR      │       │ ─ Top 5 ──────────────── │
│□ Bitác.│   │   TUR  APA   SFA  SRO  ANO SEG│       │ ████████ Partido A 38 %  │
│        │   │      CAR  …   [MED]  RIO  SON │       │ █████    Partido B 24 %  │
│        │   │                     ▣ inset   │       │ ███      Partido C 15 %  │
│        │   │                     Aburrá    │       │ ─ Serie 2019→2026 ────── │
│        │   └───────────────────────────────┘       │ ╱╲__╱‾ participación      │
│        │ Color: [Ganador|% actor|Balance prog↔cons]│ ─ Actores del territorio │
│        │ Leyenda: ● Prog ● Verde ● Lib ● Cons …    │ • Alcalde X  • Concejal Y│
│        │ Fuente: Registraduría, escrutinio 2023    │ [Abrir perfil] [CSV]     │
└────────┴───────────────────────────────────────────┴──────────────────────────┘
```

### 2. Actor (perfil + timeline)
```
┌────────┬──────────────────────────────────────────────────────────────────────┐
│▌       │ 🔍 Buscar actor…                                   [Ver en Red ↗]   │
│□ Mapa  ├──────────────────────────────┬───────────────────────────────────────┤
│■ Actor │ (●) NOMBRE APELLIDO           │ VOTOS POR ELECCIÓN                    │
│        │ ▬ Concejal de Bello 2024–27   │ 2019 ▇▇▇ 4.210   2023 ▇▇▇▇▇ 7.980     │
│        │ Partido: X  ·  Familia: ● Lib │ ─ Dónde saca los votos (mini-mapa) ── │
│        │ Fuentes: Registraduría, SIGEP │ [mapa coroplético con municipios/     │
│        │ ─ Conexiones clave ─────────  │  comunas del actor]                   │
│        │ ◆ Alcaldía de Bello (cargo)   │                                       │
│        │ ▢ Empresa Z (contratista, $)  │ ─ Financiación (Cuentas Claras) ───── │
│        │ ◯ Familiar (Ley 2013)         │ Aportes $ 120 M · 14 aportantes       │
├────────┴──────────────────────────────┴───────────────────────────────────────┤
│ LÍNEA DE TIEMPO   2015 ─────── 2019 ─────── 2023 ─────── 2026 ── 2027        │
│ Cargos        ████████ edil          ██████████ concejal                     │
│ Elecciones          ◆ 2019 (perdió)       ◆ 2023 (ganó)        ◆ 2026 Cámara │
│ Contratos       ·  ·· ·   ·  ···  · (SECOP, ancho ∝ valor)                    │
│ Medios                 ▲      ▲▲          ▲                                  │
│ Bitácora (oculto)  ┆ ○ nota no verificada                [Mostrar ☐]        │
└──────────────────────────────────────────────────────────────────────────────┘
```

### 3. Red
```
┌────────┬──────────────────────────────────────────────────────────────────────┐
│▌       │ 🔍 Nodo…  Ruta: [A]→[B] [Buscar]  Capas: ☑Personas ☑Partidos ☑Empresas│
│□ Actor │          ☑Entidades ☐Medios ☑Familias  ☐No verificado  Layout[fcose▾]│
│■ Red   ├───────────────────────────────────────────────────┬──────────────────┤
│        │        ⬡ Partido A                                │ SELECCIÓN        │
│        │       ╱   ╲                                       │ (●) Persona X    │
│        │   (●)─────(●)┄┄┄(●)        ┌ Familia Y ┐          │ Grado 12 · Inter-│
│        │    │ cargo ⋯⋯                │ (●) (●)   │          │ mediación alta   │
│        │    ◆ Alcaldía ━━━━▶ ▢ Empresa Z ━━▶ ▢ Empresa W │ Vecinos:         │
│        │          (contrato $ 2.300 M)                     │ ◆ ▢ ▢ ⬡ (●)(●)   │
│        │   △ Medio ⋯▶ (●)                                  │ Aristas con      │
│        │                                                   │ fuente y fecha   │
│        │ Leyenda: ● persona ⬡ partido ▢ empresa ◆ entidad  │ [Perfil] [PNG]   │
│        │ △ medio ▭ familia · ━ contrato ┄ parentesco ⋯ cargo│                  │
└────────┴───────────────────────────────────────────────────┴──────────────────┘
```

### 4. Contratos
```
┌────────┬──────────────────────────────────────────────────────────────────────┐
│▌       │ Entidad [Todas ▾]  Municipio [RIO ▾]  Periodo [2020–2026]  Modalidad ▾│
│■ Contr.├──────────────┬──────────────┬──────────────┬─────────────────────────┤
│        │ VALOR TOTAL  │ N.º CONTRATOS│ % DIRECTA    │ TOP-5 CONCENTRACIÓN     │
│        │ $ 84.300 M   │ 1.204        │ 61 % ⚠       │ 38 %                    │
│        ├──────────────┴──────────────┴──────────────┴─────────────────────────┤
│        │ Valor por mes (barras) con marcas de elecciones ◆ y ley de garantías ▒│
│        │ ▁▂▃▅▇▂▁▁▂▃▅▇▇▅▒▒▒▂▁▃▅▇                                                │
│        ├──────────────────────────────────────┬───────────────────────────────┤
│        │ CONTRATISTAS (tabla)                 │ ALERTAS PARA REVISAR          │
│        │ Empresa  NIT  N.º  Valor  Vínculo    │ ⚠ Contratista aportó a campaña│
│        │ Z SAS    …    14   $3.200 M ● (red)  │   del alcalde (Cuentas Claras)│
│        │ W Ltda   …     9   $1.100 M          │ ⚠ 3 contratos directos en 60 d│
│        │                                      │ Fuente: SECOP II · 2026-11-05 │
└────────┴──────────────────────────────────────┴───────────────────────────────┘
```

### 5. Transferencia de votos
```
┌────────┬──────────────────────────────────────────────────────────────────────┐
│▌       │ Origen [Concejo 2023 ▾] → Destino [Cámara 2026 ▾]  Territorio [Aburrá]│
│■ Transf│ Método: [Ecológico por puesto (estimado) ▾]  ⓘ "Estimación, no dato"  │
│        ├──────────────────────────────────────────────────────────────────────┤
│        │  ORIGEN 2023                               DESTINO 2026               │
│        │  ██ Lib  ═══════════════╗                  ██ Pacto                   │
│        │  ██ Cons ═════╗         ╚═══════════════▶  ██ Lib                     │
│        │  ██ CD   ═════╬════════════════════════▶   ██ CD                      │
│        │  ██ Verde ════╝                            ██ Abstención               │
│        │  (Sankey d3, enlaces color = familia de origen, grosor = votos)       │
│        ├──────────────────────────────────────────────────────────────────────┤
│        │ Tabla de flujos con intervalo · puestos usados: 812 · R² ajuste 0,74  │
└────────┴──────────────────────────────────────────────────────────────────────┘
```

### 6. Escenarios
```
┌────────┬──────────────────────────────────────────────────────────────────────┐
│▌       │ Escenario [Alcaldía Bello 2027 ▾]  [+ Nuevo]  [Duplicar]  [Comparar] │
│■ Escen.├────────────────────────────────┬─────────────────────────────────────┤
│        │ SUPUESTOS                      │ RESULTADO SIMULADO                  │
│        │ Participación   ──●──── 55 %   │ Candidato A  ███████████ 41 %       │
│        │ Retención A     ────●── 80 %   │ Candidato B  ████████    33 %       │
│        │ Adhesión C → A  [sí ☑] 60 %    │ Candidato C  ████        17 %       │
│        │ Transferencia (de vista 5) ☑   │ Margen +8 pp · rango ±4 pp          │
│        │ Votos nuevos    ──●──── 5.000  │ ─ Mapa del escenario (mini) ─────── │
│        │                                │ [coropleta por comuna: ganador]     │
│        │ Notas del analista…            │ ⓘ Simulación: no es una predicción  │
└────────┴────────────────────────────────┴─────────────────────────────────────┘
```

### 7. Bitácora (notas / rumores)
```
┌────────┬──────────────────────────────────────────────────────────────────────┐
│▌       │ [+ Nueva nota]  Filtro: Estado [Todas ▾] Actor ▾ Municipio ▾ Etiqueta▾│
│■ Bitác.├───────────────────────────────────────┬──────────────────────────────┤
│        │ 2026-11-05  [NO VERIFICADO]  RIO      │ NOTA                         │
│        │ "Posible adhesión de X a Y"           │ Estado: ○ No verificado      │
│        │ Fuente: conversación · Autor: JC      │         ○ En verificación    │
│        │ ───────────────────────────────────── │         ● Verificado → fuente│
│        │ 2026-11-03  [VERIFICADO ✓]  BEL       │ Actores vinculados: (●)(●)   │
│        │ "Renuncia de Z al partido" · El Colom.│ Municipio: BEL               │
│        │ ───────────────────────────────────── │ Fuente / URL: …              │
│        │ 2026-10-28  [DESCARTADO]  MED         │ Confianza: ●●○○○             │
│        │ …                                     │ [Crear arista no verificada] │
│        │ Línea de tiempo de notas ·  ·· ·  ·   │ Nunca se publica · interno   │
└────────┴───────────────────────────────────────┴──────────────────────────────┘
```

## Anexo: códigos de municipio por subregión

Tabla completa con DANE en `data/out/codigos_municipios_antioquia.csv`.

| Subregión | n | Códigos |
|---|---|---|
| Bajo Cauca | 6 | `CAC` Caceres · `CAU` Caucasia · `BAG` El Bagre · `NCH` Nechi · `TAR` Taraza · `ZAR` Zaragoza |
| Magdalena Medio | 6 | `CRC` Caracoli · `MAC` Maceo · `PBE` Puerto Berrio · `PNA` Puerto Nare · `PTR` Puerto Triunfo · `YON` Yondo |
| Nordeste | 10 | `AML` Amalfi · `ANO` Anori · `CIS` Cisneros · `REM` Remedios · `SRQ` San Roque · `SDO` Santo Domingo · `SEG` Segovia · `VEG` Vegachi · `YAL` Yali · `YOL` Yolombo |
| Norte | 17 | `ANG` Angostura · `BLM` Belmira · `BRI` Briceno · `CAM` Campamento · `CRL` Carolina · `DON` Donmatias · `ENT` Entrerrios · `GPL` Gomez Plata · `GDL` Guadalupe · `ITU` Ituango · `SAC` San Andres de Cuerquia · `SJM` San Jose de la Montana · `SPM` San Pedro de los Milagros · `SRO` Santa Rosa de Osos · `TOL` Toledo · `VAL` Valdivia · `YAR` Yarumal |
| Occidente | 19 | `ABR` Abriaqui · `ANZ` Anza · `ARM` Armenia · `BUR` Buritica · `CAI` Caicedo · `CAN` Canasgordas · `DAB` Dabeiba · `EBE` Ebejico · `FRO` Frontino · `GRL` Giraldo · `HEL` Heliconia · `LIB` Liborina · `OLA` Olaya · `PEQ` Peque · `SBN` Sabanalarga · `SJE` San Jeronimo · `SFA` Santa Fe de Antioquia · `SOP` Sopetran · `URA` Uramita |
| Oriente | 23 | `ABE` Abejorral · `ALE` Alejandria · `ARG` Argelia · `COC` Cocorna · `CNC` Concepcion · `CVI` El Carmen de Viboral · `SNT` El Santuario · `GRA` Granada · `GUA` Guarne · `GTP` Guatape · `CEJ` La Ceja · `UNI` La Union · `MAR` Marinilla · `NAR` Narino · `PEN` Penol · `RET` Retiro · `RIO` Rionegro · `SCA` San Carlos · `SFR` San Francisco · `SLU` San Luis · `SRA` San Rafael · `SVF` San Vicente Ferrer · `SON` Sonson |
| Suroeste | 23 | `AMA` Amaga · `AND` Andes · `ANL` Angelopolis · `BTN` Betania · `BET` Betulia · `CRM` Caramanta · `CBO` Ciudad Bolivar · `CON` Concordia · `FRE` Fredonia · `HIS` Hispania · `JAR` Jardin · `JER` Jerico · `PIN` La Pintada · `MON` Montebello · `PUE` Pueblorrico · `SAL` Salgar · `SBA` Santa Barbara · `TAM` Tamesis · `TRS` Tarso · `TIT` Titiribi · `URR` Urrao · `VLP` Valparaiso · `VEN` Venecia |
| Uraba | 11 | `APA` Apartado · `ARB` Arboletes · `CAR` Carepa · `CHI` Chigorodo · `MUR` Murindo · `MUT` Mutata · `NEC` Necocli · `SJU` San Juan de Uraba · `SPU` San Pedro de Uraba · `TUR` Turbo · `VFU` Vigia del Fuerte |
| Valle de Aburra | 10 | `BAR` Barbosa · `BEL` Bello · `CAL` Caldas · `COP` Copacabana · `ENV` Envigado · `GIR` Girardota · `ITA` Itagui · `EST` La Estrella · `MED` Medellin · `SAB` Sabaneta |
