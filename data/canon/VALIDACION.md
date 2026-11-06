# Validación del ETL canónico (Antioquia)

Generado por `etl/report.py`. Totales en votos (incluyen blanco, nulos y no marcados). `match` = % de puestos de la elección con pid anclado (exacto/fuzzy/código) en vez de pid nuevo.

| Elección | Tipo | Nivel | Filas | Votos canon | Votos fuente | Dif | Mun | Puestos | exacto | fuzzy | código | nuevo | match |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| congreso2018 | escrutinio | mesa | 1.285.403 | 4.178.936 | 4.178.936 | 0 | 125 | 1036 | 525 |  | 459 | 52 | 95.0% |
| presidencia2018_1v | escrutinio | municipio | 1.374 | 2.615.238 | 2.615.238 | 0 | 125 | — |  |  |  |  | — |
| presidencia2018_2v | escrutinio | municipio | 625 | 2.590.536 | 2.590.536 | 0 | 125 | — |  |  |  |  | — |
| territoriales2019 | escrutinio | mesa | 2.029.182 | 11.478.853 | 11.478.853 | 0 | 125 | 1120 | 602 | 80 | 407 | 31 | 97.2% |
| territoriales2019_cede | escrutinio | municipio | 35.307 | 10.443.790 | 10.443.790 | 0 | 125 | — |  |  |  |  | — |
| congreso2022 | escrutinio | mesa | 1.346.671 | 4.552.625 | 4.552.625 | 0 | 125 | 1141 | 632 | 85 | 416 | 8 | 99.3% |
| consultaph2022 | preconteo | puesto | 5.661 | 406.070 | 406.070 | 0 | 125 | 1160 | 676 |  | 484 |  | 100.0% |
| presidencia2022_1v | escrutinio | mesa | 97.181 | 2.878.506 | 2.878.506 | 0 | 125 | 1159 | 621 |  | 483 | 55 | 95.2% |
| presidencia2022_2v | escrutinio | mesa | 53.525 | 2.901.016 | 2.901.016 | 0 | 125 | 1159 | 676 |  | 483 |  | 100.0% |
| territoriales2023 | escrutinio | mesa | 2.319.702 | 12.837.663 | 12.837.663 | 0 | 125 | 1202 | 517 | 95 | 402 | 188 | 84.4% |
| consultasph2025 | preconteo | mesa | 88.726 | 432.825 | 432.825 | 0 | 125 | 1267 | 1084 |  | 171 | 12 | 99.1% |
| congreso2026 | escrutinio | mesa | 1.257.601 | 5.014.846 | 5.014.846 | 0 | 125 | 1282 | 1281 |  | 1 |  | 100.0% |
| congreso2026_marzo | escrutinio | mesa | 1.257.244 | 5.013.447 | 5.013.447 | 0 | 125 | 1282 | 1281 |  | 1 |  | 100.0% |
| consultas2026 | escrutinio | mesa | 171.385 | 1.358.312 | 1.358.312 | 0 | 125 | 1282 | 1281 |  | 1 |  | 100.0% |
| presidencia2026_1v | escrutinio | mesa | 126.013 | 3.210.392 | 3.210.392 | 0 | 125 | 1280 | 1273 |  | 3 | 4 | 99.7% |
| presidencia2026_1v_preconteo | preconteo | mesa | 127.286 | 3.209.520 | 3.209.520 | 0 | 125 | 1280 | 1277 |  | 3 |  | 100.0% |
| presidencia2026_2v | escrutinio | mesa | 62.124 | 3.429.230 | 3.429.230 | 0 | 125 | 1280 | 1277 |  | 3 |  | 100.0% |
| presidencia2026_2v_preconteo | preconteo | mesa | 62.083 | 3.429.094 | 3.429.094 | 0 | 125 | 1280 | 1277 |  | 3 |  | 100.0% |

## Totales por fuente y notas

