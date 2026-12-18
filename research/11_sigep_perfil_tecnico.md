# 11 · Perfil técnico con SIGEP y otras fuentes oficiales

Todas las pruebas se hicieron el **2026-12-10** con `curl` desde este equipo, sin token. Cuando una afirmación no
lleva fecha, la fecha es esa. En este documento las cédulas aparecen como `<doc>`: no se copian aquí.

## Resumen ejecutivo

1. **SIGEP PEP (`3qxn-uc22`) sirve para encontrar a la persona y su documento, pero no para armar la historia de cargos.** Solo tiene cargos vigentes o dejados desde 2024, y el 78 % de las filas dice `NODISPONIBLE EN LA FUENTE` en la fecha de retiro. Cubre 35 de los 63 actores tipo persona.
2. **La hoja de vida SIGEP se puede leer sin problema**: es HTML estático, sin captcha, y el `robots.txt` lo permite. Trae formación (nivel, programa y si se graduó) y experiencia (cargo, entidad y fechas, también en el sector privado). El problema es que solo 5 de esos 35 actores tienen el enlace, y algunas hojas de vida están desactualizadas.
3. **La mejor fuente para reconstruir cargos es la Ley 2013 (`83qu-fqy5`)**: tiene declaraciones de INGRESO, PERIÓDICA y RETIRO desde 2020, con cargo y entidad, y además los campos de conflicto de interés. Se consulta por documento.
4. El resto: Procuraduría SIRI y SECOP I/II funcionan por API usando el documento. Congreso Visible sirve para formación de congresistas. Cámara se puede leer (texto libre). FDCI, Contraloría y los certificados tienen reCAPTCHA. Los decretos solo están en PDF.
5. **Riesgo legal ya presente: la app pública muestra cédulas** (42 actores, `app/public/data/actores.json`). La cédula se debe usar solo como llave interna de emparejamiento y no debe publicarse.

## 1. SIGEP PEP (`3qxn-uc22`)

Metadatos: `https://www.datos.gov.co/api/views/3qxn-uc22.json`. Filas actualizadas el 2026-11-24. Licencia CC BY-SA 4.0. Responsable: DAFP. La descripción dice que la condición PEP *"se conserva mientras se ejerce el cargo y durante los dos años siguientes a su desvinculación"* (Decreto 830 de 2021; Decreto 1081 de 2015, art. 2.1.4.2.3).

**Campos:** `numero_documento, nombre_pep, denominacion_cargo, nombre_entidad, fecha_vinculacion, fecha_desvinculacion, enlace_hoja_vida_sigep{url}`.

**Perfil de calidad** (consultas SoQL en `https://www.datos.gov.co/resource/3qxn-uc22.json`):

| Medida | Resultado | Consulta |
|---|---|---|
| Filas / personas | 42.678 / 34.359 documentos | `$select=count(*)` · `$select=count(distinct numero_documento)` |
| Retiro sin fecha | 33.284 (78 %) dicen `NODISPONIBLE EN LA FUENTE` | `$select=fecha_desvinculacion='NODISPONIBLE EN LA FUENTE' as nd,count(*)&$group=nd` |
| Años de retiro | Solo de 2024 en adelante (616 en 2024, 4.032 en 2025, 4.256 en 2026). También hay fechas futuras: 2027–2033 y una en 2999 | `$select=substring(fecha_desvinculacion,1,4) as y,count(*)&$group=y` |
| Años de ingreso | Van de 1912 a 2109 (hay errores). El 57 % está entre 2024 y 2026 | igual, con `fecha_vinculacion` |
| Tipo de las fechas | **Son texto**: `date_extract_y()` da error `type-mismatch` y hay que usar `substring()` | — |
| Enlace a hoja de vida | 19.941 (47 %) con la URL vacía `.../detallarHV/0-0-0` | `$select=enlace_hoja_vida_sigep.url like '%0-0-0' as vacio,count(*)&$group=vacio` |
| Antioquia/Medellín | 2.431 filas por nombre de entidad | `$where=upper(nombre_entidad) like '%ANTIOQUIA%' or upper(nombre_entidad) like '%MEDELL%'` |
| Mismo documento con varias formas de escribir el nombre | 856 documentos (con y sin tilde: `SIMON MOLINA GOMEZ` / `SIMÓN MOLINA GÓMEZ`) | descarga completa CSV, ver §4 |
| Mismo nombre con varios documentos (homónimos) | 18 nombres | ídem |
| Filas duplicadas | Gallón aparece 2 veces con un día de diferencia en el retiro; Molina, 3 veces | ver abajo |
| "GOBERNADOR" incluye encargos | En Gobernación de Antioquia hay 8 filas `GOBERNADOR`: Rendón y 5 encargados de pocos días o meses | `$where=nombre_entidad like '%GOBERNACION DE ANTIOQUIA%' and denominacion_cargo like 'GOBERNADOR%'` |

