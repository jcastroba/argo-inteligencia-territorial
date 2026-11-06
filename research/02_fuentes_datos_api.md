# 02 — Fuentes de datos y APIs (Antioquia, elecciones territoriales 2027)

Fecha de prueba: 2026-11-06. Todas las consultas de ejemplo se ejecutaron de verdad desde esta máquina (curl / Python 3.14). Las pruebas usan entidades públicas (Gobernación de Antioquia, NIT 890900286) o agregados. Donde aparecen nombres, son de congresistas o de candidatos (figuras públicas). No se consultaron datos de particulares.

Convenciones: `B=https://www.datos.gov.co/resource`. En bash, `$select` va entre comillas simples o escapado (`\$select`).

---

## 1. SECOP I y SECOP II (datos.gov.co / Socrata)

**Acceso:** API SODA 2.1 (`/resource/<id>.json|.csv|.geojson`), lenguaje SoQL. Existe también SODA 3 (`POST /api/v3/views/<id>/query.json`). El catálogo se busca con `https://api.us.socrata.com/api/catalog/v1?domains=www.datos.gov.co&q=SECOP`.

**Token (app token):**
- SODA 2.1 funciona **sin token**. Sin token, Socrata limita las peticiones por IP en un pool compartido. Con token no hay límite fijo publicado, solo "uso razonable".
- **SODA 3 exige token.** Respuesta probada sin token: `403 {"code":"authentication_required","message":"This request must be authenticated or have an application token"}`.
- Un token inválido hace que **todo** falle con 403 (probado). Si se configura un token, debe ser válido.
- Cómo obtenerlo: crear una cuenta en datos.gov.co, ir a *Developer Settings* y crear un *App Token* (gratis). Se envía en el header `X-App-Token: <token>` o en el parámetro `$$app_token=`.
- Paginación: `$limit` (hasta 50.000 por página en 2.1) + `$offset`, siempre con un `$order` estable. Para cargas masivas conviene la exportación CSV: `/api/views/<id>/rows.csv?accessType=DOWNLOAD`.

**Datasets (IDs verificados, todos actualizados al 05–06/11/2026):**

| ID | Nombre | Uso |
|---|---|---|
| `jbjy-vk9h` | SECOP II - Contratos Electrónicos | **Principal.** Contratos con proveedor, representante legal, valores, fuentes de recursos |
| `p6dx-8zbt` | SECOP II - Procesos de Contratación | Procesos (precio base, modalidad, invitados, respuestas, adjudicado) |
| `f789-7hwg` | SECOP I - Procesos de Compra Pública | Histórico SECOP I (contratista, representante legal, cuantía, adiciones) |
| `rpmr-utcd` | SECOP Integrado | SECOP I + II unificados (pocos campos; bueno para totales) |
| `qmzu-gj57` | SECOP II - Proveedores Registrados | Proveedores (NIT, representante legal, ubicación, PYME) |
| `ceth-n4bn` | Grupos de Proveedores - SECOP II | Consorcios/uniones temporales con sus participantes y % de participación |
| `cb9c-h8sn` | SECOP II - Adiciones | Adiciones por `id_contrato` |
| `u8cx-r425` | SECOP II - Modificaciones a contratos | |
| `mfmm-jqmq` | SECOP II - Ejecución Contratos | |
| `ibyt-yi2f` | SECOP II - Facturas | |
| `hgi6-6wh3` | Proponentes por Proceso SECOP II | Quién se presentó (competencia real) |
| `wi7w-2nvm` | SECOP II - Ofertas Por Proceso 2025_2026 | |
| `tauh-5jvn` | SECOP I - Proponentes | |
| `7fix-nd37` | SECOP I - Adiciones | |
| `4n4q-k399` | Multas y Sanciones SECOP I | Sanciones a contratistas |
| `s484-c9k3` | SECOP - Convenios Interadministrativos | |
| `p6s4-2xm3` | SECOP II - Contratos - Antioquia | Vista ya filtrada |
| `unzq-78yi` | Vista ANTIOQUIA GOBERNACION | Vista de CCE |

**Campos clave en `jbjy-vk9h`:** `nombre_entidad`, `nit_entidad`, `departamento`, `ciudad`, `id_contrato`, `proceso_de_compra`, `estado_contrato`, `descripcion_del_proceso`, `tipo_de_contrato`, `modalidad_de_contratacion`, `fecha_de_firma`, `tipodocproveedor`, `documento_proveedor`, `proveedor_adjudicado`, `valor_del_contrato`, `valor_pagado`, `nombre_representante_legal`, `identificaci_n_representante_legal`, `origen_de_los_recursos`, `sistema_general_de_regal_as`, `urlproceso`.
SECOP I (`f789-7hwg`) usa otros nombres: `nit_de_la_entidad`, `identificacion_del_contratista`, `nom_razon_social_contratista`, `identific_representante_legal`, `cuantia_contrato`, `valor_contrato_con_adiciones`.

**Pruebas ejecutadas**