**congreso2018**: datos.gov.co vkjr-c6fe (camara) = 2.090.665; datos.gov.co 75f2-fe2s (senado) = 2.088.271
- Sin códigos en la fuente: municipio por nombre; candidato_cod solo para especiales y lista (0).
- CEDE 2018 municipal (cross-check): Senado 2.088.271, Cámara 2.094.381.
- Por corporación: camara/afro 39.985; camara/indigena 31.418; camara/territorial 2.019.262; senado/indigena 52.927; senado/nacional 2.035.344

**presidencia2018_1v**: CEDE presidente = 2.615.238
- Nivel municipio (CEDE). Lista con codigo_lista=0 -> voto por la lista.
- Por corporación: presidente/nacional 2.615.238

**presidencia2018_2v**: CEDE presidente = 2.590.536
- Nivel municipio (CEDE). Lista con codigo_lista=0 -> voto por la lista.
- Por corporación: presidente/nacional 2.590.536

**territoriales2019**: MMV_2019_01 gobernador = 2.612.049; MMV_2019_01 asamblea = 2.568.188; MMV_2019_01 alcalde = 2.645.642; MMV_2019_01 concejo = 2.617.911; MMV_2019_01 jal = 1.035.063
- CSV rejects: 0
- Por corporación: alcalde/municipal 2.645.642; asamblea/departamental 2.568.188; concejo/municipal 2.617.911; gobernador/departamental 2.612.049; jal/jal 1.035.063

**territoriales2019_cede**: CEDE gobernador = 2.612.049; CEDE asamblea = 2.568.188; CEDE alcalde = 2.645.642; CEDE concejo = 2.617.911
- Nivel municipio (CEDE). Lista con codigo_lista=0 -> voto por la lista.
- Por corporación: alcalde/municipal 2.645.642; asamblea/departamental 2.568.188; concejo/municipal 2.617.911; gobernador/departamental 2.612.049

**congreso2022**: MMV_2022_01 camara = 2.241.401; MMV_2022_01 citrep = 55.514; MMV_2022_01 senado = 2.255.710
- CSV rejects: 0
- Por corporación: camara/afro 58.798; camara/indigena 17.842; camara/territorial 2.164.761; citrep/citrep 55.514; senado/indigena 23.502; senado/nacional 2.232.208

**consultaph2022**: votant (suma por puesto) = 406.070
- Preconteo por puesto (sin mesa). Municipios pequeños vienen agregados en 'PUESTO CABECERA MUNICIPAL'.
- Por corporación: consulta/nacional 406.070

**presidencia2022_1v**: MMV_NACIONAL_PRESIDENTE_2022_1v DEP=01 = 2.878.506
- Por corporación: presidente/nacional 2.878.506

**presidencia2022_2v**: MMV_NACIONAL_PRESIDENTE_2022_2v DEP=01 = 2.901.016
- Por corporación: presidente/nacional 2.901.016

**territoriales2023**: MMV20231106 gobernador = 2.878.448; MMV20231106 asamblea = 2.828.183; MMV20231106 alcalde = 2.933.751; MMV20231106 concejo = 2.896.360; MMV20231106 jal = 1.300.921; Regionales2023.csv gobernador = 2.878.448; Regionales2023.csv asamblea = 2.828.212; Regionales2023.csv alcalde = 2.933.751; Regionales2023.csv concejo = 2.896.157; Regionales2023.csv jal = 1.300.921
- CSV rejects (DuckDB quote-aware parser): 0
- Regionales2023.csv (observatorio, 2024) differs slightly from MMV20231106 in Asamblea (+29) and Concejo (-203): later escrutinio updates.
- Por corporación: alcalde/municipal 2.933.751; asamblea/departamental 2.828.183; concejo/municipal 2.896.360; gobernador/departamental 2.878.448; jal/jal 1.300.921

