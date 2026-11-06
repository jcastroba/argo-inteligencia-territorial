# 07 · Clasificación ideológica de coaliciones y grupos significativos (territoriales 2019 y 2023)

Fecha: 2026-11-06. Desarrolla la regla R4 de `05_metodologia_ideologica.md`. El resultado está en `data/out/clasificacion_firmas.csv`, con una fila por etiqueta y candidato (o por lista, en concejo y asamblea).

## Problema

En las elecciones locales de Antioquia, la mayoría de candidatos a alcaldía se inscribe por coalición o por firmas (GSC), con etiquetas que son lemas: «BELLO NOS UNE», «RIONEGRO NOS UNE», «TOLA PRIMERO LA GENTE». Con las reglas de partido, el 35,8 % de los votos a alcaldía de 2019 y el 42,4 % de los de 2023 quedaban sin score.

## Alcance

Por orden de prioridad: (1) ganador y segundo de cada uno de los 125 municipios cuando su etiqueta no tiene score, primero 2023 y luego 2019; (2) candidatos a gobernación sin score; (3) listas a concejo y asamblea sin score con 3.000 votos o más en Antioquia. En total salen 294 filas objetivo. Las listas al Congreso (SOMOS, ESTAMOS LISTAS, ALMA…) **no se trabajaron** en esta ronda.

## Método (columna `metodo`)

1. **aval_coalicion.** Se toman los partidos que dieron aval o coaval a la candidatura y el score es la **media simple** de sus scores en `ideologia.json`. Los partidos sin score (AICO, ADA, Gente en Movimiento) se listan en `avalistas`, pero no entran en la media. Las fuentes fueron:
   - **Programas de gobierno 2019** que los candidatos radicaron y que publica Confecoop Antioquia (`confecoopantioquia.coop/.../2019/planes-de-gobierno/<subregión>/pg-<municipio>-20-23.pdf`). Es fuente primaria: el formato oficial trae el campo «Partido, movimiento o GSC que lo avala». Confianza **alta**.
   - **IFM Noticias, «Así quedaron las alcaldías en Antioquia» (2023)**. Lista los partidos avalistas de los 125 alcaldes electos. Es un agregador secundario, así que la confianza es **media**. Se contrastó con prensa en Bello, Caucasia y Apartadó.
   - Prensa por municipio: El Colombiano, El Espectador y Telemedellín. Se marcó **alta** cuando la nota enumera los avales.
2. **militancia.** Se usó cuando el candidato aparece en otra elección (territoriales 2019/2023 o Congreso 2018/2022/2026) bajo un partido con score. El cruce se hizo por nombre completo sobre `data/canon/*.parquet`, en el mismo municipio para concejo y alcaldía. El score es el de ese partido o coalición. Confianza **media** si fue candidato a alcaldía o figura con aval explícito en la elección contigua, y **baja** si solo fue candidato a concejo o a Cámara con pocos votos, o si hay un salto temporal largo. Los cruces dudosos se descartaron, como homónimos parciales («Santiago Montoya Montoya» frente a «Santiago León Montoya») o un candidato distinto con el mismo nombre («Mauricio Tobón»).
3. **respaldo_publico.** Alianza pública con un partido documentada en prensa o en un fallo judicial. Solo se usó para el GSC «Itagüí Somos Todos», aliado estructural del Partido Conservador.
4. **sin_evidencia.** Familia `independiente` y score vacío. La `nota` distingue tres casos:
   - se buscó y no hay aval verificable (por ejemplo, programa con «avalado por GSC» y ningún partido, o candidatura solo por firmas);
   - es un partido con personería y sin score (AICO, ADA, GEM, ADA-concejo), que debe puntuarse en `ideologia.json` y no por lista;
   - **pendiente: no investigado en esta ronda**.