**Prueba con actores.** Consulta tipo (los `_` sirven como comodín para las tildes):
`$where=upper(nombre_pep) like '%GALL_N ARANGO%'&$select=numero_documento,nombre_pep,denominacion_cargo,nombre_entidad,fecha_vinculacion,fecha_desvinculacion,enlace_hoja_vida_sigep`

| Actor | Resultado en PEP | Lectura |
|---|---|---|
| Esteban Quintero Cardona | `SENADOR`, Senado, desde 2022-07-20, sin fecha de retiro, con enlace HV | No aparece el periodo 2026-2030 ni su paso por la Cámara (sí aparece en la Ley 2013, §3) |
| Luis Horacio Gallón Arango | `SECRETARIO DE DESPACHO`, Gobernación, 2024-01-02 → 2026-07-15 (y otra fila con 07-16). HV `0-0-0` | Sí sirve: tiene fecha de retiro. También salió una homónima parcial (`ALEJANDRA MARIA GALLON ARANGO`) |
| Simón Molina Gómez (por documento) | `SECRETARIO DE DESPACHO`, Alcaldía de Medellín, 2024 → 2025-03-06, en 3 filas | Falta su cargo de Representante 2026 (sí está en la Ley 2013) |
| David Alejandro Toro Ramírez | `REPRESENTANTE A LA CÁMARA`, desde 2022-07-20 | Le falta el periodo 2026 |
| Alejandro Arbeláez | 0 filas (por nombre y con `$q=Arbelaez`). Tampoco hay entidades "Hidroituango" | Sociedad Hidroituango no reporta PEP en SIGEP |
| Aníbal Gaviria Correa | 0 filas | Dejó la Gobernación en 2023, así que ya pasaron más de 2 años |
| Juan Diego Gómez Jiménez (por documento) | 0 filas | Dejó el Senado en 2022 |

**Cobertura del proyecto** (descargué el CSV completo, `$limit=100000`: 10,4 MB en 6,4 s, y lo emparejé en local): **35 de 63** actores persona aparecen (21 por cédula y 14 por nombre completo exacto). No hubo ambigüedad. Solo 5 tienen enlace HV real.

**Conclusión:** PEP **no permite reconstruir el timeline**. Es una foto de los últimos 2 años, con fechas de retiro incompletas y duplicados. Sirve para tres cosas: (a) obtener el documento de quien está o estuvo hace poco en el Estado, (b) registrar el cargo actual con su fecha de ingreso, y (c) conseguir el enlace a la hoja de vida.

## 2. Hoja de vida SIGEP