**consultasph2025**: MMV-PRESIDENTE_CONSULTAS2025.xlsx = 145.630; MMV_PRECONTEO_CONGRESO_CONSULTAS2025.xlsx = 143.216; MMV_PRECONTEO_CAMARA_CONSULTAS2025.xlsx = 143.979
- Preconteo. Las tres consultas comparten partido PACTO HISTÓRICO (codpar 51-54 en la fuente).
- Por corporación: camara/territorial 143.979; consulta/nacional 145.630; senado/nacional 143.216

**congreso2026**: Escrutinio MMV 2026-07-17 camara (dep 01) = 2.464.469; Escrutinio MMV 2026-07-17 senado (dep 01) = 2.476.553; MMV 2026-03-14 citrep (dep 01) = 73.824
- Senado y Cámara: congreso2026/MMV_CONGRESO_2026.zip :: mmvESCRUTINIOCongreso2026.zip/MMV_9999.csv (corte 2026-07-17; MD5 verificado con HASH_MMV_9999.txt). Nombres de ArchivosBasicos (CANDIDATOS, PARTIDOS, DIVIPOL).
- CITREP no viene en el corte 2026-07-17 (solo Senado y Cámara): sale del MMV 2026-03-14. Las consultas (consultas2026) tampoco.
- El corte 2026-03-14 de Senado/Cámara queda como congreso2026_marzo (oculto) para comparar.
- Por corporación: camara/afro 43.918; camara/indigena 6.976; camara/territorial 2.413.575; citrep/citrep 73.824; senado/indigena 10.859; senado/nacional 2.465.694

**congreso2026_marzo**: MMV2026 camara = 2.463.389; MMV2026 citrep = 73.824; MMV2026 senado = 2.476.234
- Por corporación: camara/afro 43.880; camara/indigena 6.967; camara/territorial 2.412.542; citrep/citrep 73.824; senado/indigena 10.850; senado/nacional 2.465.384

**consultas2026**: MMV2026 consulta = 1.358.312
- Consultas: corporación 'consulta', partido = nombre de la consulta. Las 3 consultas se votaron en tarjetas separadas.
- Por corporación: consulta/nacional 1.358.312

**presidencia2026_1v**: Escrutinio MMV 1V (dep 01) = 3.210.392
- Fuente: presidencia2026/MMV_Presidente1V_2026.zip :: _ficheros_MMV_4_MMV_9999_ESCRUTINIO.csv (MD5 verificado con el HASH del zip).
- Carlos Caicedo y Luis Gilberto Murillo tienen 0 votos en el escrutinio (sí suman en el preconteo).
- Por corporación: presidente/nacional 3.210.392

**presidencia2026_1v_preconteo**: Preconteo MMV 1V (dep 01) = 3.209.520
- Fuente: presidencia2026/MMV_Presidente1V_2026.zip :: PRE1v_MMV_9999_PRECONTEO.txt (MD5 verificado con el HASH del zip).
- Carlos Caicedo y Luis Gilberto Murillo tienen 0 votos en el escrutinio (sí suman en el preconteo).
- Por corporación: presidente/nacional 3.209.520

**presidencia2026_2v**: Escrutinio MMV 2V (dep 01) = 3.429.230
- Fuente: presidencia2026/MMV_Presidente2V_2026.zip :: _ficheros_MMV_4_MMV_9999_ESCRUTINIO.csv (MD5 verificado con el HASH del zip).
- Nulos/no marcados: el escrutinio trae nulos 30.970 y no marcados 4.983; el preconteo oficial PRE2v trae 30.969 / 5.080. La versión anterior (xlsx detalle_nacional_presidencia_mesas, columnas Pre_) los traía invertidos (5.080 / 30.969).
- Por corporación: presidente/nacional 3.429.230

