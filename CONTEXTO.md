# Contexto: Plataforma Electoral Antioquia 2018–2026 (prototipo)

> Fecha de corte: 6 nov 2026 (viernes). Presentación: **sábado 7 nov 2026** (mañana).
> Objetivo: tablero web minimalista, para todo público, que dé respuestas útiles en menos de 5 minutos.
> Alcance inicial: departamento de Antioquia (Registraduría `01` / DANE `05`).

---

## 1. Proyectos existentes relacionados (qué reutilizar)

| Proyecto | Ruta | Qué es | Qué reutilizar |
|---|---|---|---|
| **DashboardAnAGain** | `Proyectos 2026/DashboardAnAGain` | Dashboard 2022–2026 Antioquia. React 19 + Vite 6 + D3, JSON estáticos, deploy en Vercel, sin backend | **Base del frontend.** Mapas D3 (Antioquia, comunas de Medellín, Colombia), `reg-to-divipola.json`, `puestos-index.json`, `participation.json`, scripts `process-*.mjs`, vistas Básica/Detallada (semaforización, abstención) |
| **GeoCamara** | `Proyectos 2026/GeoCamara` | Mapa de puestos (Senado/Cámara 2022, Consulta PH 2025). React + Leaflet + Express + PostgreSQL | **ETL Python**: `transform.normalize_puesto_name`, `match_puestos.py` (rapidfuzz + DIVIPOLE), `divipole_2026_antioquia.csv` **con lat/lng por puesto**, `codpar_mapping.py`, `partidos_correctos.json` |
| **ProyeccionConteo/visualizador** | `Proyectos 2026/ProyeccionConteo` | Visor del preconteo 2026 | `tools/nomenclator.json` (nomenclátor oficial 2026: corporaciones, circunscripciones, colores), `DIVIPOL_*.TXT`, `CANDIDATOS_*.TXT` |
| **AnalisisRegionalLegislativas** | `Proyectos 2026/AnalisisRegionalLegislativas` | Análisis por municipio, gráficas con marca, mapas | `TABLA_MAESTRA_ANTIOQUIA.xlsx` (125 municipios × S22/C22/S26/C26/consulta/Petro 2V), `geodata/gadm41_COL_2.json`, `charts_branded.py` |
| **EscrutinioPH** | `Proyectos 2026/EscrutinioPH` | Escrutinio Cámara/Senado 2026, D'Hondt | `Nuevo Reporte/Mmv20260314.csv` (MMV nacional 2026), `calcular_cifra_repartidora.py` (curules) |
| **Resultados2daVuelta2026** | `Proyectos 2026/Resultados2daVuelta2026` | Resultados presidenciales 2V 2026 | `detalle_nacional_presidencia_mesas.xlsx` (mesa, preconteo + novedades del E-14) |
| **ClackClack / Presidencial / 2daVuelta** | `Proyectos 2026/ClackClack*` | Auditoría de E-14 (FastAPI + SQLite + Claude Vision OCR) | `data/antioquia_puestos.json`, `resultados_export.json`; patrón de SSE/alertas. **No hace falta en el MVP** |
| **AuditorDiaDPH** | `Proyectos 2026/AuditorDiaDPH` | Descarga de E-14 y exploración de la API de preconteo 2026 | `APIPreconteo/explore_api.py` + `DAT_*_DEP_01.json`: **estructura de la API JSON de preconteo de la Registraduría** |
| **PH-Historico-Elecciones** | `Proyectos 2026/PH-Historico-Elecciones` | Histórico del PH en Antioquia y Chocó | `generate_ph_antioquia.py`, `PH_historico_antioquia-OG.xlsx`, Cámara indígena 1998–2022. `EstadisticasCon.db` = **Congreso 2014** (fuera de alcance) |
| **IvanCepedaDatos** | `Proyectos 2025/IvanCepedaDatos` | Repositorio de datos crudos | **La fuente más completa**, ver §2 |
| **AnalisisPoliticoVCGA** | `Proyectos 2025/AnalisisPoliticoVCGA` | Valle/Cundinamarca/Guajira/Atlántico | Patrón de agregación MMV → municipio (`*_agrupado.csv`) |
| **Prediccion Politica** | `Tecnicas/Prediccion Politica` | Resultados históricos + predicciones | `Resultados Registraduria/*/*.dta.csv` (CEDE, **nivel municipio**, 2000–2019), `MMV20231106.csv`, `CNPV_2018` (demografía DANE) |
| **Scrapping With Selenium/Camara Antioquia** | `Tecnicas/Programar/...` | Scraping del preconteo Cámara 2022 | `ids_divipol_selenium.csv` (árbol de URLs del sitio de preconteo), `nomenclator_raw_descargado.json` |
| **GEORREFERENCIACIONES** | `Tecnicas/Analisis de Datos/GEORREFERENCIACIONES` | Límites de Medellín | `LimiteComunaCorregimiento_2014` (TopoJSON + SHP de comunas y corregimientos) |
| **Esteban Gobernador/Mapa Antioquia** | `Proyectos 2023/...` | Mapas | `Antioquia.geojson`, `medellin.geojson` (pesados, 20 MB: simplificar) |
| Encuestas | `Tecnicas/Encuestas` | Encuestas 2019–2023 | Fuera del MVP |