| Prueba | Resultado |
|---|---|
| `GET https://www1.funcionpublica.gov.co/dafpIndexerBHV/hvSigep/detallarHV/S1878044-4391-4` | 200, HTML estático de 54 KB. **Sin captcha y sin JS necesario.** Celdas `class="directorio_td_data"`, títulos `directorio_subtitulo` |
| Contenido | Nombre, cargo y dependencia actuales, correo, teléfono, municipio de nacimiento. **Formación**: nivel (`ONCE`, `PROFESIONAL`, `ESPECIALIZACION`, `MAESTRIA`), programa y estado (`Graduado`). **No** trae institución ni año. **Experiencia**: cargo, entidad, fecha de inicio y fecha de fin (o `Actual`), incluido el sector privado (ej. `DIRECTOR COMERCIAL | NEMESIS`) y contratos. Al final, una escala salarial larga que no hace falta |
| HV de un director (Gobernación) | Formación: profesional en Administración Pública y en Ingeniería Civil. 7 cargos desde 1993, entre ellos `ALCALDE · ALCALDIA DE ANDES · 01/01/2016–31/12/2019` |
| HV `S1906391-4391-4` | 4 títulos (profesional, especialización, 2 maestrías) y 17 cargos desde 1997, entre ellos `CONCEJAL · CONCEJO DE SABANETA · 2020–2022` |
| HV del senador Quintero (`S1749880-0925-4`) | **Desactualizada**: muestra `ASISTENTE` en el Senado desde 2016 como cargo actual y formación `ONCE` (bachiller). Congreso Visible dice que es abogado de EAFIT con dos especializaciones (§3). La hoja de vida depende de lo que cargue cada entidad |
| Buscador `POST https://www1.funcionpublica.gov.co/dafpIndexerBHV/hvSigep/index` con `query=<nombre>&find=Buscar&bloquearFiltro...=` | Funciona y no tiene captcha. **Solo encuentra a quien tiene vínculo vigente**: `ANDRES JULIAN RENDON CARDONA` → 1 resultado (`S1356734-4391-4`, con economía, especialización, maestría y la alcaldía de Rionegro 2016–2019). `LUIS HORACIO GALLON ARANGO` (se retiró en julio de 2026), `ANIBAL GAVIRIA CORREA`, `SIMON MOLINA GOMEZ` y `DAVID ALEJANDRO TORO RAMIREZ` → 0. `ALEJANDRO ARBELAEZ` → 8 homónimos, todos de otras entidades |
| Página `https://www.funcionpublica.gov.co/web/sigep2/directorio` | Redirige a `/sigep2/directorio` (Liferay). Es solo la portada. El buscador real es el de `www1` |
| `robots.txt` de `www1` y `www` | `User-Agent: * / Disallow:` (todo permitido) |
| Términos (`https://www1.funcionpublica.gov.co/politica-de-privacidad-y-condiciones-de-uso`) | *"La información contenida en este portal podrá ser utilizada teniendo en cuenta las normas que protegen el derecho a la propiedad intelectual"*. Prohíbe acceder a *"otros sistemas"* no permitidos. No prohíbe leer páginas públicas. Debe citarse la fuente |

**Qué funciona:** extraer formación y experiencia de quien tiene enlace (en PEP o en el buscador). **Qué no:** a los exfuncionarios ya no se les encuentra, el directorio no tiene la hoja de vida de los congresistas (Toro: 0), y las hojas de vida pueden estar viejas. Siempre hay que guardar la fecha de consulta y mostrar "según SIGEP, consultado el …".

## 3. Tabla de fuentes probadas