**presidencia2026_2v_preconteo**: Preconteo MMV 2V (dep 01) = 3.429.094
- Fuente: presidencia2026/MMV_Presidente2V_2026.zip :: PRE2v_MMV_9999_PRECONTEO.txt (MD5 verificado con el HASH del zip).
- Nulos/no marcados: el escrutinio trae nulos 30.970 y no marcados 4.983; el preconteo oficial PRE2v trae 30.969 / 5.080. La versión anterior (xlsx detalle_nacional_presidencia_mesas, columnas Pre_) los traía invertidos (5.080 / 30.969).
- Por corporación: presidente/nacional 3.429.094

## Mesa vs CEDE (municipio a municipio)

| eleccion_id       | corporacion   |   mesa_total |   cede_total |   municipios_igual |   municipios_|dif|>1% |
|:------------------|:--------------|-------------:|-------------:|-------------------:|----------------------:|
| congreso2018      | camara        |      2090665 |      2094381 |                  5 |                     2 |
| congreso2018      | senado        |      2088271 |      2088271 |                125 |                     0 |
| territoriales2019 | alcalde       |      2645642 |      2645642 |                125 |                     0 |
| territoriales2019 | asamblea      |      2568188 |      2568188 |                125 |                     0 |
| territoriales2019 | concejo       |      2617911 |      2617911 |                125 |                     0 |
| territoriales2019 | gobernador    |      2612049 |      2612049 |                123 |                     0 |

## Preconteo vs escrutinio 2026 (Presidencia)

Ambos cortes salen de los zips MMV del observatorio (`PRE{1v,2v}_MMV_9999_PRECONTEO.txt` vs `_ficheros_MMV_4_MMV_9999_ESCRUTINIO.csv`) y comparten códigos de candidato. `dif` = escrutinio − preconteo. Los parquets `presidencia2026_{1v,2v}_preconteo` quedan fuera del catálogo del frontend.

### 1V: diferencia por candidato

| candidato                         |   preconteo |   escrutinio |   dif |    dif_% |
|:----------------------------------|------------:|-------------:|------:|---------:|
| ABELARDO DE LA ESPRIELLA          |     1723406 |      1725297 |  1891 |    0.11  |
| IVÁN CEPEDA CASTRO                |      805652 |       806959 |  1307 |    0.162 |
| PALOMA VALENCIA LASERNA           |      294322 |       294557 |   235 |    0.08  |
| SERGIO FAJARDO VALDERRAMA         |      225072 |       225181 |   109 |    0.048 |
| VOTOS EN BLANCO                   |       60539 |        60490 |   -49 |   -0.081 |
| VOTOS NULOS                       |       31097 |        31045 |   -52 |   -0.167 |
| RAÚL SANTIAGO BOTERO JARAMILLO    |       30271 |        30107 |  -164 |   -0.542 |
| CLAUDIA LÓPEZ                     |       13482 |        13065 |  -417 |   -3.093 |
| VOTOS NO MARCADOS                 |        8187 |         9906 |  1719 |   20.997 |
| MIGUEL URIBE LONDOÑO              |        4414 |         4355 |   -59 |   -1.337 |
| ÓSCAR MAURICIO LIZCANO ARANGO     |        4542 |         4271 |  -271 |   -5.967 |
| SONDRA MACOLLINS GARVIN PINTO     |        2783 |         2711 |   -72 |   -2.587 |
| ROY LEONARDO BARRERAS MONTEALEGRE |        1948 |         1843 |  -105 |   -5.39  |
| GUSTAVO MATAMOROS CAMACHO         |         755 |          605 |  -150 |  -19.868 |
| LUIS GILBERTO MURILLO URRUTIA     |        1768 |            0 | -1768 | -100     |
| CARLOS EDUARDO CAICEDO OMAR       |        1282 |            0 | -1282 | -100     |
| TOTAL                             |     3209520 |      3210392 |   872 |    0.027 |

### 1V: top 10 municipios por diferencia absoluta (`abs_dif` = Σ |dif| de cada candidato y voto especial)