**No usar en una herramienta pública (datos personales, Ley 1581 de 2012):** `InfoVotantes` (base de votantes de 2 GB), `UnificacionPactoUnido` (simpatizantes), `JuanSenadoInfluencer/ContactNetwork`, `CamiloLondoño/db_personas.csv`.
**Seguridad:** `ClackClack/ClaudeApiKeys.txt` guarda llaves de API en texto plano. Hay que rotarlas y sacarlas de cualquier repositorio o despliegue. `GeoCamara/pgpass.conf` tiene el mismo problema.

---

## 2. Inventario de datos por elección (Antioquia)

| Fecha | Elección | Corporaciones | Nivel local | Archivo local | Estado |
|---|---|---|---|---|---|
| 2018-03-11 | Congreso + consultas | Senado, Cámara | Municipio | `Tecnicas/.../Senado/2018_senado.dta.csv`, `Camara/2018_camara.dta.csv` | ⚠️ Falta el nivel mesa (observatorio, escrutinio) |
| 2018-05-27 / 06-17 | Presidencia 1V / 2V | Presidente | Municipio | `Presidencia/2018_presidencia_*_vuelta.dta.csv` | ⚠️ Mesa disponible: `observatorio.../anexos/MMV_NACIONAL_PRESIDENTE_2018_1v.zip`, `_2v.zip` |
| 2018-08-26 | Consulta Anticorrupción | — | — | — | ❌ No hay datos locales |
| 2019-10-27 | Territoriales | Gob, Asamblea, Alcaldía, Concejo, JAL | Municipio | `2019_{gobernacion,asamblea,alcaldia,concejo}.dta.csv` | ⚠️ El CSV por departamento del observatorio está detrás de JavaScript |
| 2021-12-05 | Consejos de Juventud | CMJ | — | — | ❌ Solo hay preconteo en el observatorio |
| 2022-03-13 | Congreso | Senado, Cámara (Dep/Afro/Indígena/CITREP) | **Mesa + comuna** | `IvanCepedaDatos/Congreso 2022/MMV_2022_01_ANTIOQUIA.csv` (**UTF-16**, 578 MB); también `GeoCamara/Datos/ELECCIONES *_2022_ANTIOQUIA.csv` | ✅ |
| 2022-03-13 | Consulta Pacto Histórico | Consulta | Puesto | `IvanCepedaDatos/Consulta PH 2022/antioquia_pacto_historico_2022_puestos.csv` | ✅ |
| 2022-05-29 / 06-19 | Presidencia 1V / 2V | Presidente | **Mesa** (nacional) | `IvanCepedaDatos/Presidencia 2022/MMV_NACIONAL_PRESIDENTE_2022_{1v,2v}.csv` (`;`, latin-1) | ✅ |
| 2023-10-29 | Territoriales | Gob, Asamblea, Alcaldía, Concejo, JAL | **Mesa + comuna** | `Tecnicas/.../Regionales Antioquia 2023/MMV20231106.csv` (2,6 GB, incluye cédula); `IvanCepedaDatos/Regionales 2023/Regionales2023.csv` | ✅ |
| 2025-10-26 | Consultas PH (Presidente, Senado, Cámara) | Consulta | **Mesa** | `IvanCepedaDatos/Consultas PH 2025/*.xlsx`; `GeoCamara/Datos/CONSULTA * PH 2025.xlsx` | ✅ (preconteo) |
| 2025-10-19 | CMJ 2025 | CMJ | — | — | ❌ Por verificar |
| 2026-03-08 | Congreso + Consultas interpartidistas | Senado, Cámara, Consultas, CITREP | **Mesa + comuna** | `EscrutinioPH/Nuevo Reporte/Mmv20260314.csv` (1,9 GB nacional, `;`) | ✅ Consultas incluidas (171 mil filas en Antioquia) |
| 2026-05-31 | Presidencia 1V | Presidente | **Mesa** | `IvanCepedaDatos/Presidencia2026/PRECONTEO_MESAS_1VA2026.csv` (formato ancho: una columna por candidato) | ✅ preconteo; escrutinio en `anexos/MMV_Presidente1V_2026.zip` |
| 2026-06-21 | Presidencia 2V | Presidente | **Mesa** | `Resultados2daVuelta2026/detalle_nacional_presidencia_mesas.xlsx` | ✅ preconteo; escrutinio en `anexos/MMV_Presidente2V_2026.zip` |
| 2026 (jun–nov) | Atípicas en Antioquia | — | — | — | ❓ Por verificar |