| Fuente | URL / acceso | Estado | Consulta exacta usada | Campos útiles | Límites | ¿Automatizable? |
|---|---|---|---|---|---|---|
| **SIGEP PEP** | `datos.gov.co/resource/3qxn-uc22` SODA | **Funciona** | `.csv?$limit=100000` (completo) y `$where=numero_documento='<doc>'` | §1 | Solo últimos 2 años; fechas en texto; duplicados | Sí |
| **SIGEP hoja de vida** | `www1.funcionpublica.gov.co/dafpIndexerBHV/hvSigep/detallarHV/<id>` y buscador `POST .../hvSigep/index` | **Parcial** | ver §2 | formación, experiencia | Solo personas con vínculo vigente; puede estar desactualizada | Sí (con caché y 1 petición/s) |
| **SIGEP servidores** | `2jzx-383z` (act. 2026-10-20) | Funciona, **anonimizado** | `?$limit=1` | `niveleducativo, mesesdeexperiencia*, tipodenombramiento` sin nombre | No identifica a la persona | Solo para estadística por entidad |
| **Ley 2013: conflictos de interés** | `83qu-fqy5` (3.607.836 filas, 2020-12-28 → 2026-09-22, CC0) | **Funciona (la mejor para el timeline)** | `$where=numero_documento='<doc>'&$select=nombre_entidad,cargo_declarante,tipo_declaracion,min(fecha_publicac_declarac) as d1,max(fecha_publicac_declarac) as d2,count(*)&$group=nombre_entidad,cargo_declarante,tipo_declaracion` | `cargo_declarante, nombre_entidad, tipo_declaracion` (INGRESO/PERIÓDICO/RETIRO), `fecha_publicac_declarac`, `parientes_conflictos_interes, intereses_directos_actuaciones, otros_posibles_conflictos, descripc_otros_posibles` | Texto con codificación dañada (`PERIÃ“DICO`, hay que repararlo con `encode('latin-1').decode('utf-8')`); la fecha es la de publicación, no la de posesión | Sí |
| ↳ resultados | | | | Quintero: `REPRESENTANTE A LA CÁMARA` (declaración 2021-05-31) → `SENADOR` (2024-09-12), y declaró *"transporte de carga pesada"* como posible conflicto. Molina: Medellín INGRESO 2023-12-21 / RETIRO 2025-03-13 → Cámara INGRESO 2026-08-20. Gallón: INGRESO 2023-12-27, RETIRO 2026-07-17. Toro: Cámara INGRESO 2023 + PERIÓDICAS hasta 2026-06-01 | | | |
| **Ley 2013: bienes y rentas** | `8tz7-h3eu` (328.799 filas, **solo 2022**) | Parcial (desactualizado) | `$where=numero_documento in(...)` → 0 para los 4 probados | Solo sí/no: `bienes_patrimoniales_pn, particip_corp_socied_asoc, activ_econom_privadas` | No tiene montos; última carga 2022-12-15 | Sí, pero aporta poco |
| **Aplicativo FDCI** (declaración completa en PDF) | `https://www.funcionpublica.gov.co/fdci/consultaCiudadana/index` (GET) y `/consultaPEP` | **Bloqueado** | `?find=FindNext&tipoPersonaId=1&numeroDocumento=<doc>` → "No se encuentran declaraciones" | — | reCAPTCHA v3 (`grecaptcha.execute`), y los reportes PEP piden `captchatoken` | No. Solo consulta manual |
| **Procuraduría SIRI** | `iaeu-rcn6` (41.860 filas, act. **2026-12-10**, CC BY-SA) | **Funciona** | `$where=numero_identificacion in('<doc1>',…)` → 0 para los 4 probados. `upper(cargo) like '%ALCALDE%' and upper(lugar_hechos_departamento) like '%ANTIOQUIA%'` → 48 | `tipo_inhabilidad` (41.716 DISCIPLINARIO), `cargo, sanciones, duracion_*, providencia, autoridad, fecha_efectos_juridicos` (texto dd/mm/aaaa), `entidad_sancionado` | Solo antecedentes **registrados** (hay fechas de efecto desde al menos 2008 hasta 2026); la ausencia no prueba "sin sanciones" | Sí |
| **Procuraduría certificado** | `https://apps.procuraduria.gov.co/webcert/inicio.aspx?tpo=1` | Bloqueado | GET → 302 | — | Pregunta de seguridad | No |
| **Contraloría (CGR)** | Dataset `jr8e-e8tu` (60 filas, 2022-03-23). Certificado `https://cfiscal.contraloria.gov.co/certificados/certificadopersonanatural.aspx`. Boletín `https://www.contraloria.gov.co/web/guest/boletin-pdf` | **Parcial / bloqueado** | Dataset `$select=count(*)` → 60. Certificado: formulario ASP.NET con `g-recaptcha`. Página del boletín: 200, pero sin enlace directo al PDF/XLS | Boletín: nombre, documento, entidad afectada | `robots.txt` permite todo, pero hay captcha | Boletín: descarga manual trimestral + extraer el texto. Certificado: no |
| **Congreso Visible** | `https://apicongresovisible.uniandes.edu.co/apicliente/congresistas?corporacion=2&cuatrienio=10&search=Quintero&idFilter=1&partido=-1&gradoEstudio=-1&genero=-1&circunscripcion=-1&grupoEdad=-1&comision=-1&departamento=-1&profesion=-1&page=1&rows=3` y `/apicliente/congresistas/getBasico/{persona_id}` | **Funciona** | Quintero = 13462, Molina = 28430, Toro = 27931 | `perfil_educativo` (HTML libre: "Abogado egresado de la universidad EAFIT, Especialista en …"), `grado_estudio_id` (combo `/api/utils/getComboGradoEstudio`: 4 = Especialización, 16 = Universitaria), `profesion_id`, `congresista.cargo.fecha_inicio`, `detalle[].cuatrienio/partido/circunscripcion`, `investigaciones[]`, `contactos[]` | API sin documentar y frágil (ver 02 §4.1); `perfil_educativo` mezcla datos familiares. `getComboProfesion` no devolvió JSON | Sí, con caché |
| **Cámara: perfil** | `https://www.camara.gov.co/<slug>/` (WordPress; `wp-json/wp/v2/pages?slug=simon-molina-gomez` → id 239871, modificada el 2026-08-19) | **Funciona (texto libre)** | GET de la página | Biografía con títulos e instituciones (Molina: Administrador Ambiental de la Católica del Norte, 2 especializaciones, 2 maestrías, doctorado en curso) | Hay que extraer los datos del texto libre; `robots.txt` solo bloquea `/wp-admin/` | Sí (página por representante) |
| **Senado: perfil** | `https://www.senado.gov.co/index.php/el-senado/senadores?lastletter=Q` (Joomla) | Parcial | GET | Nombre y foto (`Quintero Cardona Esteban`); no encontré hoja de vida en el listado | `robots.txt` solo bloquea carpetas del sistema | Poco útil |
| **Cuentas Claras / Registraduría** | `jgra-rz2t` (2019) y la app CNE (ver 02 §2) | Funciona | `$where=can_identificacion in(...)` → `SIMON MOLINA GOMEZ · Concejo · MEDELLIN` (14 filas) | Candidatura, corporación, municipio | Dice dónde fue candidato, no dónde fue elegido; para eso están los resultados E-26 que ya tiene el proyecto | Sí (ya en 02) |
| **SECOP II / I** (puerta giratoria) | `jbjy-vk9h` (`documento_proveedor`), `f789-7hwg` (`identificacion_del_contratista`) | **Funciona** | `$where=documento_proveedor='<doc>'&$select=nombre_entidad,fecha_de_firma,valor_del_contrato,descripcion_del_proceso&$order=fecha_de_firma` | Contratos de prestación de servicios: Gallón tuvo al menos 2 en SECOP II (2023) y 2 en SECOP I (2018–2019) antes de ser secretario en 2024. Toro tuvo 2 en SECOP I (2018, 2020) | Consultas lentas (hasta 60 s); en SECOP I se repite el NIT para varias entidades (02 §1) | Sí |
| **Decretos de nombramiento** | Gobernación: `https://www.antioquia.gov.co/normatividad/decretos` (Joomla, PDF por mes). Medellín: `https://www.medellin.gov.co/es/secretaria-de-innovacion-digital/gaceta-distrital/`. Presidencia: `https://dapre.presidencia.gov.co/normativa/decretos` | **Parcial / bloqueado** | Gobernación: 200, el listado llega hasta "Decretos Diciembre 2025" (**no aparece 2026**). Medellín: 200, pero sin lista de PDF en el HTML. Presidencia: 200 con "Please enable JavaScript" (protección anti-bots) | Número, fecha y nombrado (dentro del PDF) | Hay que leer PDF; no hay índice por persona | Solo como verificación manual de casos puntuales |