a) Contratos firmados en 2026 **por la entidad** Gobernación (NIT 890900286), los mayores:
```bash
curl -s -G "$B/jbjy-vk9h.json" \
 --data-urlencode '$select=nombre_entidad,id_contrato,proveedor_adjudicado,documento_proveedor,valor_del_contrato,fecha_de_firma,modalidad_de_contratacion' \
 --data-urlencode "\$where=nit_entidad='890900286' AND fecha_de_firma>='2026-01-01'" \
 --data-urlencode '$order=valor_del_contrato DESC' --data-urlencode '$limit=3'
```
```json
[{"nombre_entidad":"DEPARTAMENTO DE ANTIOQUIA//","id_contrato":"CO1.PCCNTR.10104130","proveedor_adjudicado":"CORPORACIÓN INTERUNIVERSITARIA DE SERVICIOS- CIS PROVEEDOR","documento_proveedor":"811003209","valor_del_contrato":"69382781311","fecha_de_firma":"2026-10-22T19:51:55.802","modalidad_de_contratacion":"Contratación directa"},
 {"...":"COMFENALCO ANTIOQUIA","documento_proveedor":"890900842","valor_del_contrato":"54833929454"}, ...]
```
`count(*)` con `nit_entidad='890900286'` devuelve **11.117** contratos en SECOP II.

b) Filtro **por documento del contratista** (se usó el mismo NIT público, que también aparece como contratista):
```bash
curl -s -G "$B/jbjy-vk9h.json" --data-urlencode '$select=nombre_entidad,proveedor_adjudicado,documento_proveedor,valor_del_contrato,fecha_de_firma' \
 --data-urlencode "\$where=documento_proveedor='890900286'" --data-urlencode '$limit=3'
# -> [{"nombre_entidad":"ANI","proveedor_adjudicado":"DEPARTAMENTO DE ANTIOQUIA//","documento_proveedor":"890900286","valor_del_contrato":"0","fecha_de_firma":"2023-06-28T20:53:39.521"}, ...]
```
En SECOP I el campo equivalente es `identificacion_del_contratista='890900286'` (también funcionó).

c) Agregado de Antioquia por municipio en 2026 (SoQL `group by`):
```bash
curl -s -G "$B/jbjy-vk9h.json" --data-urlencode '$select=ciudad,count(*) as n,sum(valor_del_contrato) as total' \
 --data-urlencode "\$where=departamento='Antioquia' AND fecha_de_firma>='2026-01-01'" \
 --data-urlencode '$group=ciudad' --data-urlencode '$order=n DESC' --data-urlencode '$limit=5'
# -> [{"ciudad":"Medellín","n":"45948","total":"9778767055710.34"},{"ciudad":"No Definido","n":"5767",...},{"ciudad":"Bello","n":"4380",...},...]
```

**SoQL útil:** `$select`, `$where` (`=`, `like '%X%'`, `in(...)`, `between`, `upper()`, `starts_with()`), `$group`, `$having`, `$order`, `$limit`, `$offset`, `$q` (texto libre). Las fechas son `floating_timestamp` y se comparan como `'2026-01-01'`. Los headers `X-SODA2-Fields` y `X-SODA2-Types` dan el esquema, y `X-SODA2-Truth-Last-Modified` la fecha de actualización.

**Cuidados:**
- En SECOP I la Gobernación y la Asamblea comparten NIT. Hay que filtrar también por `nombre_entidad`.
- Hay muchos valores `"No Definido"`. Los documentos traen o no dígito de verificación según el registro, así que hay que normalizar quitando el DV y los guiones.
- `qmzu-gj57` **no** tiene a la Gobernación (es entidad compradora, no proveedor).

---

## 2. Cuentas Claras (CNE): ingresos, gastos y donantes

No hay una API pública documentada ni descargas masivas por año. Sí existen tres vías que funcionan:

**2.1 Datos abiertos (datos.gov.co, SODA, sin token).** Solo hay dos datasets históricos:
- `jgra-rz2t` — *Base ingresos cuentas claras 2019* (territoriales 2019, **188.171 filas**). Campos: `can_identificacion`, `nombre_candidato`, `cnd_nombre` (Gobernación/Alcaldía/Asamblea/Concejo/JAL), `dep_nombre`, `mun_nombre`, `org_nombre`, `tpe_nombre` (tipo de persona), `nombre_persona` (**donante/aportante**), `ing_identificacion` (doc. del donante), `ing_valor`, `tdo_nombre` (Aporte/Crédito/...), `ing_concepto`, `ing_fecha_comprobante`.
- `983a-bsim` — *gastos congreso 2022* (**167.088 filas**). Campos: `nombre_candidato`, `can_identificacion`, `org_nombre`, `nombre_gasto`, `nombre_persona` (proveedor), `gas_valor` (texto `"$ 1.400.000,00"`, hay que parsearlo), `gas_concepto`, `tipo_propaganda`.

Prueba (Gobernación de Antioquia 2019, agregado por candidato y tipo de ingreso):
```bash
curl -s -G "$B/jgra-rz2t.json" --data-urlencode '$select=nombre_candidato,tdo_nombre,count(*) as n,sum(ing_valor) as total' \
 --data-urlencode "\$where=dep_nombre='ANTIOQUIA' AND cnd_nombre like 'Gobernaci%'" \
 --data-urlencode '$group=nombre_candidato,tdo_nombre' --data-urlencode '$order=total DESC' --data-urlencode '$limit=5'
# -> [{"nombre_candidato":"ANIBAL  GAVIRIA CORREA","tdo_nombre":"NO APLICA","n":"8","total":"261026400000"}, ...]
```
Antioquia 2019 tiene: Concejo 15.018 filas, Alcaldía 3.406, JAL 1.307, Asamblea 972, Gobernación 301.
Cuidados: `cnd_nombre='Gobernación'` con igualdad exacta devuelve vacío por la codificación; se usa `like 'Gobernaci%'`. Las sumas de `ing_valor` salen unas 100 veces más altas de lo plausible frente a los topes, así que **hay que validar la escala (posibles centavos)** antes de usarlas. Los nombres traen dobles espacios.

