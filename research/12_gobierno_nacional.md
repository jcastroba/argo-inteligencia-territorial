# 12 · Gobierno nacional: quién manda en Bogotá y qué pesa en Antioquia (Duque, Petro, De la Espriella)

Corte: 2026-12-10. Datos: `data/out/gobierno_nacional.csv`, con una fila por persona y periodo en el cargo. Este informe sigue las convenciones de `04_panorama_2027_antioquia.md`: lo que no se pudo confirmar dice **sin verificar**, y las lecturas propias del analista dicen **inferencia**.

---

## 1. Resumen

- **Gobierno actual.** **Abelardo de la Espriella** (Defensores de la Patria) es presidente desde el 7 de agosto de 2026. Su vicepresidente es **José Manuel Restrepo**, exministro de Hacienda y de Comercio de Duque. El gabinete empezó con 18 ministros, nueve hombres y nueve mujeres ([Blu Radio, 2026-08-03](https://www.bluradio.com/nacion/asi-quedo-conformado-el-gabinete-de-abelardo-de-la-espriella-estos-son-sus-18-ministros-so35); [RCN Radio](https://newsroom.rcnradio.com/colombia/asi-quedo-conformado-el-gabinete-presidencial-de-abelardo-de-la-espriella-2026-2030-9-hombres-y-9-mujeres)).
- **Coalición de gobierno:** Defensores de la Patria, Salvación Nacional, Creemos y Cambio Radical, más figuras uribistas y conservadoras.
  - Salvación Nacional tiene Hacienda (Miguel Gómez), Justicia (Iván Cancino), Vivienda (Jaime Andrés Beltrán) y la jefatura de despacho (Nicolás Gómez).
  - Creemos tiene Trabajo (Natalia López) y Deporte (Juliana Gutiérrez).
  - Cambio Radical tiene Transporte (Elsa Noguera) y tuvo Interior (Rodrigo Lara).
  - La afiliación de Salvación Nacional sale de Wikipedia y de [La Silla Vacía](https://www.lasillavacia.com/en-vivo/rios-lafaurie-gomez-y-sandoval-los-nuevos-designados-por-de-la-espriella/). Las demás salen de la prensa.
- **Mucha rotación temprana.** Más de 20 altos funcionarios salieron antes de los 100 días ([Crónica del Quindío](https://cronicadelquindio.com/actualidad/colombia/mas-de-20-altos-funcionarios-no-alcanzaron-los-100-dias-del-gobierno-de-la-espriella/); [El Espectador, 2026-11-15](https://www.elespectador.com/politica/asi-se-ha-movido-el-equipo-de-gobierno-entre-salidas-y-pedidos-de-renuncia/)). Hubo dos cambios de ministro:
  - **Educación:** salió Viviane Morales y entró Ilva Myriam Hoyos el 16 de septiembre. Morales volvió el 4 de noviembre como comisionada de Paz.
  - **Interior:** salió Rodrigo Lara y entró **Alejandro Ordóñez** el 31 de octubre; la posesión formal fue el 4 de noviembre.
- **Antioquia en el gobierno actual.** Antioquia tiene peso, pero sobre todo en cargos de segunda línea y en cuotas de Creemos y del grupo de Rendón:
  - Las ministras paisas son **Paola Holguín** (Cultura) y **Juliana Gutiérrez** (Deporte).
  - **Carlos Andrés Ríos Puerta** es director del DAPRE. Fue concejal de Medellín y operador político del gobernador Rendón.
  - **David Santiago Tamayo** dirige la UNGRD, **fray Ricardo Torres** el SENA y **Mauricio Tobón** es embajador en México ([El Colombiano, 2026-07-22](https://www.elcolombiano.com/antioquia/politica-paisas-gabinete-abelardo-de-la-espriella-presidente-patria-milagro-KC39084860)).
- **Gobiernos anteriores.** Petro tuvo mucha rotación: 56 periodos de ministro en el CSV para 19 carteras. Esos datos vienen de un anexo de Wikipedia y deben cruzarse con los decretos. Duque tuvo poca presencia antioqueña: según El Colombiano, solo un ministro paisa, Diego Mesa (Minas).

## 2. Metodología

1. **Fuente base del roster:**
   - Gabinete De la Espriella: notas de prensa de agosto a noviembre de 2026 (Blu, Publimetro, El Tiempo, Portafolio, Valora Analitik, RCN, La República y Cambio), contrastadas con el anexo de Wikipedia del gabinete actual.
   - Petro: [Anexo:Gabinete de Gustavo Petro](https://es.wikipedia.org/wiki/Anexo:Gabinete_de_Gustavo_Petro), con fechas día a día.
   - Duque: [Cabinet of Iván Duque](https://en.wikipedia.org/wiki/Cabinet_of_Iv%C3%A1n_Duque), en inglés.
   - Cuando una nota da el número de decreto, se anota en `desde`, por ejemplo "Decreto 1182".
2. **Una fila por periodo.** Quien rotó tiene varias filas: Laura Sarabia aparece en DAPRE, DPS y Cancillería, y Viviane Morales en Educación y en la Consejería de Paz. Los encargos se marcan como "(encargado)".
3. **Vínculo con Antioquia.** La columna `vinculo_antioquia` solo empieza por "si" cuando una fuente dice que la persona nació en Antioquia o tiene trayectoria allí. "parcial" indica una cuota de un grupo antioqueño sin origen paisa. "no (sin dato de vínculo)" quiere decir que **no se buscó o no se encontró** el dato, no que el vínculo no exista.
4. **Columna `ya_perfilado`.** Se cruzó con los 63 JSON de `data/actores/`. Solo coinciden `juliana-gutierrez-zuluaga` y `diana-carolina-corcho-mejia`.
5. **Órganos de control** (Fiscalía, Procuraduría, Contraloría, Defensoría y Registraduría). No son del gobierno, pero se incluyen porque el encargo los pide. La columna `gobierno` indica el gobierno en que empezó cada periodo, y `partido_o_sector` lo aclara. Varias de sus fechas son de memoria, sin cotejo, y están marcadas **sin verificar**.
6. **Partidos.** En el gobierno Petro, el partido sale de los logos del anexo de Wikipedia, que no son una fuente oficial. En Duque, el anexo en inglés no trae partidos, así que se puso "Independiente / técnico" o el partido conocido. Esa columna de Duque es la **menos confiable** del archivo.
7. **Fuera de alcance:** no se consultaron decretos en el Diario Oficial ni el SIGEP. Es el primer paso para validar el archivo (ver §6).

## 3. Conteos

| Gobierno | Filas (periodos) | Personas | Periodos de ministro (incluye encargos) |
|---|---|---|---|
| De la Espriella (desde 2026-08-07) | 63 | 59 | 21 |
| Petro (2022-2026) | 97 | 91 | 56 |
| Duque (2018-2022) | 54 | 49 | 37 |
| **Total** | **214** | **197** nombres distintos (la suma por gobierno da 199: Restrepo y Ordóñez están en dos gobiernos) | |

- **Personas con vínculo con Antioquia ("si" o "parcial"): 17.**
  - De la Espriella: Restrepo, Ríos, Holguín, J. Gutiérrez, N. López (parcial), Arboleda, Tamayo, Torres y Tobón.
  - Petro: Corcho, Gaviria, Velásquez, Quintero, Múnera, Vega y Tobón Yagarí.
  - Duque: Mesa (Restrepo también tiene un vínculo posterior).
- **105 filas tienen motivo de salida distinto de "fin de gobierno".** Muchas dicen solo "salida", porque el anexo no da la causa.
- **24 filas tienen fechas marcadas sin verificar.**

## 4. Los 26 nombres que más pesan para las regionales de Antioquia 2027

Criterio: personas que podrían **aspirar**, **apadrinar** (dar avales, cuotas o recursos) o **pesar en coaliciones**, o que manejan **la agenda que se disputa** en Antioquia (ver §5 del panorama 04). El orden es aproximado, por peso. Una advertencia general: **todo funcionario nacional que siguió en el cargo después del 31 de octubre de 2026 probablemente quedó inhabilitado para ser candidato a gobernación o alcaldía en octubre de 2027** (regla de los 12 meses; *inferencia*, falta revisar la jurisprudencia para cargos nacionales). Por eso los ministros en ejercicio cuentan aquí como padrinos y no como candidatos.

| # | Nombre | Cargo (gob.) | Por qué importa en Antioquia | Rol probable 2027 |
|---|---|---|---|---|
| 1 | Abelardo de la Espriella | Presidente | Su partido, Defensores, tiene personería y negocia fusionarse con Salvación y aliarse con Creemos (panorama §1) | Padrino; da avales |
| 2 | Alejandro Ordóñez | MinInterior (desde 31-oct) | Ministerio de la relación con partidos y del trámite político con el Congreso; derecha religiosa | Pesa en coaliciones |
| 3 | Carlos Andrés Ríos Puerta | DAPRE; ARN (e) | Exconcejal de Medellín y operador político de Rendón; gerente de campaña ([La Silla](https://www.lasillavacia.com/en-vivo/rios-lafaurie-gomez-y-sandoval-los-nuevos-designados-por-de-la-espriella/)) | Puente Rendón–Casa de Nariño; padrino |
| 4 | Paola Holguín | MinCultura | Exsenadora antioqueña; en junio "no descartaba" la Gobernación (panorama §2.1). Siguió de ministra después de octubre | Padrina. Si es candidata, sería inhabilitada (*inferencia*) |
| 5 | Juliana Gutiérrez | MinDeporte | Hermana de Federico Gutiérrez; cuota de Creemos | Pesa en la alianza Creemos–Defensores para Medellín |
| 6 | Natalia López | MinTrabajo | Segunda cuota de Creemos ([El Colombiano](https://www.elcolombiano.com/negocios/quien-es-natalia-lopez-ministra-trabajo-abelardo-de-la-espriella-DM39350928)) | Señal del peso de Creemos en el gobierno |
| 7 | José Manuel Restrepo | Vicepresidente | Coordina entidades según el Decreto 1373 de 2026 ([El Universal](https://www.eluniversal.com.co/colombia/2026/09/11/que-hara-jose-manuel-restrepo-estas-son-sus-5-nuevas-funciones-como-vicepresidente/)); exrector de la EIA en Envigado | Interlocutor de empresarios paisas (*inferencia*) |
| 8 | Valeria Lafaurie | Gerente/consejera para las Regiones | Fundadora de Defensores; enlace con gobernadores y alcaldes | Reparte la agenda regional; arma listas de Defensores (*inferencia*) |
| 9 | Miguel Gómez Martínez / Nicolás Gómez | MinHacienda / jefe de despacho | Salvación Nacional, en fusión con Defensores. Hacienda propuso la nueva junta de Ecopetrol y responde por las propuestas fiscales de Rendón (panorama §5) | Pesa en coaliciones y en la plata |
| 10 | Elsa Noguera | MinTransporte | Túnel del Toyo, vías 4G y Puerto Antioquia: temas de campaña en Antioquia | Agenda |
| 11 | Ricardo Ayerbe / Juan Camilo Ostos | ANI / INVÍAS | Concesiones 4G de Antioquia y la obra del Toyo | Agenda |
| 12 | María Nohemí Arboleda | MinMinas | Exgerente de XM (Medellín); Hidroituango y minería ilegal en el Bajo Cauca y el Nordeste | Agenda |
| 13 | David Santiago Tamayo | UNGRD | Geólogo de la U. de Antioquia, venía de Sabaneta; maneja la entidad del escándalo de Petro | Agenda; posible ficha técnica |
| 14 | Fray Ricardo Torres | SENA | Exrector de la USTA en Medellín; el SENA tiene presencia en las 9 subregiones | Agenda territorial |
| 15 | Mauricio Tobón | Embajador en México | Exconcejal de Medellín, exgerente del IDEA, excandidato a la Gobernación y cofundador de Minuto30 (medio clave, panorama §6) | Padrino, con influencia en medios. Candidatura poco probable mientras sea embajador (*inferencia*) |
| 16 | Daniel Quintero | Supersalud (Petro, abr.-ago. 2026) | Exalcalde de Medellín; en redes suena para la Alcaldía (rumor, panorama §2.3). Llamado a juicio y con demandas contra su nombramiento ([El Tiempo](https://www.eltiempo.com/justicia/investigacion/sin-experiencia-en-salud-llamado-a-juicio-por-tres-delitos-y-otros-ruidos-del-rencauche-de-quintero-en-la-supersalud-3548328)) | Posible aspirante. Ojo: dejó el cargo nacional en agosto de 2026, menos de 12 meses antes de la elección (inhabilidad por revisar) |
| 17 | Carolina Corcho | Exministra de Salud (Petro) | Hoy senadora; ya tiene perfil (`diana-carolina-corcho-mejia`) | Madrina de la izquierda en Antioquia |
| 18 | Luz María Múnera | Consejera para las Regiones (Petro) | Exconcejal de Medellín; suena para 2027 (rumor, panorama §2.3) | Posible aspirante de la izquierda |
| 19 | Gustavo Petro | Expresidente | El Pacto Histórico cuenta a Medellín como "clave"; prensa: podría aspirar en Barranquilla (panorama §2.3) | Padrino de la izquierda |
| 20 | Iván Velásquez | MinDefensa (Petro) | Medellinense; símbolo de la lucha contra la parapolítica | Referente; sin señales de aspiración |
| 21 | Alejandro Gaviria | MinEducación (Petro) | Formado en Medellín; perfil de centro | Referente del centro; sin señales en Antioquia |
| 22 | Gerardo Vega | ANT (Petro) | Restitución de tierras en Urabá; Forjando Futuros | Posible articulador en Urabá (*inferencia*) |
| 23 | Patricia Tobón Yagarí | UARIV (Petro) | Liderazgo emberá en Antioquia | Posible articulación indígena (*inferencia*) |
| 24 | Diego Mesa | MinMinas (Duque) | Único ministro antioqueño de Duque | Referente técnico de la derecha; sin señales |
| 25 | Jorge Eliécer Laverde | Contralor (2026-2030) | Control fiscal de Hidroituango, el Toyo y regalías | Árbitro: sus hallazgos pueden inhabilitar a candidatos |
| 26 | Gregorio Eljach / Luz Adriana Camargo | Procurador / Fiscal | Investigaciones por participación en política y caso UNGRD (congresistas antioqueños) | Árbitros |

## 5. Escándalos y procesos judiciales relevantes

Ninguno de estos procesos tiene condena firme salvo que se diga lo contrario. Se reporta el **estado**, no la culpa.

**Gobierno Petro**
- **Caso UNGRD** (sobrecostos de carrotanques y presunta compra de apoyos en el Congreso):
  - Los exministros **Ricardo Bonilla** (Hacienda) y **Luis Fernando Velasco** (Interior) fueron acusados ante la Sala de Primera Instancia de la Corte Suprema en abril de 2026. Siguen con medida de aseguramiento, que el tribunal confirmó ([Vanguardia, 2026-04-30](https://www.vanguardia.com/colombia/2026/04/30/caso-ungrd-tribunal-confirmo-prision-para-los-exministros-ricardo-bonilla-y-luis-fernando-velasco/); [El Espectador](https://www.elespectador.com/judicial/fiscalia-llama-a-juicio-a-los-exministros-bonilla-y-velasco-por-caso-de-la-ungrd/)).
  - **Carlos Ramón González** (exDAPRE y exDNI) está asilado en Nicaragua. Interpol no reactivó su circular roja.
  - Los exdirectivos **Olmedo López** y **Sneyder Pinilla** colaboran con la Fiscalía ([Cambio](https://cambiocolombia.com/poder/articulo/2024/3/exconcejal-carlos-carrillo-llega-sera-director-ungrd)).
- **UNGRD y congresistas con nexo antioqueño:**
  - Seis excongresistas van a juicio por cohecho: Wadith Manzur (ya perfilado, `wadith-alberto-manzur-imbett`), Karen Manrique, Liliana Bitar, Juan Pablo Gallo, **Julián Peinado** y Juan Diego Muñoz. La Corte negó anular el llamado a juicio el 21 de octubre de 2026 ([Vanguardia](https://www.vanguardia.com/colombia/2026/10/21/corte-suprema-niega-frenar-juicio-a-wadith-manzur-y-otros-excongresistas-por-caso-ungrd/)).
  - Peinado fue representante liberal por Antioquia. **Su vínculo antioqueño no se verificó en esta sesión.**
  - El panorama 04 cita además una nota de El Colombiano que vincula al exsenador **Carlos Andrés Trujillo** (Itagüí) con el caso UNGRD. **No se verificó aquí.**
- **Ricardo Roa** (Ecopetrol) salió el 30 de julio de 2026. Está imputado por presunta violación de topes de la campaña Petro 2022 y tiene otra investigación por tráfico de influencias ([Portafolio](https://www.portafolio.co/economia/gobierno/ricardo-roa-deja-ecopetrol-este-30-de-julio-en-medio-de-investigaciones-y-controversias-499308)).
- **Daniel Quintero:** está llamado a juicio en un proceso penal de su etapa como alcalde. Hay dos demandas de nulidad contra su nombramiento en la Supersalud y la Procuraduría investiga si participó en política ([El Tiempo](https://www.eltiempo.com/justicia/investigacion/sin-experiencia-en-salud-llamado-a-juicio-por-tres-delitos-y-otros-ruidos-del-rencauche-de-quintero-en-la-supersalud-3548328)).
- **Álvaro Leyva** (canciller) fue suspendido por la Procuraduría por la licitación de pasaportes en 2024 ([Wikipedia, anexo Petro](https://es.wikipedia.org/wiki/Anexo:Gabinete_de_Gustavo_Petro); falta cotejar con la decisión de la Procuraduría).

**Gobierno Duque**
- **Karen Abudinen** (MinTIC) renunció en septiembre de 2021 por el contrato de Centros Poblados ([Wikipedia](https://en.wikipedia.org/wiki/Cabinet_of_Iv%C3%A1n_Duque)). El estado actual de los procesos está **sin verificar**.
- **Guillermo Botero** (MinDefensa) renunció en noviembre de 2019 ante una moción de censura (dato de memoria, **sin fuente enlazada en esta sesión**).

**Gobierno De la Espriella** (polémicas de prensa, no procesos judiciales salvo donde se indique; fuente: [Publimetro](https://www.publimetro.co/noticias/2026/08/03/asi-quedo-el-gabinete-de-abelardo-de-la-espriella-perfiles-controversias-y-alianzas-de-sus-18-ministros/) y [Crónica del Quindío](https://cronicadelquindio.com/actualidad/colombia/mas-de-20-altos-funcionarios-no-alcanzaron-los-100-dias-del-gobierno-de-la-espriella/)):
- **Jaime Andrés Beltrán** (MinVivienda): el Consejo de Estado anuló su elección como alcalde de Bucaramanga en 2025 por doble militancia. Hay investigaciones por el alumbrado público, sin condena.
- **Jorge Eduardo Mora** (MinDefensa): una denuncia de militares por viáticos, sin decisión. Él la rechaza.
- **Indalecio Dangond** (MinAgricultura): la auditoría de Finagro encontró inconsistencias en un crédito y un subsidio estructurados para J. J. Lafaurie.
- **Ana María Vesga** (MinSalud): señalamientos de "puerta giratoria" por venir del gremio de las EPS. No hay inhabilidad declarada.
- **Elsa Noguera** (MinTransporte): su esposo fue condenado en 2007 (Operación Cazador III). No es un proceso contra ella.
- **Iván Cancino** (MinJusticia): exabogado de Lili Pink, investigada por presunto lavado.
- **Salidas por polémica:**
  - DANE: Ricardo Valencia, insubsistente a los 26 días.
  - Colpensiones: Carlos René Montoya, seis días en el cargo.
  - Fondo Milagro: Jaime Uribe, por salarios altos.
  - Coljuegos: Jaime Vives, por dudas sobre su título.
  - ADRES: Iván Humberto Sánchez, insubsistente.
- **Rodrigo Lara** salió de MinInterior después de que el presupuesto de 2027 se expidiera por decreto ([El Espectador](https://www.elespectador.com/politica/asi-se-ha-movido-el-equipo-de-gobierno-entre-salidas-y-pedidos-de-renuncia/)).

## 6. Vacíos y datos dudosos

1. **Faltan los decretos.** Las fechas de Petro y Duque vienen de Wikipedia, y las de De la Espriella de la prensa. Hay que cotejarlas con el Diario Oficial o el SIGEP, sobre todo las 24 filas marcadas "sin verificar".
2. **Contradicciones de fecha:**
   - Ordóñez: decreto del 30 de octubre, asumió el 31 y se posesionó el 4 de noviembre.
   - Viviane Morales: renuncia el 31 de agosto o el 2 de septiembre y aceptación el 15 de septiembre.
   - Supersalud en agosto de 2026: Juan David Duque y Mónica Lombana aparecen como encargados antes de María Andrea Godoy.
   - Supersalud en el gobierno Petro: el anexo superpone a Rubiano (hasta 2026) con Camacho (desde octubre de 2025).
   - Igualdad: Juan Carlos Florián aparece en dos periodos.
3. **Partidos dudosos:**
   - Gobierno Petro: los partidos se infirieron de logos. El de Andrés Camacho ("Comunes") es dudoso.
   - Gobierno actual: Holguín figura como "Independiente" en Wikipedia, pero es exsenadora del CD.
   - Duque: la columna de partido se llenó sin una fuente por persona.
4. **Vínculo con Antioquia incompleto.** No se verificó el lugar de nacimiento de la mayoría de los funcionarios. Casos por revisar: Ana María Vesga Gaviria, María Carolina Restrepo Cañavera (ICBF), Jorge Andrés Zuluaga (DNI), Alejandra Botero (DNP de Duque), María Nohemí Arboleda (nacimiento), Julián Peinado y el municipio de Patricia Tobón Yagarí. Telemedellín habla de **ocho** antioqueños en el gobierno actual; aquí se identificaron siete con fuente.
5. **Entidades no cubiertas o incompletas:**
   - Gobierno Petro: SENA, ICBF, UNP, ANI, INVÍAS y DIAN, además de las embajadas, que solo se cubrieron en parte.
   - Gobierno Duque: entidades en general, superintendencias, DPS, Función Pública, Alto Comisionado de Paz (Ceballos y Restrepo Gómez) y embajadas en EE. UU. (Santos y Pinzón).
   - Gobierno actual: Superservicios, UNP (Didier Blanco no asumió), Aerocivil, consejerías temáticas y la mayoría de las embajadas.
6. **Órganos de control:** las fechas exactas de inicio de Camargo, Eljach, Marín, Penagos y los anteriores están **sin verificar** al día.
7. **Eligibilidad en 2027:** las inhabilidades de exfuncionarios nacionales (Quintero, Holguín y Tobón) son **inferencia**. Hace falta un concepto jurídico, ley 617 de 2000 y la jurisprudencia del Consejo de Estado.
8. **Una URL rara:** la URL `es.wikipedia.org/wiki/Anexo:Gabinete_de_Iván_Duque` hoy muestra el gabinete De la Espriella, por una redirección o un renombre del anexo. Se usó solo para tres datos: el presidente, el DNI y la fecha del DANE. Hay que reemplazarla por la URL estable del anexo.

**Próximo paso sugerido:** crear perfiles (`data/actores/*.json`) para Ríos Puerta, Holguín, Quintero, Tobón Franco, Múnera y Restrepo Abondano, que son los de mayor peso en Antioquia y aún no tienen perfil.