|   dane_mun | municipio   |   preconteo |   escrutinio |   dif |   abs_dif |
|-----------:|:------------|------------:|-------------:|------:|----------:|
|      05001 | MEDELLIN    |     1241123 |      1240183 |  -940 |      2624 |
|      05360 | ITAGUI      |      163596 |       164062 |   466 |       866 |
|      05088 | BELLO       |      228294 |       228165 |  -129 |       863 |
|      05837 | TURBO       |       44598 |        45292 |   694 |       826 |
|      05045 | APARTADO    |       54916 |        55301 |   385 |       591 |
|      05615 | RIONEGRO    |      100692 |       100829 |   137 |       413 |
|      05380 | LA ESTRELLA |       42562 |        42640 |    78 |       316 |
|      05697 | SANTUARIO   |       22139 |        22384 |   245 |       301 |
|      05266 | ENVIGADO    |      164295 |       164309 |    14 |       288 |
|      05212 | COPACABANA  |       46373 |        46497 |   124 |       264 |

### 2V: diferencia por candidato

| candidato                |   preconteo |   escrutinio |   dif |   dif_% |
|:-------------------------|------------:|-------------:|------:|--------:|
| ABELARDO DE LA ESPRIELLA |     2185834 |      2186826 |   992 |   0.045 |
| IVÁN CEPEDA CASTRO       |     1133681 |      1132893 |  -788 |  -0.07  |
| VOTOS EN BLANCO          |       73530 |        73558 |    28 |   0.038 |
| VOTOS NULOS              |       30969 |        30970 |     1 |   0.003 |
| VOTOS NO MARCADOS        |        5080 |         4983 |   -97 |  -1.909 |
| TOTAL                    |     3429094 |      3429230 |   136 |   0.004 |

### 2V: top 10 municipios por diferencia absoluta (`abs_dif` = Σ |dif| de cada candidato y voto especial)

|   dane_mun | municipio   |   preconteo |   escrutinio |   dif |   abs_dif |
|-----------:|:------------|------------:|-------------:|------:|----------:|
|      05001 | MEDELLIN    |     1283039 |      1283036 |    -3 |      1047 |
|      05360 | ITAGUI      |      169903 |       170112 |   209 |       237 |
|      05088 | BELLO       |      239132 |       239123 |    -9 |       203 |
|      05266 | ENVIGADO    |      166653 |       166675 |    22 |       188 |
|      05045 | APARTADO    |       63034 |        63002 |   -32 |       168 |
|      05440 | MARINILLA   |       39781 |        39677 |  -104 |       104 |
|      05129 | CALDAS      |       49444 |        49546 |   102 |       102 |
|      05306 | GIRALDO     |        3329 |         3229 |  -100 |       100 |
|      05212 | COPACABANA  |       48462 |        48462 |     0 |        76 |
|      05604 | REMEDIOS    |       11415 |        11354 |   -61 |        61 |

## Congreso 2026: corte 14-mar vs 17-jul

`congreso2026` (Senado y Cámara) sale del escrutinio MMV 2026-07-17 del observatorio; `congreso2026_marzo` (oculto) es el MMV 2026-03-14. Se cruzan por código (corporación, circunscripción, partido, candidato); `dif` = 17-jul − 14-mar. CITREP y las consultas no vienen en el corte 17-jul y siguen en el 14-mar, así que no se comparan.

### Totales por corporación (Antioquia)

| corporacion   | circunscripcion   |   14-mar |   17-jul |   dif |   dif_% |   dif blanco |   dif nulos |   dif no marcados |
|:--------------|:------------------|---------:|---------:|------:|--------:|-------------:|------------:|------------------:|
| camara        | afro              |    43880 |    43918 |    38 |   0.087 |            4 |           1 |                 2 |
| camara        | indigena          |     6967 |     6976 |     9 |   0.129 |            0 |           1 |                 5 |
| camara        | territorial       |  2412542 |  2413575 |  1033 |   0.043 |           15 |          59 |                51 |
| senado        | indigena          |    10850 |    10859 |     9 |   0.083 |            0 |           2 |                99 |
| senado        | nacional          |  2465384 |  2465694 |   310 |   0.013 |           17 |          52 |                45 |
| TOTAL         |                   |  4939623 |  4941022 |  1399 |   0.028 |           36 |         115 |               202 |