**2.2 Aplicativo "Cuentas Claras" nuevo (Laravel + Vue, 2022 en adelante).** Tiene endpoints JSON públicos sin documentar, que encontré inspeccionando `public/js/app.js`:

| Instancia | Procesos |
|---|---|
| `https://app.cne.gov.co/fondo/public` | Congreso 2022, Presidencia 2022 (1V/2V), Consultas 2022/2023, **Territoriales 2023**, atípicas 2024–2025 |
| `https://app_cng_2026.cne.gov.co/fondo_cng_2026/public` | **Congreso y Consultas 2026, Presidencia 2026 1V/2V** |
| `https://app_citrep_2026.cne.gov.co/fondo_citrep_2026/public` | CITREP 2026 |
| `https://app_cnt.cne.gov.co/fondo/public` | Consultas internas 2025 |
| `https://app_crf_2025.cne.gov.co/fondo_crf_2025/public` | Comités recolectores de firmas 2025 |

Las pantallas públicas están en `<base>/informes/cne`. Endpoints GET sin sesión:
`/getProcesosElectoralesPublic`, `/getTipoEleccionPublic`, `/anhosProcesos`, `/getCorporacionPublic/{tipo}/{proceso}`, `/getTipoCircunscripcionPublic/{corporacion}`, `/departamentoPublic/selectDepartamento`, `/getCiudadPublic/{dep}`, `/consultar/selecOganizacionPoliticaPublic`.
Los endpoints PUT/POST necesitan la cookie de sesión y el header `X-XSRF-TOKEN` (valor URL-decoded de la cookie `XSRF-TOKEN`, que se obtiene con un GET a `/informes/cne`):
- `PUT /getOrganizacionesPublic/procesoElectoral` con `{idProceso,idTipo_proceso,idCorporacion,idCircunscripcion,idDepartamento,idMunicipio}`
- `PUT /candidatos/getcandidatos` con lo anterior más `idTipoOrg,idOrganizacion`, devuelve `[{id_candidato,nombre}]`
- `POST /consultar/informePublico` con `{candidato,proceso_electoral,tipoProceso,tipo_org,organizaciones,corporacion,circunscripcion,departamento,municipio}`, devuelve los formatos disponibles (`ingresos`, `gastos`, `obligaciones`, `consolidados`)
- `GET /descargar/informesAnexos?id=<id formato>&cand=<id_candidato>&id_proceso=..&tipo_organi=..&organi=..&rol=candidato&idCorporacion=..&idCircunscripcion=..&idDepartamento=..&idMunicipio=..` devuelve un **PDF** con el anexo
- Para organizaciones (partidos): `/descargar/archivoIngresoOrga`, `/archivoGastoOrga`, `/archivoConsolidadoOrga`

Prueba ejecutada (Senado 2026, proceso 1, corporación 4, circunscripción 13 "Nacional Ordinaria", Centro Democrático `tipo_org=1, org=1`):
```bash
BASE=https://app_cng_2026.cne.gov.co/fondo_cng_2026/public
curl -s -c jar -o /dev/null "$BASE/informes/cne"
X=$(python -c "import urllib.parse,sys;print(urllib.parse.unquote(sys.argv[1]))" "$(grep XSRF-TOKEN jar | awk '{print $7}')")
curl -s -b jar -X PUT -H "Content-Type: application/json" -H "X-XSRF-TOKEN: $X" -H "X-Requested-With: XMLHttpRequest" \
 -d '{"idProceso":1,"idTipo_proceso":2,"idCorporacion":4,"idCircunscripcion":13,"idTipoOrg":1,"idOrganizacion":1}' \
 "$BASE/candidatos/getcandidatos"            # -> 64 candidatos [{"id_candidato":1,"nombre":"..."}]
curl -s -b jar -X POST ... "$BASE/consultar/informePublico"   # -> ingresos(7) gastos(11) obligaciones(1) consolidados(1)
curl -s -b jar "$BASE/descargar/informesAnexos?id=2&cand=1&id_proceso=1&tipo_organi=1&organi=1&rol=candidato&idCorporacion=4&idCircunscripcion=13&idDepartamento=undefined&idMunicipio=undefined"
# -> 200 application/pdf (11.5 KB)  [PDF borrado sin abrirlo: contiene datos de donantes]
```
Formatos de ingreso (2026, Formulario 6B): `101` 6.1B recursos propios del candidato, **`102` 6.2B contribuciones, donaciones y créditos de particulares (= donantes)**, `103` 6.3B créditos financieros, `104` 6.4B actos públicos, `105` 6.5B anticipos estatales, `106` 6.6B recursos del partido, `107` 6.7B rendimientos. Consolidado: `100` Formulario 6B. Ojo: el parámetro `id` es el `id` interno del formato (1, 2, 3, 6, 4, 5, 113), **no** el `codigo`.