**Divipole y puestos:** `GeoCamara/Datos/divipole_2026_antioquia.csv` (coordenadas, mesas, potencial por sexo, comuna), `IvanCepedaDatos/DIVIPOLE 2026 CORTE MARZO.xlsx`, `ProyeccionConteo/.../DIVIPOL_20260218_*.TXT` (ancho fijo, oficial), `WithGo/data/DOC-20260203-WA0063..xlsx`.

### Fuente externa: Observatorio de la Registraduría
- Catálogo: `https://observatorio.registraduria.gov.co/views/electoral/historicos-resultados.php`. Ojo: la URL `historico-resultados.html` solo muestra la portada.
- Descargas directas (ZIP): `anexos/MMV_Presidente1V_2026.zip`, `MMV_Presidente2V_2026.zip`, `MMV_CONGRESO_2026.zip`, `MMV_NACIONAL_PRESIDENTE_2022_{1v,2v}.zip`, `MMV_NACIONAL_PRESIDENTE_2018_{1v,2v}.zip`.
- Los CSV por departamento de 2023, Congreso 2022 y 2019 tienen el enlace en JavaScript (`href="#"`). Se sacan inspeccionando el JS de la página.
- Otras secciones: `censo.php` (potencial electoral), `divipole.php`, guía en PDF `anexos/Guia_de_consulta_Historico_resultados_electorales.pdf`.
- Preconteo con JSON: `resultadospreccongreso...`, `resultadosprecpresidente{1v,2v}...`. Ver `AuditorDiaDPH/APIPreconteo`.

---

## 3. Formatos heterogéneos (lo que el ETL debe normalizar)

| Fuente | Separador / codificación | Nombres de columnas | Notas |
|---|---|---|---|
| MMV 2022 Congreso | `,` con comillas, **UTF-16 LE** | `Código Departamento…Total Votos` + CITREP | Formato largo |
| MMV 2023 | `,`, UTF-8 | Igual + `Código Comuna`, `Cédula Candidato` | Algunas filas desplazan columnas (comas en los nombres), así que se lee con un parser que respete comillas |
| MMV 2026 | `;`, UTF-8 | camelCase (`departamentoCodigo`, `totalVotos`, …) + `id` | Nacional: filtrar `departamentoCodigo='01'` |
| MMV Pres 2022 | `;`, latin-1 | `DEP;MUN;ZONA;PUESTO;MESA;…;VOTOS` | Nombres con relleno de espacios |
| Preconteo Pres 1V 2026 | `,` | Ancho: `ivan, abelardo, …` | Hay que pivotear a formato largo |
| Pres 2V 2026 | xlsx | `Pre_<CANDIDATO>` + novedades | Pivotear |
| Consultas 2025 | xlsx | `dep,mun,zona,puesto,mesa,codpar,codcan,votos` | Mesa con relleno de ceros (`000001`) |
| CEDE `.dta.csv` 2000–2019 | `,` | `coddpto=5, codmpio=5001` (**DANE**) | Solo nivel municipio |