No pude usar el buscador web en esta sesión (se acabó el cupo), así que no busqué más portales de decretos ni la API de gacetas de la Imprenta. La Gaceta del Congreso ya está descrita en 02 §4.4.

## 4. Regla de emparejamiento de personas

Hallazgos que justifican la regla (sobre el CSV completo de PEP): **856 documentos aparecen con más de una forma de escribir el nombre** y **18 nombres corresponden a más de un documento**. El buscador de hojas de vida devuelve 8 "Alejandro Arbeláez", y ninguno es el actor.

1. **Normalizar el nombre**: quitar tildes (NFKD a ASCII), pasar a mayúsculas, dejar solo letras y espacios, y unir los espacios repetidos. No quitar partículas (`DE JESUS`). Es la misma lógica de `slug()` en `scripts/build_actores.py`, así que conviene reutilizarla.
2. **Llave fuerte = documento.** Si el actor ya tiene `cedula` de una fuente oficial (MMV o Cuentas Claras), se busca solo por `numero_documento`. Así salieron 21 de 21.
3. **Sin documento: nombre completo exacto** (normalizado y con al menos 3 palabras). Se acepta solo si se cumplen las dos condiciones:
   - a) ese nombre corresponde a **un solo documento** en PEP ∪ `83qu-fqy5`, y
   - b) hay **al menos una corroboración**: la entidad o el municipio coincide con `territorio_base` o con un cargo del `timeline`, o el mismo documento aparece en Cuentas Claras o en E-26 con ese nombre.
   Si no se cumplen las dos, el caso va a una lista de revisión manual y no se escribe nada.