**Cómo obtener los donantes por candidato:**
- 2019: dataset `jgra-rz2t` (campos `nombre_persona`/`ing_identificacion`), directo.
- 2022, 2023 y 2026: recorrer el árbol corporación → circunscripción → departamento/municipio → organización → candidatos con la API anterior, descargar el PDF del anexo 6.2B (`id=2`) de cada candidato y extraer las tablas del PDF (pdfplumber/camelot).
- Para Antioquia 2023 son miles de candidatos (concejos y JAL), así que hay que limitar el ritmo a 1 petición por segundo como mucho.
- Alternativa formal: derecho de petición al CNE pidiendo las bases en CSV (en 2019 y 2022 las publicaron así).

**2.3 Aplicativos legacy:**
- `https://app.cnecuentasclaras.gov.co/CuentasClarasPublicoTer2019/` (ASP.NET, responde 200; consulta por formulario, solo scraping).
- `reportes2023.cnecuentasclaras.gov.co` → **503** (caído).
- Hay dashboards Metabase de terceros (`reportes.rotoor.tech/public/dashboard/...`) enlazados desde la home para Gobernación/Asamblea.

---

## 3. Registraduría: Observatorio (resultados mesa a mesa)

Página: `https://observatorio.registraduria.gov.co/views/electoral/historicos-resultados.php`. Los botones con `href="#"` se rellenan en `js/downloads.js` y en un `<script>` inline (Congreso 2022). Las listas de departamentos salen de `/json/data.json` (2023), `/json/data2.json` (2019) y `/json/data3.json` (histórico 1997–2015).

**Patrones reales de descarga (sin token; el servidor responde 500 a HEAD, así que se prueba con `GET -r 0-3`):**

| Elección | Patrón | Antioquia | Tamaño ZIP |
|---|---|---|---|
| Territoriales 2019 | `/comprimidosTwo/MMV_TERRITORIALES2019_{DEPTO}.zip` | `.../MMV_TERRITORIALES2019_ANTIOQUIA.zip` | 25.172.854 B |
| Territoriales 2023 | `/comprimidos/MMV_TERRITORIALES2023_{DEPTO}.zip` | `.../MMV_TERRITORIALES2023_ANTIOQUIA.zip` | 29.370.830 B |
| Congreso 2022 | `/congreso22/MMV_CONGRESO_2022_{DEPTO}.zip` (sin tildes; ojo con la errata `MMV_CONGRESAO_2022_CAUCA.zip`) | `.../congreso22/MMV_CONGRESO_2022_ANTIOQUIA.zip` | 17.487.149 B |
| Presidente 2018 2V por depto. | `/comprimidosTwo/MMV_PRESIDENTE_V2_2018_{DEPTO}.zip` | — | — |
| Histórico 1997–2015 | `/comprimidoThree/{nombre}.zip` (ver `data3.json`) | nacional | — |
| Presidente 2018/2022 nacional | `/anexos/MMV_NACIONAL_PRESIDENTE_{2018,2022}_{1v,2v}.zip` | nacional | — |
| **Presidente 1V 2026** | `/anexos/MMV_Presidente1V_2026.zip` | nacional | **16.348.265 B (15,6 MB)** |
| **Presidente 2V 2026** | `/anexos/MMV_Presidente2V_2026.zip` | nacional | **6.428.218 B (6,1 MB)** |
| **Congreso 2026** | `/anexos/MMV_CONGRESO_2026.zip` | nacional | **521.530.784 B (497 MB)** |

**Congreso 2018:** el observatorio **no** tiene CSV mesa a mesa (solo enlaces a `escr_congreso_2018` y E-14). Probé `MMV_CONGRESO_2018_ANTIOQUIA.zip` y variantes, y todas devuelven la página HTML de error. Sí está en datos.gov.co (publicado por la Registraduría, a nivel mesa):
- `vkjr-c6fe` RESULTADOS ELECTORALES 2018 CÁMARA (4.135.369 filas)
- `75f2-fe2s` RESULTADOS ELECTORALES 2018 SENADO (5.191.659 filas)
- Campos: `ncircunscripcion, ndepto, nmpio, zz, pp, npuesto, mesa, partido, candidato, votos`.
```bash
curl -s -G "$B/75f2-fe2s.json" --data-urlencode '$select=partido,sum(votos) as v' --data-urlencode "\$where=ndepto='ANTIOQUIA'" \
 --data-urlencode '$group=partido' --data-urlencode '$order=v DESC' --data-urlencode '$limit=3'
# -> [{"partido":"PARTIDO CENTRO DEMOCRÁTICO","v":"589170"},{"v":"407379"},{"partido":"PARTIDO CONSERVADOR COLOMBIANO","v":"250865"}]
```

**Archivos descargados** (en `data/raw/registraduria/<carpeta>/`, sin descomprimir ni ejecutar; el **MD5 coincide** con el `HASH_*.txt` incluido en cada ZIP):

| Carpeta | CSV interno | Tamaño CSV | Codificación |
|---|---|---|---|
| `territoriales_2019_antioquia/` | `MMV_2019_01_ANTIOQUIA.csv` | 392 MB | latin-1 |
| `territoriales_2023_antioquia/` | `MMV_2023_01_ANTIOQUIA.csv` | 449 MB | latin-1 |
| `congreso_2022_antioquia/` | `MMV_CONGRESO_2022_ANTIOQUIA/MMV_2022_01_ANTIOQUIA.csv` | 606 MB | **UTF-16 LE con BOM** (algunas tildes vienen como U+FFFD desde el origen) |