**Códigos especiales de candidato:** `996` blanco, `997` nulos, `998` no marcados (`00996…`). Se separan en las columnas `blancos`, `nulos`, `no_marcados`.

**Esquema canónico de salida (formato largo):**
```
eleccion_id | fecha | corporacion | circunscripcion | dane_mun | reg_mun | zona | puesto_reg | pid | mesa | comuna_cod | partido_norm | candidato_norm | votos
```

---

## 4. Codificación territorial estable (el núcleo del proyecto)

Principio: **el código de la Registraduría cambia con cada Divipole; el ID estable lo asignamos nosotros.**

| Nivel | ¿Estable entre años? | Llave propuesta |
|---|---|---|
| Departamento | Sí | `05` (DANE) ↔ `01` (Registraduría) |
| Municipio (125) | Sí | **DANE 5 dígitos** (`05001`). Cruce con la Registraduría (`01-001`) en `DashboardAnAGain/public/data/reg-to-divipola.json` |
| Subregión (9) + Valle de Aburrá | Sí | Tabla fija municipio → subregión |
| Comuna / corregimiento | Casi siempre (Medellín 01–16 comunas, 50/60/70/80/90 corregimientos) | `dane_mun + comuna_cod`. Validar 2022 vs 2023 vs 2026; donde no hay comuna, se deriva del puesto |
| Zona | **No** (se renumera; 99 = rural, 98 = cárcel, 90 = especiales) | Solo atributo, nunca llave |
| Puesto | **No** (se crean, cierran y renumeran puestos) | **`pid` = ID propio persistente** (`ANT-05001-0001`) |
| Mesa | **No** entre ciclos | Comparable **solo dentro del mismo Divipole** (ciclo 2022: Congreso/Pres 1V/2V; ciclo 2026: Congreso/Pres 1V/2V). Entre ciclos se compara por puesto |
| Vereda | No viene en los MMV | Los puestos rurales (zona 99) llevan el nombre de la vereda o corregimiento. Para el mapa: shapefile de veredas del DANE-MGN (**no está local**, descargarlo) |

**Algoritmo de cruce de puestos (`puesto_crosswalk`):**
1. Ancla = Divipole 2026, que tiene lat/lng. Cada puesto recibe un `pid`.
2. Para cada elección: coincidencia exacta por `(dane_mun, nombre normalizado)` con `normalize_puesto_name` de GeoCamara.
3. Si falla: rapidfuzz `token_set_ratio ≥ 90` dentro del mismo municipio (y la misma comuna si existe).
4. Si falla: mismo código `zona-puesto` y similitud ≥ 70.
5. Lo que quede va a `unmatched_puestos.csv` para revisión manual. GeoCamara ya tiene uno de partida.
6. Tabla de salida: `eleccion_id, puesto_reg, pid, metodo (exacto|fuzzy|codigo|manual|nuevo), score`.
7. Los puestos que ya no existen en 2026 reciben un `pid` nuevo y se ubican en el centroide del municipio (lógica de `calcular_centroide_municipio`).

**Partidos:** los nombres cambian entre elecciones (p. ej. "Pacto Histórico" como coalición en 2022 y como partido en 2026). Se arma una tabla `partido_crosswalk → partido_norm` y, como lente opcional, `familia` (asignada a mano y documentada para mantener la neutralidad).

---

## 5. Producto: funcionalidades

### Pantalla única ("respuestas en 5 minutos")
1. **Barra superior:** selector de elección (línea de tiempo 2018 → 2026) y buscador de territorio ("Bello", "Comuna 13", "I.E. …").
2. **Cuatro KPI:** participación, ganador y % obtenido, margen sobre el segundo, blanco + nulo. Cada uno con una flecha que lo compara con la elección comparable anterior.
3. **Mapa:** coropleta del ganador (o del % de un candidato o partido elegido). Recorrido: Antioquia → subregión → municipio → comuna → puestos como puntos.
4. **Ranking:** top 5 de candidatos o partidos en el territorio seleccionado, en barras horizontales.
5. **Ficha del territorio:** serie de tiempo de participación y de los principales partidos (2018–2026).
6. **Comparador A vs B:** dos elecciones o dos candidatos, con el swing por territorio (semaforización de DashboardAnAGain).
7. **Compartir:** el estado completo se guarda en la URL, con descarga en CSV de la vista actual.