4. **Nombres cortos (2 palabras, ej. "Alejandro Arbeláez", "Daniel Carvalho"): nunca se emparejan solos.** Se busca el nombre completo en Registraduría o Cuentas Claras y se repite el paso 3.
5. Cuando se acepta un emparejamiento, **todas las demás fuentes se consultan por documento**, nunca por nombre. Las filas se agrupan por documento, porque el nombre cambia de una fila a otra.
6. El documento se guarda en una tabla de equivalencias privada (`data/raw/sigep/llaves.csv`, fuera de git) junto con la regla que lo produjo (`cedula|nombre+corroboracion|manual`).

## 5. Mapeo de campos fuente → `data/actores/<slug>.json`

Nota: el esquema (`data/actores/SCHEMA.md`) usa `tipo: "electo"`, no "elegido". Se mantiene `electo`.

| Destino | Fuente → transformación |
|---|---|
| `perfil_tecnico.formacion[]` | HV SIGEP, bloque *Formación Académica*: `{"nivel": "MAESTRIA", "titulo": "MAESTRIA EN ECONOMIA", "estado": "Graduado", "institucion": "", "fuentes":[{url HV, medio:"SIGEP – Función Pública", fecha consulta}]}`. Se omite `ONCE`/`NO APLICA` si hay títulos superiores. Congresistas: `perfil_educativo` de Congreso Visible o la bio de Cámara, revisado a mano (es texto libre) |
| `perfil_tecnico.profesion` | El título `PROFESIONAL` de la HV SIGEP (ej. "ECONOMIA"), en forma legible. Si no hay HV: Congreso Visible `profesion_id` |
| `timeline[]` (desde SIGEP HV) | Cada fila de *Experiencia Laboral* → `{desde: dd/mm/aaaa→aaaa-mm-dd, hasta: "Actual"→"", cargo, entidad, tipo, fuentes}` |
| `timeline[]` (desde Ley 2013) | Agrupar por `(nombre_entidad, cargo_declarante)`: `desde` = fecha de la declaración INGRESO (o la menor si no hay), `hasta` = fecha de la declaración RETIRO (o vacío). Marcar `nota: "fecha aproximada: publicación de la declaración"` |
| `timeline[]` (desde PEP) | Solo el cargo vigente: `desde = fecha_vinculacion`, `hasta = fecha_desvinculacion` si es una fecha real y ≤ hoy; si no, vacío |
| `timeline[].tipo` | `electo` si el cargo es ALCALDE, GOBERNADOR, CONCEJAL, DIPUTADO, SENADOR, REPRESENTANTE A LA CÁMARA o EDIL **y** la fecha de inicio cae en una posesión de periodo (1 de enero de 2016/2020/2024 para territoriales; 20 de julio de 2018/2022/2026 para Congreso, con ±31 días). Si el cargo es de elección pero la fecha no cuadra, es un encargo: `designado` con `cargo: "Gobernador (e)"` (en PEP hay 5 encargados de la Gobernación). Entidad pública con otro cargo: `designado`. Entidad privada (sin coincidencia en el directorio DIVIPOLA de entidades `kqut-4h4r` ni en la lista de entidades SIGEP): `privado`. Cargo con "CONTRATISTA" o encontrado en SECOP: no va al timeline, va a `contratos[]` |
| Deduplicación del timeline | Llave `(cargo normalizado, entidad normalizada, año de desde)`. Se conserva la entrada con más fuentes y se unen las `fuentes`. **Nunca se borra una entrada escrita a mano** |
| `contratos[]` | SECOP II `jbjy-vk9h` / SECOP I `f789-7hwg` por documento → `{fuente, id_contrato, entidad, contratista: nombre, nit_contratista: "" (no publicar el documento), objeto, valor, fecha_firma, vinculo: "el actor fue contratista", url}` |
| `alertas[]` · `puerta_giratoria` | Contrato SECOP con **la misma entidad** (o una entidad adscrita) en los **24 meses anteriores** al `desde` o **posteriores** al `hasta` de un cargo `designado`/`electo`. Severidad: `media` si es la misma entidad, `baja` si es el mismo sector. Texto descriptivo, sin acusar: "Tuvo contrato de prestación de servicios con X (2023) y fue nombrado en X (2024)". Con esta regla, el caso de Gallón (contratos con MASORA y SOMOS antes de entrar a la Gobernación) **no** genera alerta, porque son entidades distintas |
| `alertas[]` · conflicto declarado | `83qu-fqy5` con `parientes_conflictos_interes`, `intereses_directos_actuaciones` u `otros_posibles_conflictos` = `SI` → `{patron: "otro", descripcion: "Declaró posible conflicto de interés (Ley 2013, año gravable 2022): «transporte de carga pesada»", severidad: "baja"}`. Propuesta: añadir `conflicto_declarado` al enum de `patron` en SCHEMA.md |
| `controversias[]` | SIRI `iaeu-rcn6` → `{titulo: "Sanción disciplinaria: <sanciones> (<duracion>)", estado: ?, fecha: fecha_efectos_juridicos, fuentes}`. **El enum actual no sirve** ("condena" es una decisión judicial): propongo añadir `sancion_disciplinaria` y `responsabilidad_fiscal` (Contraloría) |
| `cedula` | Se llena solo en el JSON fuente, como llave. **No debe pasar a `app/public`** (ver §6) |
| `actualizado` | Fecha de la corrida |