Columnas 2019/2023: `Código Departamento, Nombre Departamento, Código Municipio, Nombre Municipio, Código Zona, Código Puesto, Nombre Puesto, Mesa, Código Comuna, Nombre Comuna, Código Corporación, Nombre Corporación, Código Circunscripción, Código Partido, Nombre Partido, Código Candidato, Nombre Candidato, Total Votos`.
Congreso 2022 añade `Nombre Circunscripción, Código CITREP, Nombre CITREP`.
Ejemplo de fila: `"01","ANTIOQUIA","001","MEDELLIN","01","01","SEC. ESC. LA ESPERANZA No 2","1","01","01COMUNA 1 POPULAR","001","GOBERNADOR","1","00000","N/A","00997","VOTOS NULOS",5`.
Los ZIP de 2026 no se descargaron (solo se midió su tamaño, como se pidió). El de Congreso 2026 pesa 497 MB.

---

## 4. Congreso

**4.1 Congreso Visible (Uniandes).** Es la mejor fuente estructurada. Tiene una API JSON pública sin documentar (backend Laravel, encontrada en los bundles Next.js: `pathApiBase = BACKEND_URL + "/api"`, `pathCommon = BACKEND_URL + "/apicliente"`).
- Base: `https://apicongresovisible.uniandes.edu.co`. Sin token. Headers `x-ratelimit-limit: 5000` (por ventana; se observó `remaining 4970`).
- Combos: `/api/utils/getComboCuatrienio` (ids: 8 = 2018-2022, **9 = 2022-2026**, **10 = 2026-2030**), `/api/utils/getComboCorporacion` (1 Cámara, 2 Senado), `/api/utils/getComboDepartamento` (Antioquia = 3), `getComboPartido`, `getComboComisiones?idcorporacion=`, `getComboLegislatura?cuatrienio=`.
- Congresistas: `/apicliente/congresistas?idFilter=1&corporacion=1&cuatrienio=9&partido=-1&gradoEstudio=-1&genero=-1&circunscripcion=-1&grupoEdad=-1&comision=-1&departamento=3&profesion=-1&search=&page=1&rows=3`. Con `/totalrecords?...` devuelve el total (**23** representantes de Antioquia en 2022-2026). Hay que enviar **todos** los parámetros.
- Perfil: `/apicliente/congresistas/getBasico/{persona_id}`.
- **Autorías:** `/apicliente/congresistas/getAutoriasByIdCongresista/{id}?search=&page=1&rows=N` (trae el objeto `proyecto` con título, radicación, número Cámara/Senado, estado). `totalrecordsAutoriasByIdCongresista/{id}`. También `getPonenciasByIdCongresista`, `getCitantesByIdCongresista` y `getConflictoInteresByIdCongresista` (este último devolvió 404 en la prueba).
- **Votaciones:** `/apicliente/actividadeslegislativas/getVotaciones?idFilter=1&corporacion=1&legislatura=-1&cuatrienio=9&comision=-1&tipoVotacion=-1&search=&page=1&rows=100` (2.756 votaciones de Cámara en 2022-2026). Cada votación trae `votosFavor/Contra/Abstencion`, `motivo`, `urlGaceta`, `proyecto_de_ley_id` y `votacion_congresista[]` (voto nominal por congresista). **Ese array casi siempre está vacío: solo 1 de 100 votaciones lo tenía.** Para voto nominal hay que ir a las actas y gacetas.
```bash
curl -s "https://apicongresovisible.uniandes.edu.co/apicliente/congresistas/getAutoriasByIdCongresista/13464?search=&page=1&rows=2"
# -> [{"id":64029,"proyecto_ley_id":12514,"congresista_id":13464,"proyecto":{"titulo":"Por medio de la cual se institucionaliza el Día sin IVA ...","fecha_radicacion":"2022-08-03","numero_camara":"100/22",...}}]
# totalrecords -> 157 autorías (H. D. Cadavid, Rep. Antioquia)
```
Nota: la API corre en modo debug y concatena SQL. Si un parámetro falta, devuelve el traceback de Laravel. Es frágil, así que hay que usarla con moderación y cachear las respuestas.

**4.2 Cámara de Representantes.**
- Dataset `kcxp-nxum` "Proyectos de Ley" en datos.gov.co (6.606 filas, actualizado el 17/09/2026). Campos: `no_c_mara, no_senado, fecha_c_mara, proyecto, t_tulo, objeto_del_proyecto, tipo_de_ley, autores` (texto libre), `estado_de_ley, origen_de_ley, comisi_n_es_, legislatura, link_del_proyecto`.
- Web: `https://www.camara.gov.co/proyectos-de-ley/` y `/votaciones-y-asistencias/` (HTML, scraping).

**4.3 Senado.**
- Dataset `feim-cysj` "Proyectos de ley del Senado" (2.274 filas, actualizado por última vez en **2023**, con filas de encabezado mezcladas).
- Web: `https://leyes.senado.gov.co/proyectos/index.php/` (HTML) y `www.senado.gov.co`. No hay API.

