# 01 — Benchmark internacional de inteligencia política y electoral

**Objetivo:** extraer funciones, fuentes de datos y patrones UX de las herramientas líderes (EE. UU. principalmente + referentes latinoamericanos) para diseñar un dashboard de inteligencia política para las elecciones territoriales de Colombia del **31 de octubre de 2027**, empezando por **Antioquia** (gobernación, asamblea, 125 alcaldías, concejos, JAL).

**Fecha de corte de la investigación:** noviembre 2026. Las afirmaciones de producto provienen mayoritariamente de páginas de los proveedores; se marcan como tales cuando no hay verificación independiente.

---

## 0. Advertencia estructural: qué NO se puede copiar de EE. UU.

| Diferencia | EE. UU. | Colombia | Implicación de diseño |
|---|---|---|---|
| Unidad de análisis | Votante individual (voter file con historial de participación por persona, registro partidista) | **Mesa / puesto de votación**. El voto es secreto y no hay registro partidista público ni historial individual de participación | Todos los "scores" (turnout, persuasión) se modelan a nivel **mesa/puesto/comuna/municipio**, no persona |
| Datos personales | Voter file legalmente comercializable | **Ley 1581 de 2012 (habeas data)**; el censo electoral no se vende | Nada de perfiles individuales de ciudadanos. Perfiles solo de **actores públicos** (candidatos, funcionarios, contratistas, financiadores reportados) |
| Financiación | FEC/OpenSecrets: datos masivos, descargables | **Cuentas Claras (CNE)**: reporte obligatorio (Res. 4737/2023), pero la descarga masiva ha sido limitada según MOE/Transparencia | Hay que construir scraping + normalización propia |
| Contratación | USASpending | **SECOP I/II en datos.gov.co** (abierto, API Socrata) | Es la fuente más rica para grafos dinero-poder |

Conclusión: de los proveedores de *voter file* (Catalist, TargetSmart, L2, i360, Data Trust) copiamos **la arquitectura** (base unificada, matching, modelos, mapa + conteos), no el dato individual. De las herramientas de investigación (Aleph, Maltego, i2, Linkurious, Palantir) copiamos casi todo.

---

## 1. Fichas por herramienta

### 1.1 Datos de votantes y analítica de campaña (EE. UU.)

#### Catalist (progresista)
- **Problema:** una base nacional única y deduplicada de votantes para todo el ecosistema progresista, para que cada campaña no reconstruya su archivo.
- **Funciones clave:** voter file nacional (~184 M registros de votantes + ~81 M no registrados según su presentación 2021); matching de datos de clientes contra la base; modelos predictivos; **Catalist Q** (consulta y construcción de universos); informes "Voter File Intelligence Report" (nuevos registros, inactivos, depurados por estado); visualizaciones de registro y voto anticipado; permisos modulares por cliente; el dato de contacto de los socios retroalimenta la base.
- **Fuentes:** registros oficiales de los 50 estados + DC, datos comerciales, Censo, encuestas, respuestas de campañas socias.
- **UX:** constructor de consultas por filtros → conteo en vivo → exportar universo; dashboards de tendencia por estado.
- **Copiar:** (a) **una base canónica de actores y territorios** con IDs estables que alimenta todo; (b) "Intelligence Report" periódico automático (p. ej., "cambios en el censo electoral por municipio", "nuevas inscripciones de cédulas" — la trashumancia es el análogo colombiano); (c) bucle de retroalimentación: lo que el equipo de campo reporta enriquece la base.
- Fuentes: https://catalist.us/data/ · https://catalist.us/data-visualizations-reporting/ · https://www.parkindymedia.org/wp-content/uploads/2021/06/Catalist-Presentation.pdf · https://projectvici.substack.com/p/catalist

#### TargetSmart (progresista)
- **Problema:** voter file comercial actualizado frecuentemente, con modelos listos.
- **Funciones:** actualización ≥5 veces/año por estado; historial de voto, voto anticipado/ausente (solicitado y devuelto en tiempo real); cambios de distritos; modelos de partidismo, participación y apoyo por tema; hasta ~300 columnas; API para desarrolladores; **SmartVAN** (TargetSmart + NGP VAN).
- **UX:** el dato vive dentro de la herramienta operativa (VAN), no en un portal aparte.
- **Copiar:** **modelos por tema** (apoyo estimado a seguridad, movilidad, minería, etc.) a nivel territorial; **versionado de distritos/divisiones** (cambios de puestos de votación entre 2019, 2023 y 2027 — imprescindible para comparar series); exponer API desde el día 1.
- Fuentes: https://targetsmart.com/data/voter-file/ · https://docs.targetsmart.com/my_tsmart/data-products.html · https://www.ngpvan.com/smartvan/ · https://move-coop.github.io/parsons/latest/targetsmart_api.html

#### L2 (no partidista)
- **Problema:** voter file + datos de consumo vendido a ambos lados, a medios y academia.
- **Funciones:** ~700 campos (contacto, demografía, consumo, donantes, temas modelados); **VoterMapping** (conteos por distrito/estado/país con miles de categorías); **DataMapping** (web, geoespacial: dibujar polígonos, *turf cutting*, exportar listas); integraciones LiveRamp, FreeWheel, Nexxen (VoterMatch, 2026); alianza con CBS News.
- **UX:** **mapa como interfaz principal de consulta**: filtros a la izquierda, mapa en el centro, contador de resultados que se actualiza al filtrar o al dibujar un polígono.
- **Copiar:** **"dibujar un polígono → ver agregados"** (votos, participación, contratos, población DANE dentro del polígono). Es el patrón de mayor valor para equipos territoriales en Antioquia (veredas, comunas, corredores viales).
- Fuentes: https://campaignsandelections.com/campaigntech/a-guide-to-data-mapping · https://guides.nyu.edu/l2political · https://grapeseedmedia.com/adtech-guide/l2-review-guide/ · https://www.exchangewire.com/blog/2026/06/18/nexxen-l2-data-introduce-precision-targeting-with-votermatch/

#### NGP VAN / EveryAction (progresista; hoy bajo Bonterra/Apax)
- **Problema:** sistema operativo de la campaña: votantes, voluntarios, donantes, contacto puerta a puerta.
- **Funciones:** VAN/VoteBuilder (listas, búsquedas guardadas, reportes); **Turf Cutter** (segmentar hogares por geografía; auto-cutter mejorado en 2026 con ajuste manual final); **MiniVAN** (app móvil de canvass offline, rutas optimizadas, MiniVAN Manager con monitoreo en tiempo real); EveryAction (CRM de donantes/ONG). Apax compró EveryAction en 2021 y lo fusionó en Bonterra; NGP VAN opera como marca propia.
- **UX:** mapa con turfs coloreados por asignación; tablero de progreso en tiempo real (puertas tocadas / meta); scripts de encuesta en el móvil.
- **Copiar:** **tablero de progreso territorial en tiempo real** (cobertura por puesto de votación vs. meta) y el concepto de **"turf"** = unidad operativa asignable a un líder. Para 2027 la versión colombiana es "estructura": líder → puesto → mesas → testigos electorales.
- Fuentes: https://www.ngpvan.com/wp-content/uploads/2024/10/Turf-Cutting-OBP.pdf · https://www.ngpvan.com/resources/newsroom/improved-turf-auto-cutter/ · https://www.ngpvan.com/wp-content/uploads/The-Official-MiniVANual.pdf · https://en.wikipedia.org/wiki/NGP_VAN · https://bonterratech.com/blog/everyaction