**Familia.** Si todos los avalistas con score pertenecen a la misma familia, se conserva esa familia. Si no, se asigna por tramos del score: ≤ −0,45 progresista; ≤ −0,10 verde; ≤ 0,20 centro; ≤ 0,60 centroderecha; ≤ 0,75 conservador; > 0,75 derecha. El score es la medida que debe usarse en los cálculos; la familia solo sirve para el color en la app.

## Resultados

| | Filas |
|---|---|
| aval_coalicion, confianza alta | 25 |
| aval_coalicion, confianza media | 71 |
| militancia, confianza media | 20 |
| militancia, confianza baja | 23 |
| respaldo_publico, confianza media | 2 |
| sin_evidencia (buscado o partido sin score) | 37 |
| sin_evidencia, pendiente | 116 |
| **Total** | **294** |

Cobertura: porcentaje de votos a alcaldía con score, sin contar el agregado «c0».

| Elección | Antes | Después |
|---|---|---|
| Alcaldía 2019 | 64,2 % | **77,7 %** |
| Alcaldía 2023 | 57,6 % | **83,3 %** |
| Gobernación 2019 | 86,9 % | 89,6 % (Palau, Polo) |
| Gobernación 2023 | 95,6 % | 95,6 % (Tobón y Halaby siguen sin score) |

Casos destacados:

- **Bello 2023.** «Bello nos une» (L. González) = CD + CR + Renaciente + Creemos + AICO → +0,415. «Bello en serio» (N. Restrepo) = PL + PCC + ADA + GEM → +0,384 (El Espectador).
- **Rionegro.** «Rionegro nos une» (J. Rivas, 2023) = CD + U + PCC + MSN + Creemos → +0,615. «Tola primero la gente» (F. Valencia, 2023) = AV + CR + D&C + PL + NL + MIRA + ASI → +0,137. Es decir, la oposición a Rivas no era de izquierda: era una coalición amplia de centro.
- **Apartadó 2023.** H. Rangel = PL + U + AV + ASI + MAIS + Renaciente → −0,139. Es uno de los pocos casos de centroizquierda.
- **Medellín/Antioquia 2023.** «Medellín te pertenece» y «Antioquia te pertenece» = CJL + NL + NFD (+ MSN en la Asamblea) → +0,556 y +0,595.
- La mayoría de las coaliciones municipales son alianzas transversales de PL, PCC, CR, U y CD. Su score cae entre +0,2 y +0,6. Las alianzas con AV, ASI, MAIS o Partido Demócrata bajan el score hacia el centro.

## Límites

- IFM se basa en el preconteo: en La Estrella y San Juan de Urabá da como ganador a quien quedó segundo en el escrutinio. En Bello solo nombra al CD, aunque la coalición era de cinco partidos (se corrigió con El Espectador). Sus avales pueden estar incompletos.
- La media simple trata igual al aval principal y a los coavales. No pondera el peso de cada partido en la campaña.
- La militancia supone continuidad ideológica entre elecciones. Es débil en los saltos de partido (por ejemplo, de CD en 2019 a una coalición con AV en 2023) y cuando se imputa la coalición de la elección siguiente.
- Los programas de 2019 solo existen para los ganadores. Los segundos de 2019 dependen de la militancia.
- Quedan 116 filas pendientes, casi todas segundos de municipios pequeños y listas a concejo de entre 3.000 y 15.000 votos (GSC de Medellín 2019, «Juntos» en Bello, Itagüí, Rionegro y Apartadó en 2023, AICO y ADA). La búsqueda web (ventana de EE. UU.) rindió poco para municipios pequeños. El siguiente paso es consultar los formularios E-6 o las resoluciones de inscripción de la Registraduría y los programas de 2023, si Confecoop los publicó.
- Las listas al Congreso sin score no se trabajaron.
- Este archivo no modifica `ideologia.json`. Para usarlo en la app hay que cargar `clasificacion_firmas.csv` por par (elección, municipio, etiqueta, candidato), y no por regex de etiqueta, porque lemas como «UNIDOS POR EL CAMBIO» se repiten en varios municipios con avales distintos.
