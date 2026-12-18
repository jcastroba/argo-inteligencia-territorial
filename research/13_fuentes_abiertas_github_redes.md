# 13 · Fuentes abiertas en GitHub, datasets y redes sociales para perfiles de políticos

Fecha de corte: **2026-12-10**. Verificado con `gh api` (estrellas y fecha del último push), la API de
catálogo de datos.gov.co (Socrata), el índice de OpenSanctions y búsqueda web.
Complementa a `01_benchmark_internacional.md` y `02_fuentes_datos_api.md`, y no repite lo que ya está ahí:
la API de Congreso Visible, RUES, SIGEP PEP `3qxn-uc22`, Ley 2013 `83qu-fqy5` y `8tz7-h3eu`, SIRI `iaeu-rcn6`,
Cuentas Claras `jgra-rz2t` y `983a-bsim`, Google News, GDELT, Meta Ad Library, YouTube, X y TikTok
(estos últimos se actualizan en la §4).

**Conclusión corta.** En GitHub casi no hay nada colombiano que se pueda reutilizar tal cual. Los repositorios
sobre Congreso Visible, Gaceta y SECOP son ejercicios de clase, están abandonados o no tienen licencia. Lo
que más vale está **fuera de GitHub**: (a) OpenSanctions, que ya procesa y publica a diario las declaraciones
PEP de Función Pública y las listas de Senado y Cámara; (b) varios datasets oficiales del Congreso en
datos.gov.co que Argo todavía no usa (votaciones nominales del Senado y asistencia de la Cámara); (c) las
herramientas internacionales de captura de redes (4CAT, Zeeschuimer, atproto). En redes, hoy lo único
gratis y legal a escala es Bluesky, YouTube, Telegram (canales públicos) y las bibliotecas de anuncios. X se
paga por lectura y TikTok no da acceso a investigadores en Colombia.

---

## 1. Top 10 priorizado (impacto / esfuerzo)

| # | Recurso | Qué aporta a Argo | Esfuerzo | Riesgo legal/ético |
|---|---|---|---|---|
| 1 | **Votaciones nominales del Senado** en datos.gov.co `ucmr-52df` | 16.733 votos nominales: 202 senadores y 233 proyectos, del 14-feb-2017 al 25-sep-2024. Columnas `fecha, fullname, proyecto, vote`. Sirve para la pestaña "cómo vota" de los senadores con votos en Antioquia y para medir la cohesión de bancadas. Es la única fuente estructurada de votaciones nominales: lo demás está en PDF en la Gaceta. | **Bajo**: SODA, el mismo patrón que `donantes_contratistas.py`. El cruce por nombre usa el `norm()` de `vida_digital.py`. | Bajo: son datos oficiales de funcionarios en ejercicio. Ojo: termina en 2024 y no cubre el Congreso 2026–2030. |
| 2 | **OpenSanctions, datasets de Colombia**: `co_funcion_publica` (57.703 entidades, act. 2026-12-09), `co_senate` (205, 2026-12-07), `co_camara_representantes` (2.546, 2026-12-04) y `co_join_dots` (374 PEP de Directorio Legislativo/EITI) | Las declaraciones PEP de Función Pública ya vienen normalizadas en FollowTheMoney (JSON). Así no hay que raspar el aplicativo `fdci/consultaCiudadana`. Aporta cargos, entidades y fechas de vinculación de alcaldes, concejales, diputados y secretarios de Antioquia. | **Bajo**: un `requests.get` de `entities.ftm.json` por dataset (URLs en `data.opensanctions.org/datasets/latest/index.json`). | Medio-bajo: licencia **CC BY-NC 4.0** (uso académico sin ánimo de lucro, permitido). Se puede citar. Hay que excluir a parientes y a quien no sea PEP de elección o de cargo directivo. |
| 3 | **Cámara en datos.gov.co**: asistencia a plenarias `48i3-vuny` (181 representantes, sesiones desde el 20-jul-2026), integrantes de UTL `7w3p-s9ve` (act. 2026-11-10) y lista 2026–2027 `5pt5-nxdp` | Asistencia real y tamaño del equipo (UTL) de los 17 representantes de Antioquia. Es un indicador de desempeño simple para la ficha. | **Bajo**. `48i3-vuny` viene "ancha": una columna por sesión, así que hay que pivotarla. `5pt5-nxdp` tiene las columnas corridas y hay que limpiarla. | Bajo para el representante. Los integrantes de la UTL son servidores de bajo nivel: publicar solo el conteo y el costo, no los nombres. |
| 4 | **colombia-congress-watch** (`AI-Software-Factory-Company/colombia-congress-watch`) | Muestra de dónde descargar el XLSX completo de proyectos de ley de la Cámara (6.634 proyectos, 2008–2027) y cómo cruzarlo con la UTL, la asistencia y el salario para obtener "$ por proyecto" y "$ por sesión". | **Bajo-medio**: se reutiliza la **receta**, no el código (licencia "other", MVP de sep-2026). | Bajo. Las métricas de costo pueden sonar a ranking de "vagos": hay que presentarlas con contexto. |
| 5 | **Wikidata + PoliLoom / everypolitician.org** (OpenSanctions) | Argo ya consulta Wikidata en `fotos.py`. Se puede ampliar a la trayectoria: `P39` cargo ocupado con fechas, `P102` partido, `P69` educación y `P2002`/`P2003`/`P2397`/`P7085` cuentas de X, Instagram, YouTube y TikTok, que sirven para validar `vida_digital`. PoliLoom (MIT, activo) usa IA para completar los huecos de Wikidata sobre políticos. | **Bajo**: una consulta SPARQL más en el mismo script. | Bajo: CC0. Wikidata puede tener errores, así que se marca como fuente secundaria. |
| 6 | **Meta Ad Library API** + `facebookresearch/Ad-Library-API-Script-Repository` | Anuncios políticos en Colombia con "pagado por", gasto e impresiones por rango y distribución demográfica. Fundamental para la campaña de 2027 (precampaña desde mediados de 2027). El repositorio trae scripts listos en Python. | **Medio**: el usuario verifica su identidad en Meta (ver 02 §6). El repositorio tiene licencia "other" y su último push es de feb-2025, pero la API sigue vigente. | Bajo: es un archivo público hecho para la rendición de cuentas. Los anuncios políticos se guardan 7 años. |
| 7 | **Bluesky (AT Protocol)**: API pública `public.api.bsky.app` + SDK Python `MarshalX/atproto` (MIT, activo) | Publicaciones, seguidores y respuestas de cuentas públicas, gratis, sin token y sin pago. El campo `bluesky` ya existe en `vida_digital.py`. | **Bajo**. | Bajo. Hoy la presencia de políticos antioqueños en Bluesky es marginal: el impacto depende de que la midamos primero. |
| 8 | **YouTube**: Data API v3 (ver 02) + `jdepoix/youtube-transcript-api` (MIT, 8,7 k★, activo) | Transcripción de discursos, entrevistas y transmisiones de candidatos. Permite análisis de discurso (temas, ataques, promesas) en las fuentes del propio actor. Es el complemento de `medios.py`. | **Medio**: hay que asignar el canal a cada actor y luego hacer el análisis de texto. | Medio: la librería de transcripción usa endpoints no oficiales, en zona gris frente a los ToS de YouTube. Volumen bajo, solo canales de políticos y nada de comentarios de ciudadanos. |
| 9 | **FollowTheMoney + nomenklatura** (OpenSanctions, MIT, activos) | Un modelo estándar de entidades (Persona, Empresa, Contrato, Membresía) y desduplicación asistida para unir actores, donantes (Cuentas Claras), contratistas (SECOP) y PEP con un mismo identificador. Es lo que usan Aleph y OCCRP. | **Medio-alto**: implica adaptar el grafo actual. Conviene hacerlo solo si los homónimos ya son un problema real. | Bajo. |
| 10 | **4CAT + Zeeschuimer** (Digital Methods Initiative, activos al 2026-12-10) | Zeeschuimer es una extensión de navegador que guarda lo que el investigador **ve** al navegar TikTok, Instagram, X, Threads o LinkedIn. 4CAT importa esos datos y los analiza (co-hashtags, redes, línea de tiempo). Es la vía académica estándar para TikTok e Instagram sin API. | **Medio**: es captura semimanual, por cuenta de candidato. | Medio: la captura la hace el usuario, pero sigue rozando los ToS. Usarla solo con perfiles públicos de candidatos, sin cuentas privadas, guardar únicamente agregados de terceros y documentarlo en la metodología. |

