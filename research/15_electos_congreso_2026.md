# 15 · Electos al Congreso: lista oficial frente a nuestra estimación

Fecha de consulta: 2026-12-10. Archivos: `data/out/congreso2026_electos_oficiales.csv` y `data/out/congreso2022_electos_oficiales.csv`.
Estimación comparada: `data/out/congreso2026_personas.csv`, filas con `elegido=True` (cifra repartidora sobre el escrutinio con corte del 17-jul-2026).

## 1. Fuentes usadas, por orden de autoridad

| Dato | Fuente | Qué aporta |
|---|---|---|
| Declaratoria del Senado 2026-2030 | CNE, Resolución E-3328 del 13-jul-2026 (citada por el Senado: https://www.senado.gov.co/index.php/el-senado/noticias/7464-senadores-electos-reciben-sus-credenciales-oficiales-ante-el-cne) | 103 curules: 100 de circunscripción nacional, 2 indígenas y 1 del Estatuto de la Oposición. **No conseguí el texto de la resolución.** Conseguí su número, su fecha y el reparto. |
| Senadores 2026-2030 posesionados | Directorio oficial: https://www.senado.gov.co/index.php/el-senado/senadores | 102 nombres con partido. Es la base del CSV. |
| Representantes 2026-2030 | Directorio oficial de la Cámara: https://www.camara.gov.co/representantes (datos que trae la página, legislatura 2026-2027) | 17 de Antioquia, curules de paz (CITREP), circunscripción indígena, afro, exterior y oposición |
| Representantes 2022-2026 | El mismo directorio, con el selector de legislatura (2022-2023 a 2025-2026) | 17 de Antioquia más la curul de Comunes, con los cambios año por año |
| Fallo de la curul de Múnera | Consejo de Estado, Sección Quinta: https://www.consejodeestado.gov.co/news/2023/05-Ago-2023.php | Anula en parte el Acuerdo 003 de 2022 del CNE y declara electo a Berrío |
| Respaldo de prensa | La Opinión, La FM, Asuntos Legales, Blu Radio, El Colombiano, El Espectador, Telemedellín, Vanguardia, Diario del Sur | Nombres completos, el caso Manzur, la curul AICO y las curules de paz |
| Bajas y sustitutos 2022-2026 | Wikipedia, Anexo: Congresistas colombianos 2022-2026 | Fechas de alta y de baja. Solo sirve como apoyo y lo confirmé con otras fuentes cuando pude. |

No hubo acceso a la Registraduría para estas listas. El PDF del fallo del Consejo de Estado (csamal.consejodeestado.gov.co) no se pudo bajar porque el certificado de ese sitio está mal configurado.

## 2. Senado 2026-2030: resultado de la comparación

Nuestra estimación tiene 100 electos y la lista oficial de circunscripción nacional también tiene 100. **Los 100 nombres coinciden.**

| Caso | Estimación | Oficial | Explicación |
|---|---|---|---|
| Nadya Georgette Blel Scaff | sí | "Blel Scaf" | Es el mismo nombre. El sitio del Senado escribe un apellido distinto ("Scaf"); la Registraduría y la prensa escriben "Scaff". |
| Wadith Alberto Manzur Imbett (Conservador) | sí | declarado electo, **no posesionado** | Está detenido por el caso UNGRD. El Senado negó su posesión virtual (jul-2026) y la curul quedó como **silla vacía**: no la ocupa el siguiente de la lista. Por eso no aparece en el directorio del Senado. En el CSV figura con nota. |
| Iván Cepeda Castro | no (no se calcula) | curul de oposición | Es la curul del Estatuto de la Oposición por quedar segundo en la presidencial. No sale de la cifra repartidora. |
| Martha Isabel Peralta Epieyú (MAIS) y Jesús Omero Cuasapud Chaspuengal (AICO) | no (no se calcula) | circunscripción indígena | La estimación no cubre la circunscripción indígena. |

Caso dudoso: **la curul de AICO.** La FM y La República nombraron a *José Wilman Tumbo Chepe*. El directorio del Senado, Asuntos Legales y Diario del Sur dan a *Jesús Omero Cuasapud Chaspuengal*. Usé el directorio oficial, que muestra a Cuasapud. Lo más probable es que Tumbo Chepe venga de un listado de preconteo.

En el Senado 2026-2030 no encontré renuncias, pérdidas de investidura ni reemplazos hasta la fecha de consulta. El directorio no marca a nadie como sustituto.

## 3. Cámara por Antioquia 2026-2030

Nuestra estimación tiene 17 electos y el directorio de la Cámara también tiene 17. **Los 17 coinciden** (CD 7, Pacto 3, Liberal 2, Conservador 2, Creemos 2 y la coalición CR-U-Oxígeno-MSN 1). Incluye a los 3 de la lista cerrada del Pacto: Muriel, Estrada y Toro.

Diferencias de rótulo, no de persona:
- El directorio pone a Nataly Vélez Lopera como "Cambio Radical". En la tarjeta electoral fue la coalición CR-LAU-MSN-OXI.
- David Alejandro Toro figura como "Coalición Pacto Histórico" y los otros dos como "Partido Pacto Histórico".

Circunscripciones especiales con territorio antioqueño, que están en el CSV y no en la estimación:
- **CITREP 3, Bajo Cauca y Nordeste:** Javier Eduardo López Díaz. Es 100 % antioqueña. La Silla Vacía e Infobae lo señalan como ficha de Julián Bedoya; es una denuncia de terceros.
- **CITREP 16, Urabá:** Karen Juliana López Salazar (Yo soy Urabá). Es 100 % antioqueña y fue reelegida.
- **CITREP 6, Chocó:** James Hermenegildo Mosquera Torres. **CITREP 13, Sur de Bolívar:** Juan Carlos Vargas Soler. Las dos incluyen municipios de Antioquia, pero no son solo antioqueñas.

El número de cada circunscripción CITREP viene de la prensa. El directorio de la Cámara solo dice "C.I.T.R.E.P" y muestra 15 de las 16 curules de paz. La que falta parece ser la de Arauca, de Karen Manrique, detenida por el caso UNGRD; esto está sin verificar.

## 4. Periodo 2022-2026 (`congreso2022_electos_oficiales.csv`)

**Cámara por Antioquia, 17 curules (18 filas).** Composición declarada por el CNE (Acuerdo 003 de 2022): CD 4, Conservador 3, Liberal 3, Pacto 3, Verde 2, Cambio Radical 1 y Centro Esperanza 1.
- Luz María Múnera (Pacto) salió el 4-ago-2023. El Consejo de Estado anuló su elección por diferencias entre los formularios E-14 y E-24 y dio la curul a Jhon Jairo Berrío (CD), que se posesionó el 12-sep-2023. Las dos personas tienen fila y nota.
- Pedro Baracutao García Ospina (Comunes) aparece con Antioquia en el directorio, pero su curul es la del Acuerdo de Paz y no la territorial. Está marcado `comunes-acuerdo-de-paz`.
- Juan Camilo Londoño (Verde) no aparece en el listado de 2023-2024 del sitio de la Cámara, pero sí en los otros tres años. Causa **sin verificar**; probablemente es un error del sitio.
- Curules de paz con territorio antioqueño: John Jairo González Agudelo (CITREP 3) y Karen Juliana López (CITREP 16) con `base_antioquia=si`; James Mosquera (CITREP 6) y Juan Carlos Vargas Soler (CITREP 13) con `no`.

**Senado con base en Antioquia: 15 filas.** Los 14 nombres de la "bancada antioqueña" de Telemedellín (21-jul-2022), más León Fredy Muñoz, que reemplazó a Humberto de la Calle el 1-feb-2025:
- **Lugar de nacimiento confirmado en Wikipedia:** Isabel Zuleta (Ituango), Piedad Córdoba (Medellín), Paola Holguín (Medellín) y Germán Blanco (Itagüí).
- **Base por trayectoria:** Alex Flórez nació en Cartagena y su carrera política está en Medellín.
- **Lista cerrada:** Zuleta, Flórez y Córdoba llegaron por la lista cerrada del Pacto, sin voto preferente. Para ellos la regla de "la mayor parte de sus votos" no aplica.
- **Piedad Córdoba** murió el 20-ene-2024 y su reemplazo no es de Antioquia.
- **Bancada incompleta:** Telemedellín habla de 15 senadores y nombra 14. El 15.º está sin identificar.
- **Sin cálculo de votos:** no calculé la proporción de votos en Antioquia de cada senador. El proyecto solo tiene votos de Antioquia, no el total nacional por candidato.

## 5. Conclusión para el proyecto

La estimación por cifra repartidora (corte 17-jul) reproduce exactamente a los electos oficiales: 100/100 en el Senado nacional y 17/17 en la Cámara por Antioquia. Para mostrar "congresistas en ejercicio" hay que ajustar tres cosas:
1. Marcar a Manzur como electo no posesionado (silla vacía).
2. Sumar las curules que la cifra repartidora no produce: Cepeda por la oposición, las 2 indígenas y las CITREP de Antioquia.
3. Usar "Scaff" como grafía de Blel.