Se omiten en el MVP: login, backend, tiempo real, predicciones, auditoría de E-14 y curules (EscrutinioPH ya las calcula; se pueden agregar después).

### Lenguaje
Español sencillo, sin jerga ("¿Quién ganó aquí?", "¿Votó más o menos gente que antes?"). Cada número lleva su fuente y fecha: "Registraduría, escrutinio" o "preconteo".

---

## 6. Stack recomendado

| Capa | Elección | Por qué |
|---|---|---|
| ETL | **Python + DuckDB** (+ pandas y rapidfuzz, que ya se usan) | DuckDB lee los CSV de 2 GB directamente (UTF-16 previa conversión) en segundos; no hace falta un PostgreSQL |
| Datos servidos | **JSON estáticos precalculados**: `/{eleccion}/municipios.json` y `/{eleccion}/puestos/{dane_mun}.json` (carga diferida) | Es lo que ya hace DashboardAnAGain: cero servidor y carga instantánea |
| Frontend | **React 19 + Vite 6 + D3** (fork de DashboardAnAGain) | Ya funciona con los mapas de Antioquia y Medellín |
| Mapa de puestos con calles | Se pospone. Si se necesita: MapLibre GL + OpenFreeMap | D3 cubre la coropleta y los puntos |
| Deploy | **Vercel** (estático) | DashboardAnAGain ya tiene la configuración |
| Geodatos | `antioquia-municipios.json`, `medellin-comunas.json` (ya simplificados), veredas DANE (pendiente) | — |

---

## 7. Diseño

- Minimalista, mobile-first y legible en un proyector: una pantalla, tres zonas (KPI / mapa / ranking).
- Paleta **neutral** para la interfaz. Los colores de partido se usan solo en los datos. Ojo: existen las paletas G4T0L (`GeoCamara/Datos/Paleta de colores G4T0L.png`, `Brand G4T0L/`) y PH; para una herramienta "para todo público" conviene la marca G4T0L/ingeniar, no la partidista.
- Tipografía sans con cifras tabulares, números grandes en los KPI y nada de gráficos decorativos.
- Tema claro y oscuro, contraste AA, y el color nunca es el único canal (etiquetas en el mapa y en el ranking).
- `DashboardAnAGain/awesome-design-md` tiene referencias de design systems.

---

## 8. Plan para el sábado (con el tiempo disponible)

**MVP (imprescindible):**
1. ETL DuckDB → esquema canónico para: Congreso 2022, Pres 2022 1V/2V, Territoriales 2023 (Gobernación, Alcaldía), Consultas 2025, Congreso 2026, Pres 2026 1V/2V. Todo a nivel mesa → puesto → comuna → municipio.
2. 2018 y 2019 **a nivel municipio** desde CEDE (ya local), para que la línea de tiempo cubra 2018–2026.
3. `puesto_crosswalk` con match exacto + fuzzy. Los no cruzados se marcan; no bloquean.
4. Frontend: fork de DashboardAnAGain con la pantalla única del §5 (puntos 1–5).

**Después:**
- Descargar los MMV de 2018 (presidencia), el escrutinio Pres 2026 y los CSV de 2019 del observatorio, para tener mesa en todo el periodo.
- Veredas (DANE-MGN), CMJ 2021/2025, elecciones atípicas, curules, comparador avanzado y el resto de departamentos.

---

## 9. Preguntas abiertas
1. ¿Marca visual: ingeniar/G4T0L neutral, o la línea gráfica de una campaña?
2. ¿Corporaciones prioritarias en territoriales 2023: solo Gobernación y Alcaldía, o también Asamblea, Concejo y JAL?
3. ¿Se muestran "familias políticas" (requiere una clasificación manual) o solo partidos y candidatos?
4. Para 2026 Presidencia, ¿preconteo (local) o escrutinio (descarga del observatorio)?