Todo dato de estas fuentes lleva `confianza: "verificado"` (registro oficial), salvo los datos de Congreso Visible y la bio de Cámara, que son textos libres: esos llevan `prensa`, o `verificado` si se revisan a mano.

## 6. Riesgos legales (Ley 1581 de 2012, Ley 1712 de 2014)

Textos consultados el 2026-12-10 en el Gestor Normativo de Función Pública: Ley 1712 `https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=56882`, Ley 1581 `…?i=49981`, Decreto 1377 de 2013 `…?i=53646`.

- **Qué es público.** El Decreto 1377 de 2013 (art. 3) define como dato público *"los datos relativos al estado civil de las personas, a su profesión u oficio y a su calidad de comerciante o de servidor público"*. La Ley 1581 (art. 10 b) no exige autorización para *"datos de naturaleza pública"*. La Ley 1712 (art. 9 c) obliga a publicar un directorio de servidores con cargo, correo y teléfono del despacho, y escalas salariales, *"de conformidad con el formato de información de servidores públicos y contratistas"* (que es lo que publica SIGEP). La Ley 2013 de 2019 ordena publicar las declaraciones de bienes y de conflictos de interés. **Conclusión: se pueden publicar el cargo, la entidad, las fechas, la profesión y los títulos, la experiencia, la declaración de conflictos, los contratos SECOP y las sanciones registradas, siempre citando la fuente.**
- **Límite de la intimidad.** La Ley 1712 (art. 18 a) protege la intimidad *"bajo las limitaciones propias que impone la condición de servidor público"*. Es decir: lo relacionado con el cargo es público, pero la vida privada sigue protegida.
- **No publicar:**
  - **Número de cédula.** No aparece en la lista de datos públicos del Decreto 1377 y no hace falta para el análisis. **Hoy `app/public/data/actores.json` la publica para 42 actores.** Recomendación: que `build_actores.py` quite `cedula` de la salida pública. No lo cambié porque la tarea no lo pedía.
  - Correos y teléfonos personales que salen en la HV o en el buscador (por ejemplo, un correo académico del gobernador, o correos gmail de contratistas). Fecha y municipio de nacimiento. Datos de cónyuges y familiares que vienen de la Ley 2013 o del `perfil_educativo` de Congreso Visible.
