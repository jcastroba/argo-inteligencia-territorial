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
| congreso2026 | escrutinio | mesa | 1.257.244 | 5.013.447 | 5.013.447 | 0 | 125 | 1282 | 1275 |  | 1 | 6 | 99.5% |
| consultas2026 | escrutinio | mesa | 171.385 | 1.358.312 | 1.358.312 | 0 | 125 | 1282 | 1281 |  | 1 |  | 100.0% |
| presidencia2026_1v | preconteo | mesa | 127.286 | 3.209.520 | 3.209.520 | 0 | 125 | 1280 | 1278 |  |  | 2 | 99.8% |
| presidencia2026_2v | preconteo | mesa | 62.083 | 3.429.094 | 3.429.094 | 0 | 125 | 1280 | 1273 |  | 3 | 4 | 99.7% |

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

**congreso2026**: MMV2026 camara = 2.463.389; MMV2026 citrep = 73.824; MMV2026 senado = 2.476.234
- Por corporación: camara/afro 43.880; camara/indigena 6.967; camara/territorial 2.412.542; citrep/citrep 73.824; senado/indigena 10.850; senado/nacional 2.465.384

**consultas2026**: MMV2026 consulta = 1.358.312
- Consultas: corporación 'consulta', partido = nombre de la consulta. Las 3 consultas se votaron en tarjetas separadas.
- Por corporación: consulta/nacional 1.358.312

**presidencia2026_1v**: MUNICIPIOS_1VA2026 total_votos_urna = 3.209.520; DEPARTAMENTOS_1VA2026 (01) = 3.209.520
- Encabezados de candidatos del CSV por mesa están desplazados; se reasignaron contra MUNICIPIOS_1VA2026 (coincidencia exacta en los 125 municipios).
- Claudia López no tiene columna: votos = total_votos_urna - suma del resto (cuadra exacto por municipio).
- Por corporación: presidente/nacional 3.209.520

**presidencia2026_2v**: xlsx Pre_* (Antioquia) = 3.429.094
- Preconteo (columnas Pre_). Nulos (5.080) < no marcados (30.969): revisar si la fuente invierte esas dos columnas.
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

## Registro de puestos (pid)

- 1638 pids: 1280 anclados en Divipole 2026 (con lat/lng) y 358 nuevos (sin coordenadas; puesto que ya no existe en 2026 o no cruzó).
- Nuevos por elección que los creó: territoriales2023 188, presidencia2022_1v 55, congreso2018 52, territoriales2019 31, consultasph2025 12, congreso2022 8, congreso2026 6, presidencia2026_2v 4, presidencia2026_1v 2
- Detalle: `puesto_crosswalk.csv`; pendientes de revisión manual: `unmatched_<eleccion>.csv`.
- Advertencia: el paso 'código' (mismo zona-puesto, similitud ≥ 70) puede unir puestos distintos entre ciclos de Divipole; revisar los de score 70–80 en el crosswalk.