#### i360 (conservador, red Koch)
- **Problema:** equivalente republicano a Catalist + VAN, con fuerte componente de datos de consumo.
- **Funciones:** voter + consumer file; modelos nacionales listos con scores 0–100 combinables con demografía e historial ("cross-modeling" para nichos); modelos a medida con reporte de validación; apps Walk / Call / Text; i360 Walk con rutas óptimas y modo offline.
- **UX:** sliders de score 0–100 combinados con filtros; ficha de hogar en el móvil.
- **Copiar:** **scores 0–100 combinables** con reporte de validación (backtest). En nuestro caso: "índice de fortaleza del candidato X por puesto" o "riesgo de abstención por mesa", siempre mostrando error histórico.
- Fuentes: https://us.fitgap.com/products/040309/i360 · https://apps.apple.com/us/app/id866124930 · https://www.softwareadvice.com/political-campaign/i360-profile/ · https://minnlawyer.com/2016/12/05/did-koch-brothers-funded-data-platform-swing-election-outcome/

#### Data Trust (conservador, RNC)
- **Problema:** custodiar el dato del partido fuera del comité (para que persista entre ciclos) e intercambiarlo con aliados.
- **Funciones:** intercambio exclusivo de listas con el RNC (el RNC entrega datos, recibe datos enriquecidos); acuerdos de intercambio con i360 (2014); paneles de encuesta vinculados al voter file; dice haber apoyado >5.000 campañas en 2024. La filtración de 2017 (UpGuard, ~198 M registros) es la lección de seguridad.
- **Copiar:** **persistencia entre ciclos** (el conocimiento de 2019/2023 no se pierde en 2027) y **gobierno de datos**: roles, auditoría, cifrado. La filtración RNC es el anti-ejemplo obligatorio.
- Fuentes: https://www.fec.gov/files/legal/murs/6888/16044391696.pdf · https://www.washingtonexaminer.com/politics/1079121/how-republican-candidates-are-catching-up-with-democrats-on-data/ · https://www.upguard.com/breaches/the-rnc-files

#### Civis Analytics (progresista / comercial)
- **Problema:** saber qué mensaje **persuade** (no cuál gusta) antes de gastar en medios.
- **Funciones:** **Creative Focus**: pruebas de mensaje con ensayos controlados aleatorizados vía encuesta online a miles de personas; mide efecto causal por segmento (género, partido...); la campaña Biden 2020 probó ~3.300 anuncios; plataforma de ciencia de datos (notebooks, modelos).
- **UX:** ranking de mensajes con intervalo de confianza por segmento; "popularidad ≠ persuasión" como principio.
- **Copiar:** **módulo de pruebas de mensaje con grupo de control** (aunque sea con paneles pequeños vía WhatsApp/encuestadoras locales) y mostrar efecto con IC, no solo % de agrado.
- Fuentes: https://civisanalytics.com/creative-focus · https://civisanalytics.com/blog/persuasion-is-the-most-important-part-of-messaging-heres-the-right-way-to-test-for-it · https://medium.com/civis-analytics/with-message-testing-popularity-does-not-equal-persuasiveness-2da200ecc3a8

#### BlueLabs (progresista, ex-equipo analítico Obama 2012)
- **Problema:** modelado de persuasión y optimización de medios.
- **Funciones:** scores de persuasión individuales (objetivos fuertes vs. a evitar); priorización de hogares para correo; asignación de compra de TV según hábitos de audiencia de persuadibles; diseño experimental; analítica de influenciadores. Caso reportado: programa de persuasión ~7× más eficiente en Virginia 2013 (dato propio).
- **Copiar:** el concepto **"uplift" territorial**: no dónde estoy fuerte, sino **dónde un peso extra cambia más votos** (puestos competitivos + participación elástica).
- Fuentes: https://www.slideshare.net/slideshow/aapc-deck-intro-to-modeling-draft-6614/35754127 · https://venturebeat.com/technology/obama-data-analysis-vets-reunite-in-bluelabs-to-help-nonprofits-campaigns · https://simplify.jobs/c/BlueLabs-Analytics

#### Hawkfish (Bloomberg, 2019–2020)
- **Problema:** datos y digital para demócratas con talento de Silicon Valley.
- **Funciones relevantes:** **modelado de escenarios de conteo**: advirtió el "red mirage" (Trump 408 votos electorales con 15 % del voto por correo contado → Biden 334 con 75 %). Compró bases por ~USD 100 M. Resultado comercial pobre; sin actividad pública relevante encontrada después de 2020.
- **Copiar:** **simulador de noche electoral**: proyectar el resultado final según el orden de llegada de boletines (en Colombia los preconteos llegan primero de zonas urbanas; Medellín reporta antes que municipios lejanos). Útil para no cantar victoria/derrota con el boletín 5.
- Fuentes: https://www.axios.com/2020/09/01/bloomberg-group-trump-election-night-scenarios · https://www.cnbc.com/2020/05/13/2020-campaign-mike-bloomberg-firm-hawkfish-struggles-to-sign-clients.html · https://nationalreview.com/news/the-failure-of-mike-bloombergs-data-driven-approach/amp

### 1.2 Asuntos públicos, legislativo y dinero en política

#### Quorum
- **Problema:** seguimiento legislativo + CRM de relaciones con funcionarios en una sola plataforma.
- **Funciones:** seguimiento de proyectos de ley (federal, 50 estados, local, UE) con alertas; **mapeo de relaciones**, perfiles centralizados de stakeholders y base de funcionarios; registro de interacciones; grassroots y PAC; roles y auditoría.
- **UX:** ficha de funcionario con pestañas (bio, votos, declaraciones, interacciones de mi equipo); **"quién conoce a quién" dentro de mi organización**.
- **Copiar:** **CRM de actores con historial de interacciones del equipo** (quién habló con el concejal X, cuándo, qué se acordó) unido a la ficha pública del actor.
- Fuentes: https://www.quorum.us/about/all-in-one-public-affairs-platform/ · https://www.g2.com/products/quorum-us-quorum/reviews · https://us.fitgap.com/search/public-affairs-and-advocacy-software/enterprise

