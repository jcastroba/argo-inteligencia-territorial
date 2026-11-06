# Lote A: filas 1 a 21 de personajes_prototipo.csv (2026-11-06)

**Método**
- Votos 2026, `elegido` y `territorio_base` salen del CSV. Los municipios se cruzaron a códigos DANE con `out/codigos_municipios_antioquia.csv`, sin faltantes.
- SECOP: se consultó SECOP Integrado (`rpmr-utcd`) y SECOP II (`jbjy-vk9h`) por `documento_proveedor` = cédula oficial del MMV. Solo entran coincidencias por cédula.
- También se buscó por nombre exacto. Esas coincidencias no se usaron cuando la cédula no coincidía, por riesgo de homónimos (Daniel Restrepo Carmona tiene 14 contratos de un homónimo; Blanco y Gómez Mosquera tienen 1 y 2).
- Cuentas Claras: no se pudo consultar automáticamente en ningún caso. `financiacion` quedó vacío y hay una nota en `resumen`.
- Fuentes principales: La Silla Vacía (perfiles "Quién es quién" de agosto de 2026), El Colombiano, Cámara y Senado, Universidad del Rosario y SECOP.

| # | Actor | Qué se encontró | Vacíos |
|---|---|---|---|
| 1 | María Eugenia Lopera | Trayectoria completa, la red Bedoya y Prieto, su voto por la reforma a la salud, giras con el ministro de Salud, polémica en la Comisión de Ética y pliego de cargos por Torres del Este | Redes oficiales, detalle de proyectos, donantes |
| 2 | Gregorio Orjuela | Fue concejal de Rionegro y diputado; nulidad de 2024 por la inhabilidad de su hermano; es el hombre de Rendón | Fechas exactas de cargos, redes |
| 3 | Diver Ney Franco | Fue de la UTL de Lopera; Bedoya es su padrino | Muy poca información pública |
| 4 | Germán Blanco | Carrera completa (Wikipedia, Rosario), presidencia de la Cámara, voto contra la pensional, conflicto de interés en la salud | Proyectos, redes |
| 5 | Santiago Montoya | Fue alcalde de Sabaneta; su padrino es el grupo Londoño; cargos de la Procuraduría por el SIGEP; contrato con la CGR en 2024 (alerta de puerta giratoria) | Redes |
| 6 | Camilo Gómez Mosquera | Fue concejal de Envigado y asesor de Plaza Mayor; grupo Londoño y Espinosa | Fechas |
| 7 | Daniel Restrepo Carmona | Heredero de Trujillo, votó a favor de la pensional (sanción del partido), mencionado en la indagación de Invías | Redes |
| 8 | Juliana Gutiérrez | Hermana de Fico; ministra del Deporte de De la Espriella; críticas de nepotismo | Universidades, confirmar la posesión |
| 9 | Jaime Cano | Diputado al que el Consejo de Estado le anuló la curul por doble militancia en 2025; equipo de Trujillo | Formación |
| 10 | Juan Felipe Lemos | Cámara y Senado 2010-2026, cabeza de lista de La U, no elegido | Controversias (no se hallaron), proyectos |
| 11 | Juan Diego Gómez | El Coraje y Valencia Cossio, presidente del Congreso, contratos con la CGR y la CAR en 2024 (alerta de puerta giratoria) | Redes |
| 12 | Luis Carlos Ochoa | Hoja de vida en la Cámara, redes oficiales, contratos de UAN en el Concejo de Medellín (2013-2014) | Posturas, aliados |
| 13 | Néstor David Restrepo Bonnett | Exsacerdote, exsecretario de Educación de Antioquia, segundo en Bello en 2023, aliado de Lopera; contrato con Quibdó en 2015 | Las fuentes no coinciden sobre Educación o Salud, ni en las fechas |
| 14 | Melissa Orrego | Funcionaria de la Alcaldía de Bello, grupo de Óscar Andrés Pérez | Fechas |
| 15 | Jhon Jairo Berrío | Fue alcalde de Donmatías; curul recuperada por la nulidad contra Múnera; pérdida de investidura por la 'vaca' | Resultado del proceso de la 'vaca' |
| 16 | Leonardo Gallego | Representante por el Valle, presidente de la Comisión de Acusaciones, 5 contratos (Gobernación del Valle y AGR) | Cambio y Diario del Sur bloqueados (403); posturas |
| 17 | Juan Camilo Callejas | Fue presidente del Concejo de Bello y diputado; fórmula de Blanco | Muy poca información |
| 18 | Johnnatan Tamayo | Asesor de la UAN de Brisvani Arenas; contrato con la Cámara después de su derrota (agosto de 2026); facción Unión Familia | Formación |
| 19 | Ana Ligia Mora | Diputada, directora de Corantioquia, secretaria de Medio Ambiente de Medellín | Fechas, controversias (no se hallaron) |
| 20 | Nicolás Echeverry | Carrera completa, posturas (entrevista de marzo de 2026), DIAN (lo niega) | Formación |
| 21 | Óscar Darío Pérez | Hoja de vida y redes en la Cámara, votos contra las reformas, Casa Ramos, señalamiento por la DIAN | Detalle de proyectos |

**Pendientes del lote**
- Donantes en Cuentas Claras (2022 y 2026) para los 21.
- Redes oficiales, salvo Ochoa y Pérez, que salen de camara.gov.co.
- Desglose de proyectos en Congreso Visible.
- Contratos de familiares o empresas reportados en prensa: no se hallaron menciones concretas que consultar.