Fuera del top 10, pero útiles como **referencia metodológica**: el TFM de amplificación política en X en
Colombia 2026 (co-repost con Leiden), la arquitectura de los E-14 de 2026 documentada por `dertilo`, los
algoritmos de banderas rojas de contratación (`cardinal-rs`, FUNES) y Querido Diário como modelo para la
Gaceta de Antioquia. Todos están en la tabla.

---

## 2. Tabla completa

Columnas: **Act.** = fecha del último push (`pushed_at`) o de la última actualización del dataset. **Leng.** =
lenguaje. **Esf.** = esfuerzo (B bajo, M medio, A alto). **Riesgo** = legal/ético.

### 2.1 Colombia: Congreso, Registraduría, contratación, perfiles

| Nombre | URL | Qué hace | Licencia | Act. | Leng. | Cobertura | Uso en Argo | Esf. | Riesgo |
|---|---|---|---|---|---|---|---|---|---|
| Votaciones plenaria Senado | datos.gov.co `ucmr-52df` | Voto nominal por senador y proyecto | Datos abiertos (gov.co) | 2024-10-29 | SODA | Senado 2017–2024 | Historial de votos de senadores con votos en Antioquia y cohesión de bancada | B | Bajo |
| Asistencia plenarias Cámara | `48i3-vuny` | Asistió/no asistió por sesión | gov.co | 2026-09-18 | SODA | Cámara 2026– | Indicador de asistencia en la ficha | B | Bajo |
| UTL Cámara | `7w3p-s9ve` | Integrantes y cargos de las UTL | gov.co | 2026-11-10 | SODA | Cámara 2026 | Tamaño y costo del equipo (solo agregados) | B | Medio (nombres de empleados) |
| Representantes 2026–2027 | `5pt5-nxdp` | Lista con partido y correo | gov.co | 2026-11-11 | SODA | Cámara 2026 | Validar la lista de electos de `congreso_actores.py` | B | Bajo |
| Proyectos de ley Senado | `feim-cysj` | Proyectos radicados | gov.co | 2023-12-06 | SODA | Senado hasta 2023 | Autorías (complementa la API de Congreso Visible) | B | Bajo |
| OpenSanctions `co_funcion_publica` | data.opensanctions.org/datasets/latest/co_funcion_publica | Declaraciones PEP de Función Pública en FtM | CC BY-NC 4.0 | 2026-12-09 | JSON | Nacional, vigente | Cargos y entidades de funcionarios PEP de Antioquia | B | Medio-bajo |
| OpenSanctions `co_senate` / `co_camara_representantes` | idem | Congresistas actuales e históricos | CC BY-NC 4.0 | 2026-12-07 / 2026-12-04 | JSON | Nacional | Identificadores cruzados (QID de Wikidata y otros) | B | Bajo |
| OpenSanctions `co_join_dots` | idem; origen peps.directoriolegislativo.org/colombia | PEP y sus vínculos (proyecto Joining the Dots, Directorio Legislativo/EITI) | CC BY-NC 4.0 | 2026-04-15 | JSON | Nacional, sector extractivo | Vínculos PEP-empresa para el grafo | B | Medio (vínculos familiares: filtrar) |
| colombia-congress-watch | github.com/AI-Software-Factory-Company/colombia-congress-watch | Costo por curul vs. actividad legislativa | Other (sin SPDX) | 2026-09-24 | Python | Cámara 2008–2027 | Receta de ingesta: XLSX de proyectos de Cámara + UTL + asistencia | B-M | Bajo |
| ColombiaScraper | github.com/fabriziocucina/ColombiaScraper | Scraper de proyectos de ley del Congreso | MIT | 2025-06-22 | Python | Congreso | Alternativa si falla la API de Congreso Visible | M | Bajo |
| congresovisible (dav009) | github.com/dav009/congresovisible | Volcados de votos del Senado | Sin licencia | 2014-11-15 | Python | ~2010–2014 | Solo histórico; obsoleto | — | Bajo |
| CongresoVisible (soreygarcia, jfosorio, ricarsant) | github.com/soreygarcia/CongresoVisible etc. | Ejemplos de uso de la antigua API de Congreso Visible | GPL-2.0 / sin licencia | 2014–2021 | C#/Python/JS | — | No usar: API antigua | — | — |
| analisis_NLP_gacetas_del_congreso | github.com/aariverap/analisis_NLP_gacetas_del_congreso | NLP sobre PDFs de la Gaceta del Congreso | Sin licencia | 2025-11-29 | Jupyter | Muestra | Ideas para extraer votaciones nominales y ponencias de PDF | M | Bajo |
| colombian-congress-nlp | github.com/alejandro-sarria-morales/colombian-congress-nlp | Lenguaje de "asco" en sesiones del Congreso | Sin licencia | 2025-09-05 | Jupyter | Sesiones | Referencia para análisis de discurso parlamentario | M | Bajo |
| Polarizacion_politica | github.com/Grajales-Camilo/Polarizacion_politica | Medición de polarización con datos de Congreso Visible | Sin licencia | 2024-06-11 | Jupyter | Congreso | Contrastar con nuestro índice ideológico (doc 05) | B | Bajo |
| elecciones-colombia-2026 (dertilo) | github.com/dertilo/elecciones-colombia-2026 | Descargador de los PDF E-14 de 2026 y documentación de la arquitectura de la Registraduría (JSON estáticos, códigos, fallback GraphQL) | Sin licencia | 2026-06-21 | Python | Presidencia 2026 1V | Guía para bajar actas por mesa si se requiere auditoría de puestos en Antioquia | M | Bajo (datos públicos; 22 GB) |
| scraping-elecciones-colombia-2026 | github.com/ahenaor/scraping-elecciones-colombia-2026 | Scraping y limpieza de resultados 2026 | MIT | 2026-03-09 | Jupyter | Congreso 2026 | Contraste de cifras con nuestro ETL | B | Bajo |
| verifacta-colombia-2026 | github.com/monicasotos/verifacta-colombia-2026 | Diferencias entre preconteo y escrutinio | Sin licencia | 2026-08-20 | Python | 2026 | Idea de indicador "diferencia preconteo-escrutinio" por puesto | M | Bajo |
| analisis-elecciones-colombia | github.com/fredericksalazar/analisis-elecciones-colombia | Visualización legislativa 2022–2026 en D3 | GPL-3.0 | 2026-04-30 | JS | Congreso 2022–2026 | Referencia de UX (GPL: no copiar código a Argo) | B | Bajo |
| eleccionesColombia2019 | github.com/john-guerra/eleccionesColombia2019 | Apertura de datos de las regionales 2019 | MIT | 2019-10-29 | — | Territoriales 2019 | Contraste de 2019 | B | Bajo |
| VISOR_DIVIPOLE | github.com/FelipeDelgado17/VISOR_DIVIPOLE | Visor de Divipole por año | Sin licencia | 2026-10-19 | HTML | Nacional | Revisar si trae Divipole históricos ya limpios | B | Bajo |
| Divipole 2023 georreferenciado | datos.gov.co `mv2e-prx5` | Puestos con coordenadas | gov.co | 2023-10-11 | SODA | Territoriales 2023 | Base para 2027 (el Divipole 2027 sale cerca de la elección) | B | Bajo |
| radiografia-secop-colombia | github.com/jmontesr/radiografia-secop-colombia | Hallazgos sobre 890 k procesos de SECOP II en 2026 (36 % sin UNSPSC, 49 % con un solo oferente) | Sin licencia | 2026-12-01 | — | Nacional 2026 | Indicadores de riesgo para contratistas-donantes (doc 06) | B | Bajo (es promoción de un servicio comercial) |
| Analisis-Proveedores-Secop / Query-SECOP | github.com/varqui19/..., andreslb18/... | Consultas a la API de SECOP | Sin licencia | 2026-07 / 2021 | Python | — | Nada nuevo frente a 02 §1 | — | — |
| consultas-rues | github.com/miguelgarces123/consultas-rues | Consulta a la web de RUES | GPL-3.0 | 2021-03-25 | PHP | — | No usar: el dataset `c82u-588k` (doc 02) es mejor | — | Medio (scraping) |
| procuraduria-antecedentes-scraping | github.com/MartinMedra/procuraduria-antecedentes-scraping | Scraping del certificado de antecedentes | Sin licencia | 2025-11-24 | Python | — | No usar: hay que evadir la pregunta de seguridad; usar SIRI `iaeu-rcn6` | — | **Alto** |
| nexos (el3ctron) | github.com/el3ctron/nexos | Idea de software de vínculos de políticos | GPL-2.0 | 2018-02-13 | — | — | Vacío: solo concepto | — | — |
| representaciones_paro | github.com/caordonezp/representaciones_paro | Análisis de tuits de influenciadores en el paro de 2021 | CC0 | 2021-06-05 | — | 2021 | Referencia de método (framing) | B | Medio (incluye usuarios no públicos) |
| Transparencia por Colombia `3de3datos` | github.com/transparenciacolombia/3de3datos | Iniciativa 3de3 (declaraciones voluntarias) | Sin licencia | 2017-09-30 | Ruby | 2017 | Histórico; sin uso | — | — |
| Cuestión Pública (GitHub) | github.com/cuestionpublica | 3 repos de 2018–2019 (`TweetsEquipoPazGob`, `sondeo`) | Sin licencia | 2019 | — | — | Sin uso; su trabajo de datos no está abierto en GitHub | — | — |
| Datasketch (GitHub) | github.com/datasketch | Visualizaciones (R/TS) de clientes; sin datasets políticos abiertos | Mixta | 2026-11 | R/TS | — | Sin uso directo | — | — |