#### FiscalNote / PolicyNote
- **Problema:** anticipar resultados legislativos y regulatorios.
- **Funciones:** **Bill Forecasts** (probabilidad de llegar a plenaria y aprobarse por cámara; modelos calibrados por estado y cámara con texto, patrocinadores, comisiones, votaciones, demografía); alertas con IA; detección de proyectos sustancialmente similares; comparación de versiones; *social listening* para señales tempranas (2025).
- **UX:** probabilidad como barra/porcentaje junto a cada ítem; diff de versiones lado a lado.
- **Copiar:** **probabilidad explícita junto a cada predicción** (p. ej., aval partidista, coalición, que un candidato renuncie) y **comparador de programas de gobierno** (diff entre programa 2023 y 2027 del mismo aspirante; similitud entre programas).
- Fuentes: https://fiscalnote.com/blog/bill-forecasts-policynote-feature · https://www.businesswire.com/news/home/20250612678578/en/FiscalNote-Accelerates-AI-Innovation-with-New-Enhancements-to-PolicyNote-for-Legislative-Forecasting-Alerts-and-Bill-Discovery

#### Ballotpedia
- **Problema:** enciclopedia neutral de candidatos, cargos y elecciones a todos los niveles.
- **Funciones:** **Sample Ballot Lookup** (dirección → geocodificación → todas las contiendas que verá ese votante); **Candidate Connection** (encuesta estandarizada respondida por los candidatos); resultados históricos; API usada por terceros (p. ej., Secretaría de Estado de Arizona); validación de exactitud contra boletas oficiales.
- **UX:** ficha de candidato con caja lateral estructurada (partido, cargo, elecciones previas con resultados) + secciones narrativas con fuente.
- **Copiar:** (a) **"dirección o puesto → mis contiendas"** (en 2027 un votante de Rionegro ve gobernación, asamblea, alcaldía, concejo, JAL); (b) **cuestionario estándar a candidatos** comparable; (c) **cada dato con cita**.
- Fuentes: https://developer.ballotpedia.org/geographic-apis/practical-guide · https://ballotpedia.org/Sample_Ballot_Frequently_Asked_Questions · https://ballotpedia.org/Ballotpedia:Partnerships

#### OpenSecrets (CRP)
- **Problema:** seguir el dinero en política federal.
- **Funciones:** contribuciones por candidato/industria/donante; lobby; gastos externos; **finanzas personales** de congresistas; **Revolving Door** (personas que pasan del gobierno al lobby y viceversa, buscable por persona, comisión, firma); datos masivos (30+ años, uso no comercial). La API dejó de aceptar registros (abril 2025, según Bellingcat).
- **UX:** "top contribuyentes por industria" en barras; perfil de persona con línea de cargos público/privado.
- **Copiar:** (a) **clasificación de financiadores por sector económico** (cruce Cuentas Claras × RUES/CIIU); (b) **"puerta giratoria" colombiana**: SIGEP (cargos públicos) × SECOP (contratistas) × Cuentas Claras (aportantes). Lección: no depender de una API de terceros; tener ingesta propia.
- Fuentes: https://bellingcat.gitbook.io/toolkit/more/all-tools/opensecrets · https://grantstation.com/public-resources/pathfinder/opensecretsorg-bulk-data · https://oreilly.com/library/view/open-government/9781449381936/ch21.html

#### LegiStorm
- **Problema:** saber quién trabaja para quién en el Congreso y quién paga sus viajes.
- **Funciones:** base de salarios del personal (desde 2006); ~59.400 viajes financiados por privados desde 2000 (destino, propósito, costos, pagador); Pro: seguimiento diario de cambios de cargo del staff, redes sociales del staff, personas asociadas a una organización, quién viajó pagado por una organización.
- **Copiar:** **seguimiento de los equipos detrás de los políticos** (jefes de gabinete, secretarios de despacho, asesores de UTL). En Antioquia el poder real se mueve por secretarios y gerentes de entes descentralizados (EPM, IDEA, Savia Salud…). **Alertas de cambio de cargo**.
- Fuentes: https://www.legistorm.com/trip/about.html · https://www.annenbergclassroom.org/resource/legistorm/ · https://library.lafayette.edu/legistorm-offers-detailed-congressional-information/

### 1.3 Escucha social y desinformación

#### Graphika
- **Problema:** detectar comunidades online, comportamiento coordinado y cómo se propagan narrativas.
- **Funciones:** grafos dirigidos de millones de cuentas + **detección de comunidades**; seguimiento de narrativas en el tiempo (aceleración, comunidades que las impulsan); plataforma ATLAS; feeds de inteligencia por sector; reportes con **puntaje de confianza**, citas y acciones recomendadas.
- **UX:** **mapa de red coloreado por comunidad** (layout de fuerza, nodos = cuentas, clusters etiquetados: "uribismo Antioquia", "petrismo", "medios regionales"...); curva temporal de narrativa con anotaciones de punto de inflexión.
- **Copiar:** **mapa de comunidades digitales por candidato** y **detector de coordinación** (cuentas nuevas, publicación sincronizada, mismo texto). Puntaje de confianza en cada hallazgo.
- Fuentes: https://www.graphika.com/platform · https://graphika.com/how-it-works · https://graphika.com/use-cases/audience-and-influence-mapping · https://graphika.com/posts/tracking-narrative-spread-at-scale-uncovering-china-s-online-influence-strategy-with-graphika-s-monitoring-dashboard

#### Meltwater / Brandwatch / Talkwalker
- **Problema:** monitoreo de medios y redes, sentimiento, crisis.
- **Funciones comunes:** búsqueda booleana; sentimiento y emociones; *share of voice*; detección de influenciadores; alertas por volumen/pico; dashboards preconstruidos.
  - **Meltwater:** fuerte en medios tradicionales + social en una vista; base de periodistas; influenciadores (Klear).
  - **Brandwatch:** profundidad histórica, foros, IA (Iris), "crisis command center", seis emociones.
  - **Talkwalker** (ahora en Hootsuite): análisis visual (logos en imágenes/video), 30 redes y 150 M+ sitios, multilingüe, módulo de gestión de crisis con alertas de escalamiento.
- **UX:** línea de volumen con picos clicables → muestra de menciones; nube/treemap de temas; tabla de influenciadores con alcance.
- **Copiar:** **alerta de anomalía de volumen** (pico 3σ sobre la media móvil) con el "por qué" (top posts, top cuentas); **share of voice entre candidatos** por semana; ficha de periodistas/medios regionales (Teleantioquia, El Colombiano, emisoras municipales). Advertencia: el sentimiento automático en español colombiano es poco fiable (Talkwalker recibe críticas por corrección manual) → permitir corrección humana.
- Fuentes: https://www.meltwater.com/capabilities/social-listening · https://www.talkwalker.com/lp/products/crisis-management · https://syncly.app/blog/brandwatch-vs-meltwater-vs-talkwalker · https://www.5wpr.com/new/crisis-social-listening-tools/

### 1.4 Análisis de vínculos e investigación (referencias)