**4.4 Gaceta del Congreso** (Imprenta Nacional): `http://svrpubindc.imprenta.gov.co/senado/` (portal JSF; solo HTTP, porque HTTPS da timeout). Publica PDFs de gacetas. Hay que hacer scraping y extraer el texto del PDF. Es la fuente de las votaciones nominales y las ponencias.

---

## 5. Empresas, servidores públicos, control y territorio

| Fuente | URL / ID | Acceso | Campos clave / prueba |
|---|---|---|---|
| **RUES (Confecámaras)** | `c82u-588k` Personas naturales, jurídicas y ESAL (**9.436.330 filas**, act. 02/10/2026). `nb3d-v3n7` Establecimientos (6.391.836) | SODA | `camara_comercio, matricula, razon_social, nit, digito_verificacion, ciiu4, fecha_matricula, ultimo_ano_renovado, estado_matricula, organizacion_juridica, num_identificacion_representante_legal, representante_legal`. Prueba con `nit in('811003209')` → CIS, Cámara de Medellín para Antioquia, ACTIVA, renovada en 2026. La Gobernación no está (no es comerciante) y EPM tampoco apareció: la cobertura es parcial. La web `rues.org.co` tiene una API interna (`ruesapi.rues.org.co`, POST) protegida, solo útil para consultas puntuales. |
| **SIGEP: servidores** | `2jzx-383z` Conjunto servidores públicos (272.228) | SODA | Anonimizado: `nombreentidad, niveljerarquicoempleo, denominacionempleoactual, asignacionbasicasalarial, fecha_de_vinculaci_n, niveleducativo, experiencia`. Prueba: Gobernación tiene 1.174 cargos asistenciales, 479 profesionales y 113 directivos. |
| **SIGEP: PEP** | `3qxn-uc22` Personas Expuestas Políticamente (37.597) | SODA | `numero_documento, nombre_pep, denominacion_cargo, nombre_entidad, fecha_vinculacion, fecha_desvinculacion, enlace_hoja_vida_sigep` (enlace a la hoja de vida). Prueba: Gobernación tiene 178 directores y 69 secretarios de despacho. |
| **SIGEP: hojas de vida** | `https://www.funcionpublica.gov.co/web/sigep2/directorio` | Scraping HTML | La hoja de vida se abre desde `enlace_hoja_vida_sigep`. |
| **Ley 2013/2019: conflictos de interés** | `83qu-fqy5` (3.607.836, act. 23/09/2026) | SODA | `numero_documento, nombre_entidad, cargo_declarante, ano_gravable_declarac_iyr, conyuge_companero_permanente, parientes_conflictos_interes, intereses_directos_actuaciones, donaciones_confl_interes, otros_posibles_conflictos`. Prueba: Gobernación tiene 2.417 declaraciones. |
| **Ley 2013/2019: bienes y rentas** | `8tz7-h3eu` (328.799, **última act. 12/2022**) | SODA | Campos sí/no: `ctas_bancarias_pn, bienes_patrimoniales_pn, particip_corp_socied_asoc, activ_econom_privadas...`. Para datos recientes y el PDF completo: aplicativo `https://www.funcionpublica.gov.co/fdci/consultaCiudadana/index` (scraping). |
| **Procuraduría (SIRI)** | `iaeu-rcn6` Antecedentes de SIRI (42.139, act. **06/11/2026**) | SODA | `tipo_inhabilidad, numero_identificacion, nombres, cargo, lugar_hechos_departamento/municipio, sanciones, duracion, providencia, entidad_sancionado, fecha_efectos_juridicos`. Prueba de agregado en Antioquia por cargo: fuerza pública 2.678, soldado 255. El certificado individual (`apps.procuraduria.gov.co/webcert/`) usa pregunta de seguridad: solo manual. |
| **Contraloría (CGR)** | `jr8e-e8tu` Responsabilidad Fiscal (60 filas, 2022, marginal). Boletín de Responsables Fiscales: web de la CGR (**403** a clientes automáticos), PDF/XLS trimestral | Descarga manual | Hay que bajar el boletín a mano y parsearlo. Para Antioquia también la Contraloría General de Antioquia (web). |
| **Contraloría: CUIPO/finanzas territoriales** | `4f7r-epif` (gastos), `9axr-9gnb` (ingresos), `d9mu-h6ar` (programación), `qkv4-ek54` (SGR) | SODA | Ejecución presupuestal por municipio. |
| **MOE: mapas de riesgo** | `https://moe.org.co/mapas-y-factores-de-riesgo-electoral-antioquia-elecciones-de-autoridades-locales-2023/` (PDF Antioquia y Medellín 2023), `.../elecciones-nacionales-2026/` (PDF 2026, feb-2026). API WordPress: `https://moe.org.co/wp-json/wp/v2/posts?search=mapas%20de%20riesgo` | PDF + WP-JSON | Sin datos tabulares: los indicadores municipales hay que extraerlos del PDF o pedirlos a la MOE. Lo usual es que el mapa de 2027 salga entre julio y septiembre de 2027. |
| **DANE: MGN veredas** | ArcGIS REST `https://geoportal.dane.gov.co/mparcgis/rest/services/NIVEL_DE_REFERENCIA_DE_VEREDAS/Serv_CapasNivelReferenciaVeredas_2025/MapServer/1` (también 2024; MGN2017–2025 por año y `Divipola/Serv_DIVIPOLA_MGN_2025`) | REST (`f=json`/`f=geojson`), sin token, `maxRecordCount=2000` | Campos `dpto_ccdgo, mpio_cdpmp, mpio_cnmbr, vrda_ccnct, vrda_cnmbr, vrda_narea`. Prueba con `where=dpto_ccdgo='05'&returnCountOnly=true` → **4.529 veredas en Antioquia**. Con `where=mpio_cdpmp='05001'` → La Florida, Potrerito... Shapefile completo: geoportal → Descarga y metadatos (descarga manual). |
| **DANE: CNPV 2018** | `https://microdatos.dane.gov.co/index.php/catalog/643` (microdatos, registro gratuito). Indicadores agregados en ArcGIS `INDICADORES_DE_POBLACION`, `INDICADORES_COND_DE_VIDA` | Descarga + REST | Población por municipio, sector, manzana. Proyecciones de población: web del DANE (XLSX). |
| **TerriData (DNP)** | Dump completo `https://terridata.dnp.gov.co/assets/docs/txt/dimensiones/TerriData.txt.zip` (**191,6 MB**, act. 07/08/2026). Servicio interno `https://terridata.dnp.gov.co/tdtservice/FITService.svc/rest/` | Descarga ZIP (más simple); REST interno sin documentar | Unos 800 indicadores por municipio: fiscales, sociales, MDM. Relacionado: `nkjx-rsq7` Medición de Desempeño Municipal. |
| **datos.gov.co Antioquia** | Catálogo: 203 resultados para "Antioquia gobernacion". Útiles: `tuqk-aemc` Alcaldes de Antioquia, `m6r5-5g2i` Gabinete Gobernación, `ht64-rfik` Establecimientos educativos, `pi36-fdpk` ESE con coordenadas, `p6s4-2xm3` SECOP II Antioquia | SODA | El directorio DIVIPOLA de entidades `kqut-4h4r` sirve para cruzar códigos de municipio. |