- **Datos sensibles.** La Ley 1581 (art. 5) incluye *"la orientación política"*. En los cargos de elección, el partido es un registro público (aval). En los **designados**, no hay que inferir ni publicar `familia_politica` sin una fuente pública que la respalde.
- **Exclusión periodística.** La Ley 1581 (art. 2 d) no se aplica a *"bases de datos y archivos de información periodística y otros contenidos editoriales"*. Un proyecto académico puede no quedar cubierto por esa excepción. Por eso conviene declarar la finalidad (principio de finalidad, art. 4 b), dar un canal de rectificación y no guardar más datos de los necesarios.
- **Sanciones.** Hay que mostrar el registro tal como está: tipo, fecha, autoridad y si es de primera o segunda instancia (`providencia`). Una sanción disciplinaria no es una condena penal (ver la regla de SCHEMA.md). Si una persona no aparece en SIRI, no se debe afirmar que "no tiene sanciones".
- **Licencias.** PEP, SIRI y SECOP II tienen licencia CC BY-SA 4.0: hay que atribuir y compartir igual. `83qu-fqy5` es CC0. Las HV no tienen licencia explícita; los términos de Función Pública piden respetar la propiedad intelectual, así que hay que citar la fuente.

## 7. Plan para `scripts/sigep.py` (pasos, sin código)

1. **Entrada:** `data/actores/*.json` (tipo persona) y `--actor <slug>` opcional. Token `SOCRATA_APP_TOKEN` opcional (sube el límite de SODA). Caché en `data/raw/sigep/` (fuera de git), con una respuesta por URL.
2. **Descarga masiva de PEP**: un solo CSV (`3qxn-uc22.csv?$limit=100000`, unos 10 MB) por corrida, para no hacer una consulta por persona.
3. **Emparejamiento** (§4) → `data/raw/sigep/llaves.csv` (slug, documento, regla) y `data/out/sigep_revision.csv` con los casos ambiguos, sin documento visible (solo los 3 primeros dígitos).
4. **Por cada documento aceptado**, consultas SODA con `$where=numero_documento='…'`: PEP, `83qu-fqy5` agrupado (§3), `iaeu-rcn6`, `jbjy-vk9h`, `f789-7hwg`. Reparar la codificación dañada. Leer las fechas de texto (`aaaa-mm-dd…`, `dd/mm/aaaa`) y descartar las mayores a hoy o menores a 1950.
5. **Hoja de vida**: si PEP trae un enlace distinto de `0-0-0`, se usa ese. Si no, se consulta el buscador `POST /hvSigep/index` con el nombre completo y se acepta solo si hay **1 resultado** y la entidad coincide con el cargo PEP. Se leen las celdas `directorio_td_data` de los bloques Formación y Experiencia. Se hace como máximo 1 petición por segundo, con User-Agent identificable y caché de 30 días.
6. **Congresistas**: `getBasico` de Congreso Visible para formación y periodos. Se guarda `perfil_educativo` como texto para revisión, sin interpretarlo solo.
7. **Mapeo** (§5) → fusionar con el JSON del actor: añadir y nunca borrar, deduplicar el timeline, marcar cada dato con `fuentes:[{url, medio, fecha}]`, y poner `actualizado`.
8. **Alertas**: `puerta_giratoria` y conflicto declarado según §5. Las sanciones van a `controversias` solo después de ampliar el enum en SCHEMA.md.
9. **Salida y control**: reporte en consola (actores emparejados, filas por fuente, alertas nuevas) y `--dry-run` para ver los cambios sin escribir. Un `__main__` con `assert` que pruebe la normalización (`SIMÓN MOLINA GÓMEZ` == `SIMON MOLINA GOMEZ`), la regla "2 palabras no empareja" y la clasificación electo/encargo (Rendón 2024-01-01 → electo; encargado 2025-12-26 → designado).
10. **Después**: correr `build_actores.py`, y antes quitarle `cedula` a la salida pública.
11. **No automatizar** FDCI, los certificados de Procuraduría y Contraloría, ni los decretos: tienen captcha o solo PDF. Quedan como verificación manual de casos puntuales, anotada con su fuente.