#### Palantir Gotham (referencia de análisis de vínculos)
- **Problema:** integrar fuentes heterogéneas sobre una **ontología** y analizarlas en vistas coordinadas.
- **Funciones:** ontología (tipos de objeto, propiedades, tipos de vínculo, acciones); **Graph** (análisis de red, explorar y crear vínculos); **Map** (geobúsqueda, capas, heatmaps de densidad, objetos geolocalizados); **Timeline / Timewheel / Histogram**; Object Explorer (filtrar → enviar subconjunto a Graph o Map).
- **UX:** **vistas enlazadas**: seleccionar en el grafo resalta en mapa y línea de tiempo; "enviar a…" entre vistas; *brushing* temporal que filtra el grafo.
- **Copiar:** **ontología explícita** (Persona, Organización, Partido, Cargo, Contrato, Aporte, Elección, Territorio, Noticia) y **vistas coordinadas grafo + mapa + timeline** con un único estado de selección. Es la columna vertebral del producto.
- Fuentes: https://s3.documentcloud.org/documents/810526/1035-palantir-product-description-gotham.pdf · https://nsarchive.gwu.edu/sites/default/files/documents/3891748/Palantir-The-Palantir-Platform-The-Platform-for.pdf · https://goldingresearch.substack.com/p/inside-palantir-gotham

#### Maltego
- **Problema:** OSINT: expandir un grafo a partir de una semilla consultando fuentes.
- **Funciones:** **Transforms** (clic derecho sobre entidad → consulta fuentes → añade entidades y vínculos); SDK para transforms propios; hasta ~10.000 entidades por grafo; Maltego One (navegador, casos, colaboración); exportar PDF; grafos cifrados.
- **UX:** clic derecho → menú de "expansiones" contextuales según el tipo de entidad.
- **Copiar:** **"expandir" contextual**: sobre un contratista → "ver contratos SECOP", "ver aportes a campañas", "ver socios RUES"; sobre un candidato → "ver financiadores", "ver cargos SIGEP", "ver noticias". Cada expansión = una consulta a una fuente.
- Fuentes: https://academy.maltego.com/gtm-enablement-guide · https://thecybersecguru.com/tutorials/mastering-maltego/

#### i2 Analyst's Notebook (IBM → N. Harris)
- **Problema:** análisis de vínculos y temporal para inteligencia policial.
- **Funciones:** gráficos de asociación, de red de alto volumen y de **flujo de mercancías/dinero**; **gráficos de línea de tiempo** (entidades con fecha como eventos, sin fecha como "theme lines"); búsqueda de caminos entre dos entidades; Visual Search; Chart Reader gratuito y **versiones redactadas** según nivel de acceso.
- **UX:** **timeline con carriles ("theme lines") por actor**, eventos como marcos sobre el carril, vínculos entre carriles = transacciones/encuentros.
- **Copiar:** el **timeline de carriles por actor** (ver §3.2) y **"camino más corto entre A y B"** (¿cómo se conecta el contratista X con el candidato Y?). Exportar versión redactada para compartir con periodistas/aliados.
- Fuentes: https://i2group.com/i2-analysts-notebook · https://docs.i2group.com/ibase/10.0.1/creating_timeline_charts.html · https://docs.i2group.com/anb/10.1.0

#### OCCRP Aleph
- **Problema:** buscar y cruzar millones de documentos y registros (empresas, filtraciones, sanciones) para periodismo anticorrupción.
- **Funciones:** modelo de datos **FollowTheMoney (FtM)** (Person, Company, Ownership, Directorship, Payment, Contract…); **cross-referencing** (subir lista de, p. ej., políticos y cruzarla contra todas las colecciones); network diagrams y timelines; búsqueda full-text con facetas; colecciones con permisos. Código abierto (FtM es librería Python).
- **UX:** búsqueda tipo Google con facetas (país, tipo de entidad, colección); resultados de cruce como lista con "score de coincidencia" que el analista confirma/descarta.
- **Copiar:** **adoptar FtM tal cual como esquema** (ahorra meses de diseño de ontología y permite intercambiar datos con OCCRP/periodistas) y **cruce masivo con revisión humana de coincidencias** (nombres colombianos homónimos son el problema nº 1; la cédula/NIT es la llave cuando existe).
- Fuentes: https://docs.aleph.occrp.org/about · https://docs.aleph.occrp.org/users/getting-started/key-terms · https://docs.aleph.occrp.org/developers/followthemoney/ · https://gijn.org/resource/using-aleph/

#### Linkurious Enterprise
- **Problema:** visualización e investigación sobre bases de grafos (Neo4j, Neptune, Memgraph) para fraude/AML.
- **Funciones:** explorador visual; agrupación de nodos y aristas, tamaño dinámico de nodos; **Watchtower/Alerts**: consultas Cypher de patrones que generan **casos** (asignar, estado, comentarios, permisos, deduplicación de alertas en un caso); comentarios y etiquetas en vistas; exportar imágenes anotadas.
- **UX:** bandeja de alertas → caso → grafo con el patrón resaltado → guardar estado del grafo.
- **Copiar:** **alertas de patrón como consultas guardadas** (ver §2) que crean casos revisables: "contratista que aportó a la campaña del alcalde y recibió contrato directo <12 meses", "misma dirección para 3+ proponentes", "funcionario cuyo familiar es contratista".
- Fuentes: https://linkurious.com/linkurious-enterprise-overview · https://linkurious.com/linkurious-enterprise-watchtower · https://linkurious.com/blog/linkurious-v1-4-alert-dashboard-with-cypher-for-pattern-detection/ · https://docs.aws.amazon.com/neptune/latest/userguide/visualization-Linkurious.html

### 1.5 Referentes colombianos / latinoamericanos

#### Monitor Ciudadano de la Corrupción (Transparencia por Colombia)
- **Problema:** sistematizar hechos de corrupción reportados en prensa.
- **Funciones:** base abierta y descargable de hechos (967 hechos en 2.026 notas, 2016–2020; 1.243 hechos en la base abierta en 2024); ficha por hecho (tipo, sector, entidad, actores, monto); **mapas interactivos por departamento**; secciones "elecciones y contratos" y tableros de financiación (Cuentas Claras × SECOP); informes "Elecciones y Contratos 2025": 29,8 % de financiadores al Senado y 35,6 % a Cámara (2018–2022) contrataron con el Estado.
- **Copiar:** su **taxonomía de hechos** (tipo de corrupción, sector, rama) y su **metodología de cruce financiador→contratista**, como capa precargada de Antioquia.
- Fuentes: https://transparenciacolombia.org.co/wp-content/uploads/ficha-metodologica.pdf · https://transparenciacolombia.org.co/wp-content/uploads/2024/06/Radiografia-Corrupcion-VF-VF.pdf · https://transparenciacolombia.org.co/wp-content/uploads/2025/12/Elecciones-y-Contratos-2025.pdf · https://transparenciacolombia.org.co/wp-content/uploads/2023/09/Explicacion-de-tableros.pdf