---

## 6. Medios y redes

| Fuente | Endpoint | Auth / costo | Límites | Prueba |
|---|---|---|---|---|
| **Google News RSS** | `https://news.google.com/rss/search?q=%22Rionegro%22+Antioquia+when:7d&hl=es-419&gl=CO&ceid=CO:es-419` | Ninguna | No documentados: hay bloqueos si se abusa. Unos 100 ítems por feed como máximo. Los links son redirect de Google | 200, **36 ítems** en 7 días. Ej.: *"Advierten sobre posible escalada de violencia criminal en Rionegro..." — El Colombiano (04/11/2026)*. Un feed por municipio (125) con nombre entre comillas + "Antioquia" para desambiguar (Betania, Caldas, Bolívar, etc.). |
| **GDELT DOC 2.0** | `https://api.gdeltproject.org/api/v2/doc/doc?query=%22Antioquia%22%20sourcecountry:CO%20sourcelang:spanish&mode=artlist&maxrecords=250&timespan=3d&format=json` | Ninguna | **1 petición cada 5 s** (429 si se excede; probado). Ventana de unos 3 meses en DOC API; para histórico usar GKG/BigQuery | Después de esperar: eltiempo.com *"La radiografía completa de las rentas ilegales en Antioquia..."*, elcolombiano.com, semana.com (05–06/11/2026). Modos útiles: `timelinevol`, `tonechart`. |
| **YouTube Data API v3** | `https://www.googleapis.com/youtube/v3/search?part=snippet&q=...&regionCode=CO&relevanceLanguage=es&key=API_KEY` | **API key** (Google Cloud, gratis) | 10.000 unidades/día por defecto. `search.list` cuesta 100 unidades (unas 100 búsquedas al día). `videos.list`/`commentThreads.list` cuestan 1 | Sin key: `403 "Method doesn't allow unregistered callers"`. |
| **Meta Ad Library API** | `https://graph.facebook.com/v23.0/ads_archive?ad_reached_countries=['CO']&ad_type=POLITICAL_AND_ISSUE_ADS&search_terms=...&fields=page_name,ad_delivery_start_time,spend,impressions,demographic_distribution,bylines` | **User access token** de una app Meta. Requiere verificación de identidad en facebook.com/ID (documento + confirmación) y aceptar los términos de la Ad Library | Rate limit de Graph API (unas 200 llamadas/hora por usuario aprox.) | Sin token: `OAuthException code 1`. Colombia sí tiene anuncios políticos con "pagado por", gasto e impresiones por rango. |
| **X (Twitter) API** | `https://api.x.com/2/tweets/search/recent` | **Bearer token**, de pago | Desde el 06/02/2026 el modelo por defecto es **pay-per-use**: unos **US$0,005 por post leído** (unos US$5 cada 1.000), sin tier gratis de lectura y con tope mensual de 2–3 M lecturas según la fuente. Los planes Basic (US$200) y Pro (US$5.000) ya no se ofrecen a cuentas nuevas. Enterprise, bajo cotización. **Verificar en developer.x.com antes de presupuestar** | Sin token: `401 Unauthorized`. Estimación: monitorear 50 cuentas y 20 búsquedas, unos 30.000 posts/mes, unos US$150/mes. |
| **TikTok Research API** | `https://open.tiktokapis.com/v2/research/video/query/` | Client key + secret de una app aprobada | Solo para **investigadores académicos de universidades sin ánimo de lucro de EE. UU., Europa/EEE/UK/CH**. El FAQ (ago-2026) solo dice que esperan ampliar regiones, así que **Colombia no es elegible** y el uso comercial/político está excluido | Sin auth: 401. Alternativas: Commercial Content API (solo anuncios UE), scraping (riesgo legal y de ToS) o proveedores terceros. |