**No encontrado en GitHub** (busqué por organización y por palabra clave): La Silla Vacía (sin organización),
MOE, Colombiacheck, Linterna Verde (solo un repo de Arduino de 2014), Congreso Visible (la API está en 02,
pero no hay repo oficial), Rutas del Conflicto y Monitor Ciudadano (solo web, sin descarga masiva ni API
pública). Colombiacheck tampoco expone la API de WordPress (`/wp-json` → 404). La de la MOE sí (`/wp-json` → 200).

### 2.2 Latinoamérica e internacional (replicables)

| Nombre | URL | Qué hace | Licencia | Act. | Leng. | Cobertura | Uso en Argo | Esf. | Riesgo |
|---|---|---|---|---|---|---|---|---|---|
| Serenata de Amor | github.com/okfn-brasil/serenata-de-amor | IA que detecta gastos sospechosos de diputados (cuota parlamentaria) | MIT | 2024-01-31 (ya no recibe cambios) | Python | Brasil | Modelo de "alertas" explicables sobre gasto público; en Colombia aplicaría a gastos de campaña (`983a-bsim`) | M | Bajo |
| perfil-politico | github.com/okfn-brasil/perfil-politico | Perfil de candidatos: trayectoria, bienes, partidos | GPL-3.0, **archivado** | 2022-09-21 | Python | Brasil | Esquema de la ficha de candidato (campos y cálculos) | B (idea) | Bajo |
| Querido Diário | github.com/okfn-brasil/querido-diario | Scrapers de diarios oficiales municipales + búsqueda | MIT | 2026-10-12 | Python | Brasil | Patrón para la Gaceta Departamental de Antioquia y los decretos municipales (nombramientos) | M-A | Bajo |
| eleicoes-brasil | github.com/turicas/eleicoes-brasil | Limpieza y normalización de datos del TSE | GPL-3.0 | 2026-11-22 | Python | Brasil | Referencia de ETL electoral | B | Bajo |
| Poderopedia (PoderVocabulary, plug-and-play) | github.com/poderopedia | Ontología de relaciones de poder y CMS | Sin licencia / NOASSERTION | 2013 | JS/Python | Chile | El **vocabulario de relaciones** (familiar, societaria, política) sirve para tipificar las aristas del grafo | B | Bajo |
| VotaInteligente | github.com/ciudadanointeligente/votainteligente-portal-electoral | Portal de propuestas y compromisos de candidatos | GPL-3.0 | 2022-11-22 | Python | Chile | Idea: "compromisos" del candidato vs. votos posteriores | M | Bajo |
| Ojo Público: FUNES | ojo-publico.com (sin repo público; `OjoPublico/data` vacío) | Índice de riesgo de corrupción en contratos (metodología de Fazekas, más de 20 indicadores) | No publicado | 2020 | — | Perú | Copiar la **metodología** para SECOP II en Antioquia | M | Bajo |
| OjoPublico/candidatos | github.com/OjoPublico/candidatos | Dataset de candidatos regionales | Sin licencia | 2014 | — | Perú | Referencia de esquema | — | — |
| Chequeado: chequeabot-legacy / botletin-oficial | github.com/chequeado | Detección de frases chequeables; scraping del Boletín Oficial con IA | MIT / sin licencia | 2025-05 / 2026-03 | Python/JS | Argentina | Detectar afirmaciones verificables en las transcripciones de YouTube (#8) | M | Bajo |
| Votaciones nominales HCDN | github.com/FFA-Argentina/HCDN-votaciones, congresointeractivo/actas_votaciones | Votaciones nominales de diputados | Sin licencia | 2026-03 / 2023 | HTML | Argentina | UX de "cómo votó" | B | Bajo |
| congresopy | github.com/alanhlopez/congresopy | Monitoreo del Congreso de Paraguay: votaciones nominales en sitio estático | AGPL-3.0 | 2026-11-14 | HTML | Paraguay | Arquitectura muy parecida a Argo (estático + JSON) | B | Bajo |
| OpenSanctions | github.com/opensanctions/opensanctions | Recolectores de PEP y sanciones (incluye los 4 de Colombia) | MIT (código), CC BY-NC (datos) | 2026-12-10 | Python | Global | Ver top #2 | B | Bajo |
| FollowTheMoney / nomenklatura / yente | github.com/opensanctions/followthemoney, /nomenklatura, /yente | Modelo de entidades, desduplicación, API de cruce | MIT | 2026-12 | Python | — | Ver top #9 | M-A | Bajo |
| PoliLoom / everypolitician.org | github.com/opensanctions/poliloom, /everypolitician.org | Completar datos de políticos en Wikidata con IA y verificación humana | MIT | 2026-11-30 / 2026-12-07 | Python/TS | Global | Ver top #5 | B | Bajo |
| everypolitician-data (mySociety) | github.com/everypolitician/everypolitician-data | Legislaturas del mundo | Sin licencia | 2023-10-26 | Ruby | Colombia hasta ~2018 | No usar: lo reemplaza everypolitician.org | — | — |
| OCCRP Aleph | github.com/alephdata/aleph | Buscador de documentos y entidades | MIT | 2026-02-20 | JS/Python | — | Ya evaluado en 01; pesado para Argo | A | Bajo |
| memorious | github.com/alephdata/memorious | Framework liviano de scraping de documentos | MIT | 2026-05-20 | Python | — | Si se raspa la Gaceta del Congreso (PDF) | M | Bajo |
| cardinal-rs + kingfisher-collect | github.com/open-contracting/cardinal-rs, /kingfisher-collect | Banderas rojas sobre datos OCDS; descarga OCDS | MIT / BSD-3 | 2026-12-07 / 2026-12-09 | Rust/Python | Colombia: solo `colombia_ani_records` en kingfisher | Indicadores de riesgo estándar para contratos; habría que convertir SECOP II a OCDS | M-A | Bajo |
| Pupa (Open Civic Data) | github.com/opencivicdata/pupa | Framework de scrapers legislativos | BSD-3 | 2026-11-13 | Python | EE. UU. | Solo como modelo de datos (Person, Membership, Vote) | — | — |

### 2.3 Redes sociales: herramientas y datasets

| Nombre | URL | Qué hace | Licencia | Act. | Leng. | Cobertura | Uso en Argo | Esf. | Riesgo |
|---|---|---|---|---|---|---|---|---|---|
| atproto (Python) | github.com/MarshalX/atproto | SDK de Bluesky | MIT | 2026-12-06 | Python | Bluesky | Top #7 | B | Bajo |
| youtube-transcript-api | github.com/jdepoix/youtube-transcript-api | Subtítulos y transcripciones | MIT | 2026-12-03 | Python | YouTube | Top #8 | B | Medio (endpoint no oficial) |
| yt-dlp | github.com/yt-dlp/yt-dlp | Metadatos y audio de videos | Unlicense | 2026-12-09 | Python | Multiplataforma | Audio de transmisiones sin subtítulos, que luego se transcribe con Whisper | M | Medio (ToS) |
| youtube-comment-downloader | github.com/egbertbouman/youtube-comment-downloader | Comentarios sin API | MIT | 2026-10-15 | Python | YouTube | **No recomendado**: comentarios de ciudadanos privados | — | Alto |
| Ad-Library-API-Script-Repository | github.com/facebookresearch/Ad-Library-API-Script-Repository | Scripts para la Ad Library API | Other | 2025-02-03 | Python | Meta | Top #6 | M | Bajo |
| 4CAT | github.com/digitalmethodsinitiative/4cat | Captura y análisis; fuentes: bsky, telegram, tiktok, instagram, threads, twitterv2, facebook, linkedin… | MPL-2.0 (NOASSERTION en GitHub) | 2026-12-10 | Python | Multiplataforma | Top #10 | M | Medio |
| Zeeschuimer | github.com/digitalmethodsinitiative/zeeschuimer | Extensión que guarda lo que se ve al navegar | MPL-2.0 | 2026-12-10 | JS | TikTok, IG, X, Threads, LinkedIn | Top #10 | M | Medio |
| telegram-tracker | github.com/estebanpdl/telegram-tracker | Recolecta canales públicos de Telegram y su red de reenvíos | Apache-2.0 | 2026-11-11 | Python | Telegram | Canales públicos de campañas y medios regionales; red de reenvíos | M | Bajo-medio |
| Telethon / Kurigram / TDLib | codeberg.org/Lonami/Telethon (GitHub archivado 2026-02), github.com/kurigram-org/kurigram, github.com/tdlib/td | Clientes de la API MTProto | MIT / LGPL-3.0 / BSL-1.0 | 2026-02 / 2026-12-10 / 2026-12-10 | Python/C++ | Telegram | Base de telegram-tracker. Ojo: Telethon se mudó a Codeberg | M | Bajo-medio |
| CooRTweet | github.com/nicolarighetti/CooRTweet | Detección de comportamiento coordinado (cualquier plataforma) | NOASSERTION | 2026-11-08 | R | — | Detectar amplificación coordinada sobre los posts de candidatos (con datos que ya tengamos) | M | Medio |
| CooRnet | github.com/fabiogiglietto/CooRnet | Coordinated link sharing (CrowdTangle) | MIT, **archivado** | 2024-08-14 | R | — | No usar: CrowdTangle cerró en ago-2024 | — | — |
| auto-archiver (Bellingcat) | github.com/bellingcat/auto-archiver | Archiva posts y videos desde una hoja de cálculo | MIT | 2026-12-07 | Python | Multiplataforma | Evidencia de piezas de campaña (capturas con hash) para la línea de tiempo | B-M | Bajo |
| twscrape / twikit | github.com/vladkens/twscrape, github.com/d60/twikit | Raspan X con cuentas (API interna) | MIT | 2026-12-10 / 2026-03-10 | Python | X | **No usar**: viola los ToS de X (ver §4) | — | **Alto** |
| snscrape | github.com/JustAnotherArchivist/snscrape | Scraper multiplataforma | GPL-3.0 | 2023-11-15 | Python | — | Muerto para X desde 2023 | — | — |
| TikTok Research API wrappers | github.com/tiktok/tiktok-research-api-wrapper, HohnerJulian/ResearchTikPy | Clientes de la Research API | MIT | 2026-10 / 2026-06 | R/Python | TikTok | No aplicable: Colombia no es elegible | — | — |
| TFM amplificación política en X 2026 | github.com/Manedi/tfm-amplificacion-politica-colombia-2026 | Grafo de co-repost + Leiden + postura hacia actores; elecciones presidenciales 2026 (may-2025 a may-2026) | Sin licencia | 2026-09-01 | Python | Colombia 2026 | Metodología para la red de amplificación si algún día compramos datos de X; comparar comunidades con nuestras coaliciones (doc 07) | M | Medio (datos de usuarios: solo agregados) |
| DFRLab Twitter-Interactions-Graph | github.com/DFRLab/Twitter-Interactions-Graph | Notebook de grafo de interacciones | Sin licencia | 2019-04-18 | Jupyter | — | Referencia | B | Bajo |
| Corpus Twitter Colombia (Zenodo 5699123) | zenodo.org/records/5699123 | Anexo de tesis: subcorpus de tuits de Colombia (ZIP ~198 MB) | CC BY 4.0 | 2021-11-14 | ZIP | Colombia (fecha exacta por revisar) | Histórico pre-2021; revisar su contenido antes de usarlo | B | Medio (puede incluir usuarios privados) |
| Colombian Election Campaign on Twitter 2018 | data.mendeley.com/datasets/kftxhnvjgz/1 | Tuits de la campaña presidencial 2018 (agenda-setting) | Por revisar en Mendeley | 2018 | — | Presidencia 2018 | Contraste para 2018 (prioridad baja según la memoria del proyecto) | B | Medio |

---

## 3. Estudios y monitoreos de discurso político en redes (Colombia 2026)

No hay datasets descargables. Sirven como **referencia y benchmark** de lo que Argo mida:

- **MOE + PNUD + FLIP, eMonitor+** (reportes de 2026): monitoreo de la conversación político-electoral en X y
  Facebook. Halló que el 95,3 % de la conversación de la segunda vuelta (11–16 de junio) era tóxica y que el 4,7 %
  era discurso de odio, con más de 2.299 publicaciones violentas en la mañana de la elección. También concluyó
  que los candidatos y las figuras visibles influyen de forma determinante en la hostilidad. Los informes están
  en PDF en moe.org.co (ej. `wp-content/uploads/2026/06/Reporte-02.-eMonitor-19062026.pdf`). Se pueden listar
  por la API de WordPress de la MOE.
- **MOE, informe de financiación de presidencia 2026**: advierte que el Ads Transparency Center de Google **no
  permite distinguir en Colombia la pauta política** del resto de anuncios. Por eso Meta es la única biblioteca
  útil para pauta.
- **IDEA Internacional, "Desinformación electoral en Colombia"** (may-2026): plataformas usadas para
  informarse en Colombia (Digital News Report 2025): Facebook 47 %, WhatsApp 35 %, YouTube 34 %, Instagram
  28 %, TikTok 27 % y **X 13 %**. Para priorizar, X pesa poco en el consumo y mucho en la agenda de las élites.
- **Misión de Observación Electoral de la UE 2026** (informe final): recomienda obligar a las plataformas a abrir
  los datos de quién compra publicidad política y cuánto paga.
- **La Silla Vacía** (citado en prensa, 2026): reportó unas 2.300 cuentas en 22 comunidades anómalas que
  amplificaban a los candidatos punteros. No publicó los datos.
- **Linterna Verde y DFRLab**: no encontré informes propios sobre las elecciones de 2026 (Linterna Verde sale
  como fuente citada en La Silla Vacía). No hay datos abiertos.
- **Colombiacheck**: chequeos en la web, sin API.

Uso en Argo: una sección "Contexto digital" que cite estos hallazgos, en vez de intentar replicarlos sin datos.

---

## 4. Redes sociales: qué es viable hoy

### 4.1 Estado verificado de cada plataforma (dic-2026)

| Plataforma | Acceso para un proyecto académico en Colombia | Costo | Fuente |
|---|---|---|---|
| **X (Twitter)** | Solo API de pago por uso (créditos prepagados). Precio por recurso devuelto: **lectura de post US$0,005**, lectura de usuario US$0,010 y lecturas "propias" US$0,001. Tope de **3 M lecturas de posts al mes** (más volumen, solo Enterprise). No hay nivel gratis ni programa académico. Bono de US$20 en créditos con la primera compra. Los ToS prohíben raspar sin consentimiento escrito y fijan **daños liquidados de US$15.000 por cada millón de posts** accedidos en 24 h, con fuero en Texas. | Pago | docs.x.com/x-api/getting-started/pricing; Knight Institute; conductatlas |
| **Meta Ad Library API** | Abierta con verificación de identidad. Colombia sí tiene anuncios políticos con "pagado por" y gasto. Ojo: Meta **prohibió los anuncios políticos en la UE desde el 6-oct-2025**, pero eso no afecta a Colombia. | Gratis | transparency.meta.com; about.fb.com |
| **Meta Content Library + API** (posts públicos de FB e IG) | Para investigadores de instituciones académicas o de investigación calificadas, en todo el mundo salvo países sancionados. La solicitud la revisa el CASD y Meta tarda 2–3 semanas más. Sin costo en la interfaz web ni en el Secure Research Environment de Meta. **Requiere afiliación universitaria**: Argo es académico, así que hay que pedirlo con la universidad del autor. Los datos no se pueden sacar del entorno seguro, solo resultados agregados. | Gratis | developers.facebook.com/docs/content-library-and-api/get-access |
| **TikTok Research API** | Elegibles: instituciones académicas de EE. UU., EEE, Reino Unido, Canadá y Suiza; ONG de investigación de la UE; Brasil solo para estudios de seguridad infantil. **Colombia no es elegible.** La Commercial Content API cubre solo anuncios en Europa. | — | developers.tiktok.com/products/research-api |
| **YouTube Data API v3** | API key gratis, 10.000 unidades al día (`search` = 100 y `videos`/`channels` = 1). Si se consulta por canal ya conocido (`playlistItems`), alcanza para cientos de actores al día. | Gratis | 02 §6 |
| **Bluesky** | API pública sin autenticación (`public.api.bsky.app`, con caché) y firehose/Jetstream abiertos. Límites "generosos" sin cifra oficial. Advertencia de Bluesky: que los datos sean públicos no otorga derechos y las leyes siguen aplicando. | Gratis | docs.bsky.app (rate limits, Jetstream) |
| **Telegram** | API MTProto gratis con `api_id` de una cuenta. Los canales públicos son legibles. Hay herramientas maduras (telegram-tracker, 4CAT). | Gratis | github.com/estebanpdl/telegram-tracker |
| **Google Ads Transparency Center** | Consulta web por anunciante. En Colombia no separa la pauta política (MOE). Google prohíbe la pauta política durante las vedas electorales en AR, CL, CO, MX y PE. | Gratis, manual | support.google.com/adspolicy; MOE |
| **Instagram, Threads, Facebook (orgánico, fuera de Content Library)** | Sin API pública de lectura de terceros. Solo Zeeschuimer (captura del investigador) o Content Library. | — | — |
| **CrowdTangle** | Cerrado desde ago-2024. Lo reemplazó Content Library. | — | — |

### 4.2 Viable hoy **sin presupuesto**

1. **Inventario de cuentas oficiales** (ya en `vida_digital`), validado con las propiedades de Wikidata
   (P2002 X, P2003 Instagram, P2397 YouTube, P7085 TikTok, P12361 Bluesky). Es manual-asistido y no tiene riesgo.
2. **YouTube**: últimos videos, vistas y transcripciones de los canales de candidatos y partidos. Tiene el mayor
   valor por peso: discurso propio, fechado y citable.
3. **Meta Ad Library**: gasto en pauta por candidato y página, por semana, en precampaña y campaña 2027. Hay que
   cruzarlo con Cuentas Claras: "gasto en pauta Meta declarado vs. observado".
4. **Bluesky y Telegram**: actividad de cuentas y canales públicos. Volumen bajo en Antioquia, pero gratis y limpio.
5. **Meta Content Library**: es gratis pero exige solicitud institucional (2–3 semanas o más). Es la **única vía
   legal** a posts orgánicos de Facebook e Instagram, las redes más usadas en Colombia. Recomendado: iniciar la
   solicitud ya.
6. **Zeeschuimer + 4CAT** para TikTok e Instagram de los candidatos a Gobernación y a la Alcaldía de Medellín
   (pocos actores y captura periódica a mano).
7. **Contexto**: citar MOE eMonitor+, IDEA y la UE (§3).

### 4.3 Viable **con presupuesto**

| Opción | Costo estimado | Qué compra | Nota |
|---|---|---|---|
| X pay-per-use, solo cuentas de actores | ~300 actores de Antioquia × ~60 posts/mes = 18.000 posts × US$0,005 = **~US$90/mes**, más lecturas de usuario (perfiles, seguidores) a US$0,01 | Timeline de los propios actores, métricas de interacción | Volumen sostenible. Evitar búsquedas abiertas, que traen posts de ciudadanos y disparan el costo. |
| X pay-per-use, búsquedas temáticas (ej. "Gobernación de Antioquia") | Un tema con 3.000 posts/día ≈ 90 k/mes ≈ **US$450/mes** por tema | Conversación pública, red de amplificación (método del TFM de Manedi) | Hay que guardar solo agregados de usuarios no públicos (Ley 1581). Tope de 3 M lecturas al mes. |
| Social listening comercial (Meltwater, Brandwatch, Talkwalker; ver 01 §1.3) | Miles de US$ al año | Cobertura multiplataforma ya licenciada | Normalmente fuera de un presupuesto académico. |
| Proveedores de scraping (Apify, Bright Data y similares) | Variable | TikTok, IG, X sin API oficial | **No recomendado**: traslada el incumplimiento de ToS al proyecto y es un riesgo reputacional para una plataforma académica. |

### 4.4 No hacer

- Raspar X con twscrape, twikit o similares (ToS, daños liquidados, bloqueo de cuentas).
- Descargar comentarios o respuestas de ciudadanos para perfilarlos, o publicar cuentas de usuarios no públicos.
  En redes, el objeto de estudio son los **actores políticos** y los **agregados** de la conversación.
- Raspar el certificado de antecedentes de la Procuraduría (evade un control). Usar SIRI `iaeu-rcn6`.

### 4.5 Marco legal y ético mínimo

- **Ley 1581 de 2012 (habeas data)**: las declaraciones públicas de servidores y candidatos en ejercicio de su
  rol son de interés público. Los datos de ciudadanos privados (comentaristas, familiares en las declaraciones
  de la Ley 2013, empleados de UTL) se excluyen o se agregan.
- **Licencias**: OpenSanctions es CC BY-NC (citar y no hacer uso comercial). Los repos "sin licencia" de la §2 son
  solo de lectura: se reutilizan ideas, no código. El código GPL/AGPL no se copia a Argo.
- **Trazabilidad**: cada dato de redes guarda su URL, la fecha de captura y el método (API, captura manual o
  anuncio), igual que `medios.py`.

---

## 5. Siguientes pasos sugeridos (en orden)

1. `ucmr-52df` + `48i3-vuny` → "cómo vota" y "asistencia" en la ficha de los congresistas (1–2 días).
2. Bajar `co_funcion_publica` de OpenSanctions → cargos PEP de funcionarios antioqueños (1 día).
3. Ampliar la consulta SPARQL de `fotos.py` → cargos (P39), partido (P102) y cuentas de redes (½ día).
4. Pedir el acceso a Meta Content Library con la universidad (trámite, en paralelo).
5. Ad Library + YouTube → módulo "pauta y discurso" para 2027 (1 semana).
6. Decidir el presupuesto de X según §4.3. Si no hay presupuesto, X queda como enlaces manuales.

---

## Fuentes

- GitHub (metadatos con `gh api repos/<repo>`, 2026-12-10): todos los repos enlazados en la §2.
- datos.gov.co: `https://www.datos.gov.co/api/views/<id>.json` y catálogo `api.us.socrata.com/api/catalog/v1`.
- OpenSanctions: `https://data.opensanctions.org/datasets/latest/index.json`; licencia https://www.opensanctions.org/licensing/
- X API pricing: https://docs.x.com/x-api/getting-started/pricing · https://opentermsarchive.org/en/memos/x-replaces-its-dollar200-entry-level-api-plan-with-a-pay-per-use-model/
- X ToS (daños liquidados): https://knightcolumbia.org/content/knight-institute-says-xs-new-terms-of-service-will-stifle-independent-research · https://conductatlas.com/platform/x/x-terms-of-service/liquidated-damages-for-post-access-violations/
- Meta Content Library: https://transparency.meta.com/researchtools/meta-content-library · https://developers.facebook.com/docs/content-library-and-api/get-access
- Meta, anuncios políticos en la UE: https://about.fb.com/news/2025/07/ending-political-electoral-and-social-issue-advertising-in-the-eu/
- TikTok Research API: https://developers.tiktok.com/products/research-api · https://developers.tiktok.com/docs/en/research-api-faq
- Bluesky: https://docs.bsky.app/docs/advanced-guides/rate-limits · https://docs.bsky.app/blog/jetstream
- Google, política de contenido político: https://support.google.com/adspolicy/answer/6014595
- MOE eMonitor+: https://moe.org.co/wp-content/uploads/2026/06/Reporte-02.-eMonitor-19062026.pdf · https://www.portafolio.co/economia/gobierno/la-comunicacion-toxica-domina-el-95-de-publicaciones-en-redes-sociales-durante-la-carrera-presidencial-496580 · https://www.portafolio.co/economia/la-moe-registra-mas-de-2-299-publicaciones-violentas-en-redes-y-un-ataque-armado-durante-la-manana-de-elecciones-496634
- MOE financiación presidencia 2026: https://moe.org.co/wp-content/uploads/2026/06/Cuarto_informe_financiacion_presidencia_2026_.pdf
- IDEA: https://www.idea.int/publications/catalogue/html/desinformacion-electoral-en-colombia
- UE MOE Colombia 2026: https://www.eeas.europa.eu/sites/default/files/2026/documents/Informe%20final%20EU%20EOM%20Colombia%202026%20ES.pdf
- FUNES: https://www.open-contracting.org/2020/09/10/funes-the-corruption-detecting-algorithm-that-never-forgets/
- Datasets de tuits: https://zenodo.org/records/5699123 · https://data.mendeley.com/datasets/kftxhnvjgz/1