#### Congreso Visible (Universidad de los Andes)
- **Problema:** seguimiento del Congreso desde 1998.
- **Funciones:** perfiles de congresistas, proyectos de ley, **votaciones nominales**, perfiles/financiación/programas de candidatos en campaña; app "Keep Up" para filtrar candidatos al Senado por posturas (2022); scrollytelling de patrones de votación.
- **Copiar:** **"filtra candidatos por tus posturas"** (matching por cuestionario) y **patrones de votación** (para diputados de la Asamblea y concejales de Medellín; habría que digitalizar actas).
- Fuentes: https://congresovisible.uniandes.edu.co · https://cienciassociales.uniandes.edu.co/tematica/congreso-visible · https://www.elheraldo.co/politica/2022/03/06/lanzan-herramienta-para-decantar-voto-al-senado-892450/ · https://kujane.minciencias.gov.co/Record/UNIANDES2_47f26217df8c350220278e719b6f7648/Description

#### MOE — Misión de Observación Electoral
- **Problema:** riesgo electoral por fraude y violencia.
- **Funciones:** **Mapas y Factores de Riesgo Electoral** por municipio (indicadores: atipicidades de participación, votos nulos/no marcados, variaciones del censo/inscripción de cédulas, presencia de grupos armados, violencia contra líderes); niveles medio/alto/extremo (2026: 170 municipios, 81 extremo, luego 185); mapas por ciudad (Medellín 2023); observación de financiación; recomendaciones para 2027 (julio 2026).
- **UX:** choropleth municipal con 3–4 niveles de riesgo y capas de factores separadas (fraude vs. violencia) que se combinan.
- **Copiar:** **capa de riesgo MOE como capa base del mapa** y su **indicador de atipicidad de participación** reproducido a nivel puesto/mesa. Ver Medellín 2023 como plantilla de granularidad.
- Fuentes: https://moe.org.co/wp-content/uploads/2026/02/Mapa-de-riesgo-electoral-2026-Resumen-ejecutivo-MOE-1.pdf · https://www.moe.org.co/wp-content/uploads/2023/11/Medellin-MRE-Elecciones-Autoridades-Locales-2023-version-web.pdf · https://www.eluniversal.com.co/colombia/2026/07/04/moe-presenta-recomendaciones-para-las-elecciones-regionales-de-2027-tras-balance/ · https://moe.org.co/wp-content/uploads/2018/11/Democracias-Empe%C3%B1adas_Digital-1.pdf

#### Datasketch
- **Problema:** visualización y datos abiertos para redacciones y ONG latinoamericanas.
- **Funciones:** plataformas de visualización (Observatorio de Memoria y Conflicto del CNMH), herramientas sin código para periodistas, proyectos como "La Letra Menuda de la Contratación" (riesgo en compras públicas), líderes sociales asesinados.
- **Copiar:** **indicadores de riesgo en contratación** (oferente único, contratación directa, adiciones, plazos cortos) y su enfoque de **visualizaciones embebibles** para aliados/medios.
- Fuentes: https://www.storybench.org/how-colombias-datasketch-wants-to-make-data-visualization-easier-for-latin-american-newsrooms/ · https://caf.com/en/currently/news/using-big-data-to-improve-public-management · https://www.datasketch.co

#### La Silla Vacía — "Quién es quién"
- **Problema:** directorio de poder en Colombia.
- **Funciones:** ~400+ perfiles de "poderosos" con trayectoria y contactos políticos; **conexiones graficables por perfil** (formato inspirado en redes sociales); mapas interactivos de relaciones; versiones regionales (Silla Paisa / Santandereana); sección Congreso 2022–2026. Crítica propia: sesgo bogotano/masculino.
- **UX:** perfil + "relacionados con" tipados (aliado, familiar, padrino político, contradictor).
- **Copiar:** **tipología de relaciones políticas colombianas** (padrino, heredero, cuota, aliado, rival, familiar) — más rica que "conectado con". Y corregir su sesgo: cobertura sistemática de los 125 municipios de Antioquia.
- Fuentes: https://www.lasillavacia.com/quien-es-quien/ · https://en.wikipedia.org/wiki/La_Silla_Vac%C3%ADa · https://lasillavacia.com/la-silla-vacia/quienes-somos/

#### Cuestión Pública
- **Problema:** periodismo de investigación y datos independiente (desde 2018).
- **Funciones:** **Proyecto Odín**: una de las bases más grandes del periodismo colombiano (perfiles políticos y gubernamentales unificando dos bases estructuradas) + herramienta con IA que genera contexto sobre esos perfiles para noticias de actualidad.
- **Copiar:** **"contexto automático"**: cuando un actor aparece en una noticia, el sistema adjunta su ficha (cargos, financiadores, contratos, investigaciones) — generado con LLM sobre datos estructurados citados, no sobre texto libre.
- Fuentes: https://ijnet.org/es/story/proyecto-od%C3%ADn-c%C3%B3mo-un-medio-cre%C3%B3-su-propio-modelo-de-ia-para-generar-contenido-de-actualidad · https://ijnet.org/en/node/281 · https://cuestionpublica.com

### 1.6 Fuentes de datos colombianas a conectar (mapa de equivalencias)

| Equivalente EE. UU. | Fuente colombiana | Nivel |
|---|---|---|
| Voter file / resultados | Registraduría: resultados por mesa (E-14/E-24), preconteo/escrutinio, censo electoral por puesto, divipole | Mesa/puesto |
| FEC / OpenSecrets | **Cuentas Claras** (CNE) — ingresos, gastos, aportantes | Campaña |
| USASpending | **SECOP I / SECOP II** en datos.gov.co (API Socrata) | Contrato |
| LegiStorm (staff) | **SIGEP** (hojas de vida y cargos públicos), plantas de personal | Persona |
| OpenCorporates | **RUES** (Cámaras de Comercio) — razón social, representantes, CIIU | Empresa |
| Sanciones | Procuraduría (SIRI), Contraloría (responsables fiscales), Policía | Persona |
| Census | **DANE** CNPV 2018 + proyecciones, NBI, IPM por municipio/sector | Territorio |
| Riesgo | MOE mapas de riesgo; Defensoría (alertas tempranas) | Municipio |

Fuentes: https://transparenciacolombia.org.co/wp-content/uploads/2023/09/Explicacion-de-tableros.pdf · https://moe.org.co/wp-content/uploads/2023/09/PDF-Informe-Marlon-25-sept.pdf · https://www.asuntoslegales.com.co/consumidor/reglas-del-juego-para-la-rendicion-de-cuentas-en-campanas-de-candidatos-regionales-3688566

---

## 2. Matriz de funcionalidades

Leyenda: ● fuerte · ◐ parcial · — no aplica