Fuentes de precios y elegibilidad (búsqueda web, nov-2026): [Open Terms Archive – X pay-per-use](https://opentermsarchive.org/en/memos/x-replaces-its-dollar200-entry-level-api-plan-with-a-pay-per-use-model/), [roboin.io – X pay-per-use](https://roboin.io/article/en/2026/02/08/x-transitions-api-to-pay-per-use-model-ending-free-plan/), [postproxy – X API pricing 2026](https://www.postproxy.dev/blog/x-api-pricing-2026/), [1322.io – X API pricing](https://1322.io/blog/twitter-api-pricing), [TikTok Research API FAQ](https://developers.tiktok.com/docs/en/research-api-faq), [TikTok – About Research API](https://developers.tiktok.com/doc/about-research-api/).

---

## 7. Tokens que debe gestionar el usuario

1. **Socrata App Token** (datos.gov.co): gratis. Recomendado para todo lo de SODA y obligatorio para SODA 3.
2. **YouTube Data API key** (Google Cloud): gratis, con cuota.
3. **Meta access token**: requiere app de desarrollador y verificación de identidad en facebook.com/ID. Gratis.
4. **X Bearer token**: de pago (pay-per-use). Opcional para el prototipo.
5. (Opcional) Cuenta en microdatos DANE para descargar el CNPV completo.

No necesitan token: SODA 2.1 (con límites), Registraduría, CNE Cuentas Claras (sesión anónima + XSRF), Congreso Visible, ArcGIS DANE, TerriData, Google News RSS, GDELT, MOE.

---

## 8. Tabla final

| fuente | acceso | token? | prioridad prototipo |
|---|---|---|---|
| Registraduría observatorio, MMV 2019/2023 territoriales Antioquia | Descarga ZIP/CSV (patrón URL conocido) | No | **Alta** (ya descargado) |
| Registraduría MMV Congreso 2022 Antioquia | Descarga ZIP/CSV | No | **Alta** (ya descargado) |
| Registraduría Congreso 2018 (datos.gov.co `vkjr-c6fe`, `75f2-fe2s`) | API SODA | Opcional | Media |
| Registraduría 2026 (Presidente 1V/2V, Congreso 497 MB) | Descarga ZIP | No | Media |
| SECOP II contratos/procesos (`jbjy-vk9h`, `p6dx-8zbt`, `ceth-n4bn`) | API SODA (SoQL) | Recomendado (App Token) | **Alta** |
| SECOP I / Integrado (`f789-7hwg`, `rpmr-utcd`) | API SODA | Recomendado | Alta |
| Cuentas Claras 2019 (`jgra-rz2t`) y gastos Congreso 2022 (`983a-bsim`) | API SODA | Opcional | **Alta** |
| Cuentas Claras 2022/2023/2026 (app CNE) | JSON sin documentar + PDF por candidato (scraping) | No (cookie XSRF) | Alta (2023 Antioquia) / Media |
| RUES Confecámaras (`c82u-588k`) | API SODA | Recomendado | **Alta** (cruce contratista → rep. legal) |
| SIGEP PEP (`3qxn-uc22`) y servidores (`2jzx-383z`) | API SODA | Opcional | Alta |
| Ley 2013 conflictos (`83qu-fqy5`) / bienes (`8tz7-h3eu`) / aplicativo FDCI | API SODA + scraping | Opcional | Media |
| Procuraduría SIRI (`iaeu-rcn6`) | API SODA | Opcional | Media |
| Contraloría boletín responsables fiscales | Descarga manual PDF/XLS (403 a bots) | No | Baja |
| CUIPO finanzas territoriales (`4f7r-epif`...) | API SODA | Opcional | Baja |
| Congreso Visible | API JSON sin documentar | No | Media (Alta si el foco es Congreso) |
| Cámara proyectos (`kcxp-nxum`), Senado (`feim-cysj`), Gaceta | SODA / scraping HTML/PDF | No | Baja |
| MOE mapas de riesgo | PDF + WP-JSON | No | Media (capa de contexto) |
| DANE MGN veredas / Divipola | ArcGIS REST (GeoJSON) / shapefile | No | **Alta** (mapas) |
| DANE CNPV 2018 | Microdatos / ArcGIS indicadores | Registro gratis | Media |
| TerriData DNP | ZIP 191 MB / REST interno | No | Media |
| datos.gov.co Antioquia (alcaldes, gabinete) | API SODA | Opcional | Media |
| Google News RSS por municipio | RSS | No | **Alta** |
| GDELT DOC 2.0 | API JSON (1 req/5 s) | No | Media |
| YouTube Data API | REST | Sí (API key) | Media |
| Meta Ad Library API | Graph API | Sí (token + verificación ID) | Alta (en campaña 2027) |
| X API | REST de pago (pay-per-use) | Sí (Bearer, de pago) | Baja |
| TikTok Research API | REST | Sí, y **no elegible** desde Colombia | Descartar |