### Top 15 candidatos y listas por cambio absoluto de votos (Antioquia)

| corporacion   | circunscripcion   | candidato                          | partido                |   14-mar |   17-jul |   dif |
|:--------------|:------------------|:-----------------------------------|:-----------------------|---------:|---------:|------:|
| senado        | nacional          | LISTA PACTO HISTÓRICO              | PACTO HISTÓRICO        |   394013 |   394174 |   161 |
| camara        | territorial       | LISTA PACTO HISTÓRICO              | PACTO HISTÓRICO        |   398296 |   398447 |   151 |
| senado        | nacional          | DANIEL RESTREPO CARMONA            | PARTIDO CONSERVADOR    |    62766 |    62618 |  -148 |
| camara        | territorial       | YURI MARCELA EUSSE TOBON           | AHORA COLOMBIA         |    25338 |    25458 |   120 |
| senado        | indigena          | LISTA CABILDO INDIGENA TEVIS       | CABILDO INDIGENA TEVIS |       98 |        0 |   -98 |
| senado        | nacional          | MANUEL ANTONIO VIRGUEZ PIRAQUIVE   | AHORA COLOMBIA         |    23673 |    23757 |    84 |
| senado        | nacional          | JUAN FELIPE LEMOS URIBE            | PARTIDO DE LA U        |    35203 |    35279 |    76 |
| camara        | territorial       | LUIS CARLOS OCHOA TOBON            | PARTIDO LIBERAL        |    32067 |    32141 |    74 |
| senado        | nacional          | ANA PAOLA GARCIA SOTO              | PARTIDO DE LA U        |    10357 |    10420 |    63 |
| camara        | territorial       | CAMILO ANDRES GOMEZ MOSQUERA       | PARTIDO LIBERAL        |    73726 |    73786 |    60 |
| senado        | nacional          | WADITH ALBERTO MANZUR IMBETT       | PARTIDO CONSERVADOR    |     4104 |     4045 |   -59 |
| senado        | nacional          | LEONARDO DE JESUS GALLEGO ARROYAVE | PARTIDO LIBERAL        |    17375 |    17430 |    55 |
| camara        | territorial       | JOSE GREGORIO ORJUELA PEREZ        | CENTRO DEMOCRÁTICO     |    94727 |    94782 |    55 |
| senado        | nacional          | LISTA CENTRO DEMOCRÁTICO           | CENTRO DEMOCRÁTICO     |   750138 |   750184 |    46 |
| senado        | nacional          | OLGA MILENA FLOREZ SIERRA          | FRENTE AMPLIO UNITARIO |     2558 |     2515 |   -43 |

### Cambios de ganador por municipio

Candidato más votado (voto preferente) y lista más votada (preferente + voto por la lista) en Senado nacional y Cámara territorial.

- Ningún municipio cambia de candidato ni de lista ganadora entre los dos cortes.

## Registro de puestos (pid)

- 1636 pids: 1280 anclados en Divipole 2026 (con lat/lng) y 356 nuevos (sin coordenadas; puesto que ya no existe en 2026 o no cruzó).
- Nuevos por elección que los creó: territoriales2023 188, presidencia2022_1v 55, congreso2018 52, territoriales2019 31, consultasph2025 12, congreso2022 8, congreso2026 6, presidencia2026_1v 4
- Detalle: `puesto_crosswalk.csv`; pendientes de revisión manual: `unmatched_<eleccion>.csv`.
- Advertencia: el paso 'código' (mismo zona-puesto, similitud ≥ 70) puede unir puestos distintos entre ciclos de Divipole; revisar los de score 70–80 en el crosswalk.