| Funcionalidad | Catalist | TargetSmart | L2 | NGP VAN | i360 | Data Trust | Civis | BlueLabs | Hawkfish | Quorum | FiscalNote | Ballotpedia | OpenSecrets | LegiStorm | Graphika | Meltwater/BW/TW | Palantir | Maltego | i2 | Aleph | Linkurious | Monitor Ciud. | Congreso Vis. | MOE | Datasketch | Silla "QeQ" | Cuestión Púb. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Base canónica de entidades / matching | ● | ● | ● | ◐ | ● | ● | ◐ | ◐ | ◐ | ◐ | ◐ | ● | ● | ● | — | — | ● | ◐ | ◐ | ● | ◐ | ◐ | ◐ | — | — | ◐ | ● |
| Modelos predictivos / scores | ● | ● | ◐ | ◐ | ● | ◐ | ● | ● | ● | — | ● | — | — | — | ◐ | ◐ | ◐ | — | — | — | — | — | — | ◐ | — | — | — |
| Mapa como interfaz de consulta | ◐ | ◐ | ● | ● | ● | — | — | — | — | — | — | ◐ | — | — | — | — | ● | — | — | — | — | ● | — | ● | ● | — | — |
| Polígono / turf → agregados | — | — | ● | ● | ● | — | — | — | — | — | — | — | — | — | — | — | ● | — | — | — | — | — | — | — | — | — | — |
| Operación de campo en tiempo real | — | — | — | ● | ● | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Simulador de escenarios | — | — | — | — | — | — | ◐ | ◐ | ● | — | ● | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Pruebas de mensaje causales | — | — | — | — | — | — | ● | ● | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Perfil de actor público | — | — | — | — | — | — | — | — | — | ● | ● | ● | ● | ● | — | ◐ | ● | ◐ | ◐ | ● | ◐ | ◐ | ● | — | — | ● | ● |
| Grafo de relaciones | — | — | — | — | — | — | — | — | — | ◐ | ◐ | — | ◐ | ◐ | ● | ◐ | ● | ● | ● | ● | ● | — | — | — | — | ● | ◐ |
| Timeline de carrera / eventos | — | — | — | — | — | — | — | — | — | ◐ | ◐ | ● | ◐ | ● | ● | ◐ | ● | ◐ | ● | ● | ◐ | ◐ | ◐ | — | ◐ | ◐ | ◐ |
| Flujo de dinero (aportes/contratos) | — | — | — | ◐ | — | — | — | — | — | ◐ | — | — | ● | ● | — | — | ● | ◐ | ● | ● | ● | ● | ◐ | ◐ | ● | — | ◐ |
| Alertas de patrón / casos | ◐ | — | — | — | — | — | — | — | — | ● | ● | — | — | ● | ● | ● | ● | — | — | ◐ | ● | — | — | — | — | — | — |
| Escucha social / narrativas | — | — | — | — | ◐ | — | — | ◐ | ◐ | — | ● | — | — | — | ● | ● | — | ◐ | — | — | — | — | — | ◐ | — | — | — |
| Riesgo electoral territorial | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | ◐ | — | ● | ◐ | — | — |
| Cita de fuente por dato | ◐ | ◐ | ◐ | — | — | — | — | — | — | ◐ | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ◐ | ● | ● | ● | ● | ● | ● |
| Permisos / auditoría / redacción | ● | ● | ◐ | ● | ● | ● | ● | ◐ | — | ● | ● | — | — | ◐ | ● | ● | ● | ● | ● | ● | ● | — | — | — | — | — | — |
| API / datos abiertos | ◐ | ● | ◐ | ● | ◐ | ◐ | ● | — | — | ◐ | ● | ● | ◐ | — | — | ● | ● | ● | ◐ | ● | ● | ● | ◐ | ◐ | ● | — | — |

**Lectura:** nadie combina *territorio electoral* (L2/VAN/MOE) + *grafo de poder y dinero* (Aleph/i2/Linkurious) + *escenarios* (Hawkfish/538). Ese cruce es el hueco que ocupa el producto.

---

## 3. Top 15 funcionalidades a copiar (ordenadas por valor/esfuerzo)

Escala 1–5. Ratio = Valor / Esfuerzo.

| # | Funcionalidad | Inspiración | Valor | Esfuerzo | Ratio | Nota concreta para Antioquia 2027 |
|---|---|---|---|---|---|---|
| 1 | **Choropleth de resultados históricos con drill-down** depto → subregión → municipio → comuna/corregimiento → puesto | L2, MOE, Palantir Map | 5 | 2 | 2,5 | Cargar 2015, 2019, 2023 (locales) + 2022, 2026 (nacionales). 9 subregiones de Antioquia como nivel intermedio |
| 2 | **Ficha de actor con cada dato citado** (cargos, partido(s), elecciones, financiadores, contratos, sanciones, noticias) | Ballotpedia, OpenSecrets, Silla QeQ | 5 | 2 | 2,5 | Llave: cédula/NIT cuando exista; nombre normalizado + municipio si no |
| 3 | **Esquema FollowTheMoney** como ontología | Aleph | 4 | 1 | 4,0 | Adoptar sin modificar; añadir solo `Cargo político` y `Aval` como extensiones |
| 4 | **Cruce financiador → contratista** automático (Cuentas Claras × SECOP) | Monitor Ciudadano, MOE "Democracias Empeñadas" | 5 | 3 | 1,7 | Ventana: desde posesión (enero 2024) hasta hoy, para alcaldes/gobernador 2023 |
| 5 | **Comparativo entre elecciones con normalización de puestos** (crosswalk de puestos que cambian) | TargetSmart (cambios de distrito) | 5 | 3 | 1,7 | Sin esto ninguna serie temporal por puesto es confiable |
| 6 | **Expandir contextual** (clic derecho → traer contratos/aportes/socios/cargos) | Maltego | 4 | 2 | 2,0 | Cada expansión = una consulta parametrizada a SECOP/RUES/SIGEP/Cuentas Claras |
| 7 | **Camino más corto entre dos actores** | i2, Linkurious | 4 | 1 | 4,0 | Una consulta de grafo; mostrar el camino con tipo y fuente de cada vínculo |
| 8 | **Alertas de patrón guardadas → casos** | Linkurious Watchtower, LegiStorm | 4 | 2 | 2,0 | 5 patrones iniciales: aportante→contrato directo; proponentes con misma dirección/rep. legal; funcionario-familiar-contratista; cambio de partido; nuevo contrato a persona sancionada |
| 9 | **Indicador de atipicidad / riesgo por puesto** | MOE | 4 | 2 | 2,0 | Participación anómala vs. histórico, crecimiento del censo (inscripción de cédulas), nulos/no marcados |
| 10 | **Sankey de transferencia de votos 2023→2027 (estimada)** | rcvis, inferencia ecológica | 4 | 3 | 1,3 | Ver §4.4; siempre como estimación con intervalo |
| 11 | **Simulador de escenarios** (coaliciones, swing por subregión, participación) | FiveThirtyEight Swing-O-Matic, Cook Swingometer, Hawkfish | 5 | 4 | 1,25 | Gobernación es mayoría simple, una vuelta → coaliciones/declinaciones son el escenario clave |
| 12 | **Timeline de carrera con carriles** | i2, LegiStorm | 3 | 2 | 1,5 | Carriles: cargos públicos / partido / elecciones / contratos / investigaciones |
| 13 | **Polígono libre → agregados** | L2 DataMapping, VAN Turf Cutter | 3 | 2 | 1,5 | Suma votos, potencial electoral, población DANE, contratos ejecutados dentro |
| 14 | **Alerta de pico de conversación + share of voice** | Meltwater/Brandwatch/Talkwalker | 3 | 3 | 1,0 | Empezar con medios regionales (RSS) + X/Facebook públicos; corrección humana del sentimiento |
| 15 | **Mapa de comunidades digitales y coordinación** | Graphika | 3 | 4 | 0,75 | Fase 2; depende de acceso a APIs de redes (costoso y cambiante) |

**Descartado conscientemente (por ahora):** scores individuales de votantes (ilegal/inexistente en Colombia), operación de canvass móvil (existe software local y no es inteligencia), pruebas de mensaje causales (requiere panel; dejar como servicio externo), predicción tipo Bill Forecast para Asamblea (sin datos de votaciones digitalizados).

**Orden de construcción sugerido:** 3 → 1 → 5 → 2 → 7 → 6 → 4 → 8 → 9 → 12 → 13 → 10 → 11 → 14 → 15.

---

## 4. Patrones UX

### 4.1 Grafo de red de actores
Referencias: Silla QeQ, Graphika, Linkurious, Maltego, Palantir Graph.
- **Arranque con semilla, nunca el grafo completo.** Se abre desde una ficha (un actor) con vecinos a 1 salto; el usuario expande. Un grafo de 5.000 nodos al inicio es inútil (lección Maltego/Linkurious).
- **Codificación visual fija:**
  - Forma = tipo de entidad (círculo persona, cuadrado organización, hexágono partido, rombo contrato, triángulo entidad pública).
  - Color de nodo = partido/movimiento (paleta categórica limitada a ~8 + "otros"); gris para no-políticos.
  - Grosor de arista = monto (dinero) o número de interacciones; estilo de arista = tipo (sólida: formal/documentada — cargo, contrato, aporte; discontinua: reportada en prensa; punteada: inferida).
  - Tamaño de nodo = grado o monto total (seleccionable, como "dynamic node sizing" de Linkurious).
- **Tipología de relaciones colombiana** (de Silla QeQ): familiar, padrino/heredero político, cuota burocrática, aliado electoral, rival, socio comercial, financiador, contratista, co-investigado.
- **Agrupación:** colapsar "128 contratos con Gobernación" en una arista agregada con contador; expandir al clic (edge grouping).
- **Panel lateral** al seleccionar un nodo/arista: datos + **fuente con enlace** + fecha + nivel de confianza (documentado / prensa / inferido).
- **Filtros temporales:** slider de rango de fechas que filtra aristas (quién estaba conectado con quién en 2019 vs. 2024).
- **Herramientas:** camino más corto entre dos nodos; "vecinos comunes"; detección de comunidades (Louvain) coloreable como modo alterno; guardar vista como caso con comentarios; exportar PNG/PDF **redactado**.
- **Layout:** fuerza dirigida por defecto; layout jerárquico para estructuras de poder (gobernador → secretarios → gerentes de descentralizadas) y radial para ego-redes.

### 4.2 Timeline de carrera
Referencias: i2 timeline (theme lines), LegiStorm, OpenSecrets Revolving Door, Ballotpedia.
- **Eje X = tiempo (años); carriles horizontales por dimensión**, no una lista:
  1. Cargos públicos (barras con inicio–fin; color por nivel: nacional/departamental/municipal)
  2. Afiliación partidista (barra continua que cambia de color al cambiar de partido → los "saltos" son visibles a simple vista)
  3. Elecciones (marcadores: ganó ● / perdió ○, con votos y % en tooltip)
  4. Sector privado / contratos SECOP (barras o puntos con monto)
  5. Investigaciones/sanciones (marcadores rojos: apertura, fallo, archivo)
  6. Hitos de prensa (marcadores pequeños)
- **Modo comparativo:** apilar 2–5 actores (p. ej., todos los precandidatos a la Gobernación) con el mismo eje para ver trayectorias paralelas y cruces (estuvieron en el mismo gabinete, etc.); líneas verticales que unen eventos compartidos.
- **Bandas de periodos de gobierno** de fondo (2016–2019, 2020–2023, 2024–2027) para contexto.
- Clic en cualquier marcador → panel con la fuente.
- *Brushing*: seleccionar un rango en el timeline filtra el grafo y el mapa (vistas coordinadas tipo Palantir).

### 4.3 Grafo de flujo de contratos y dinero
Referencias: i2 commodity-flow chart, OpenSecrets, Monitor Ciudadano, Aleph Payments.
- **Dos vistas complementarias:**
  - **Sankey de dinero** de izquierda a derecha: *Aportantes (agrupados por sector CIIU) → Campaña → Candidato electo → Entidad que dirige → Contratistas (agrupados)*. La "vuelta" (aportante que reaparece como contratista) se resalta con una arista curva de color de alerta que regresa al lado izquierdo, o con el mismo nodo duplicado a ambos lados y unido por línea discontinua.
  - **Grafo bipartito entidad ↔ contratista** con grosor = valor total, color = modalidad (directa en color de alerta, licitación neutro, mínima cuantía tenue).
- **Métricas en cabecera:** valor total, % contratación directa, n.º de oferentes únicos, contratos con adiciones >50 %, contratistas que fueron aportantes (n.º y $).
- **Filtros:** entidad, vigencia, modalidad, sector, rango de valor; toggle "solo aportantes-contratistas".
- **Tabla vinculada** abajo (cada fila = contrato con enlace a SECOP). El gráfico nunca reemplaza el enlace al documento.
- Montos siempre en COP con formato colombiano (`$1.234 M`) y opción de ajustar a precios constantes.

### 4.4 Sankey de transferencia de votos
Referencias: rcvis, pyrcv, rcv (R), visualizaciones de mayor de San Francisco/Minneapolis; métodos de inferencia ecológica.
- **Problema de fondo:** en Colombia no hay segunda vuelta en elecciones locales ni boletas rankeadas; las transferencias **se estiman** entre elecciones (p. ej., Gobernación 2023 → Presidencial 2026 1.ª vuelta → Gobernación 2027) a partir de resultados por mesa/puesto mediante **inferencia ecológica**. Métodos recomendados: `ei.MD.bayes` (eiPack, Multinomial-Dirichlet jerárquico) — el mejor en la comparación de Múnich pero inestable con pocas unidades —, `lphom`/`nslphom` (programación lineal, robusto con pocas unidades) y `ecolRxC`. Con miles de mesas en Antioquia hay unidades de sobra; usar `nslphom` como base y `ei.MD.bayes` como contraste.
- **Diseño:**
  - Columnas = elecciones (izquierda: origen; derecha: destino). Nodos = candidatos/partidos + **"Abstención"** + **"Blanco/Nulos"** + "Nuevos votantes" (crecimiento del censo). Sin abstención el Sankey miente: la mayor transferencia suele ser hacia/desde no votar.
  - Color de la banda = color del **origen**.
  - Tooltip: "Se estima que ~38 % (IC 95 %: 31–45 %) de los votantes de X en 2023 votaron por Y en 2026 → ~142.000 votos".
  - **Indicador de incertidumbre:** opacidad de la banda proporcional a la confianza, o rayado para bandas con IC amplio. Etiqueta permanente "Estimación estadística, no dato observado".
  - Filtro por subregión/municipio (la transferencia en el Valle de Aburrá difiere del Urabá); modo "pequeños múltiplos" con un Sankey por subregión.
  - Ocultar bandas < 2 % del total en una "otras" para legibilidad (los Sankey son difíciles de comparar en grosor, según la literatura; acompañar con tabla matriz origen×destino).
- **Uso operativo:** alimenta el simulador (§4.5): "si el candidato X declina por Y, ¿qué % de sus votos llegan?".

### 4.5 Simulador de escenarios
Referencias: FiveThirtyEight Swing-O-Matic (2016/2018/2024), Cook Political Report Demographic Swingometer, Hawkfish election-night scenarios.
- **Estructura de tres paneles:**
  1. **Controles (izquierda):**
     - Participación por subregión (slider ±15 pp sobre la base histórica).
     - Swing por candidato por subregión (slider ±10 pp), con botón "aplicar a todo el departamento" (equivalente a "Shift all voters" de 538).
     - **Coaliciones/declinaciones:** arrastrar candidato A sobre B → transfiere votos según la matriz del Sankey (§4.4), editable.
     - Escenarios predefinidos con nombre ("Alta abstención urbana", "Coalición de centro", "Voto castigo al gobierno nacional").
  2. **Resultado (centro):** barra horizontal de % por candidato con línea de ganador; para Asamblea/Concejos, **cálculo de curules por cifra repartidora (D'Hondt) y umbral** en vivo — este es el diferencial colombiano que 538 no tiene.
  3. **Mapa (derecha):** choropleth del ganador por municipio que se recalcula; municipios que **cambian de ganador** respecto a la línea base resaltados con borde.
- **Reglas:** mostrar siempre la **línea base** (último resultado o promedio de encuestas) junto al escenario; los ajustes son acumulativos y se explican (538 advierte que dos ajustes sobre grupos superpuestos suman); botón "compartir escenario" con URL que codifica los parámetros; incertidumbre como rango, no punto.
- **Modo noche electoral** (Hawkfish): ingresar boletines de preconteo a medida que llegan y proyectar el resultado final usando el patrón histórico de orden de llegada por municipio; mostrar "% de mesas informadas" y probabilidad de que el líder actual gane.

### 4.6 Choropleth territorial con drill-down
Referencias: L2 DataMapping, Palantir Map, MOE, Monitor Ciudadano, Ballotpedia lookup.
- **Jerarquía:** Antioquia → 9 subregiones → 125 municipios → comunas/corregimientos (Medellín: 16 comunas + 5 corregimientos) → **puestos de votación (puntos, no polígonos)** → mesas (tabla). En el nivel puesto, cambiar de choropleth a **mapa de símbolos proporcionales** (círculo = votos totales, color = ganador o margen); los polígonos de puestos no existen oficialmente (construir Voronoi solo como aproximación y marcarlo).
- **Navegación:** clic en área = bajar un nivel con transición de zoom; **breadcrumb** arriba ("Antioquia › Oriente › Rionegro › Puesto I.E. …"); botón atrás; la URL refleja el nivel (compartible).
- **Escalas de color:**
  - Ganador: categórica por partido, **saturación = margen** (bivariada) para no exagerar victorias estrechas.
  - Margen entre dos candidatos: divergente centrada en 0.
  - Participación, riesgo, % contratación directa: secuencial con cortes por cuantiles y leyenda explícita.
- **Corrección de la "falacia del área":** toggle a **cartograma/hexbin** de municipios o símbolos proporcionales; Medellín concentra ~40 % del censo departamental y Urabá luce enorme en área — sin esto el mapa engaña.
- **Capas superpuestas** (como Palantir/MOE): riesgo MOE, presencia de contratos, población DANE/NBI, alertas activas; cada capa con on/off y opacidad.
- **Panel de detalle** al seleccionar un área: resultados de las últimas 3 elecciones comparables (sparklines), participación, potencial electoral, top actores locales (enlace a fichas), alertas.
- **Comparación temporal:** *slider* de elección o vista dividida 2019 | 2023 lado a lado con zoom sincronizado; modo "cambio" (Δ pp).
- **Selección libre** (L2): herramienta de lazo/polígono → panel con agregados del área dibujada.
- **Búsqueda por dirección o nombre de puesto** (Ballotpedia lookup) → centra el mapa y muestra las contiendas de 2027 que aplican.

---

## 5. Fuentes adicionales citadas
- Inferencia ecológica: https://ddd.uab.cat/pub/sort/sort_a2023v47n1/sort_a2023v47n1p151.pdf · https://epub.ub.uni-muenchen.de/31616/ · https://cloud.r-project.org/web/packages/eiCircles/refman/eiCircles.html
- Sankey electoral: https://arxiv.org/pdf/1903.06095 · https://rcvis.com · https://github.com/kerryrodden/sfmayor · https://pyrcv.readthedocs.io/en/stable/_modules/pyrcv/viz.html · https://evic.reed.edu/?p=4735
- Simuladores: https://fivethirtyeight.com/features/new-and-improved-swing-o-matic · https://projects.fivethirtyeight.com/2024-swing-the-election · https://www.cookpolitical.com/analysis/survey-research/swingometer/four-november-scenarios-mapped-out-2024-cook-political-report
- Contexto 2027: https://www.bluradio.com/politica/moe-alerta-por-falta-de-una-politica-de-seguridad-clara-a-un-ano-de-las-elecciones-locales-de-2027-rg10 · https://www.vanguardia.com/colombia/2026/07/04/estas-son-las-recomendaciones-de-la-moe-con-miras-a-las-elecciones-locales-del-2027/
- Financiación y contratos: https://transparenciacolombia.org.co/wp-content/uploads/2023/04/EleccionesYContratos-2019.pdf · https://www.elespectador.com/judicial/contratos-entregados-a-financiadores-de-campanas-en-la-mira-de-los-entes-de-control-article/ · https://transparenciacolombia.org.co/wp-content/uploads/2025/11/Alertas-Irregularidades-en-Financiamiento-Electoral-2025-v.final-1.pdf
