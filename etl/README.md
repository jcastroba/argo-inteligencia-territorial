# ETL electoral canónico: Antioquia

Python 3, DuckDB, pandas, rapidfuzz y unidecode (`pip install duckdb pandas pyarrow rapidfuzz unidecode python-calamine tabulate`).

```
python etl/run_all.py          # reconstruye todo desde cero (unos 6 min)
python etl/load_<fuente>.py    # recarga una sola fuente (reutiliza el registro de puestos)
python etl/report.py           # regenera partidos.csv y VALIDACION.md
python etl/common.py           # autoprueba de los normalizadores
```

## Fuentes → elecciones

| Script | eleccion_id | Fuente | Nivel |
|---|---|---|---|
| `load_congreso2026_escrutinio.py` | congreso2026 | Senado y Cámara: `data/raw/registraduria/congreso2026/MMV_CONGRESO_2026.zip` (observatorio, escrutinio con corte 2026-07-17). Se lee `mmvESCRUTINIOCongreso2026.zip/MMV_9999.csv` (9,75 GB) en streaming, se verifica el MD5 con `HASH_MMV_9999.txt` y solo se escriben las filas del dep 01 en `data/raw/_work/congreso2026/MMV_9999_dep01.csv`, junto con un agregado nacional (`MMV_9999_nacional_agg.parquet`) para `data/etl_congreso2026.py`. Los nombres salen de `ArchivosBasicos` (CANDIDATOS, PARTIDOS, DIVIPOL). El corte no trae CITREP, así que CITREP sale del MMV 2026-03-14 | mesa |
| `load_mmv2026.py` | consultas2026; congreso2026_marzo (oculta, para comparar cortes) | `EscrutinioPH/Nuevo Reporte/Mmv20260314.csv` (dep 01). Las consultas no vienen en el corte 2026-07-17 | mesa |
| `load_presidencia2026_escrutinio.py` | presidencia2026_1v, _2v (escrutinio); presidencia2026_1v_preconteo, _2v_preconteo (ocultas) | `data/raw/registraduria/presidencia2026/MMV_Presidente{1V,2V}_2026.zip` (observatorio): `_ficheros_MMV_4_MMV_9999_ESCRUTINIO.csv` y `PRE{1v,2v}_MMV_9999_PRECONTEO.txt`; nombres de `ARCHIVOSBASICOS` (CANDIDATOS, PARTIDOS, DIVIPOL); se extraen a `data/raw/_work/presidencia2026` | mesa |
| `load_consultas2025.py` | consultasph2025 | `IvanCepedaDatos/Consultas PH 2025/*.xlsx` (dep 1) | mesa (preconteo) |
| `load_territoriales2023.py` | territoriales2023 | `MMV20231106.csv` (verificado contra `Regionales2023.csv`) | mesa |
| `load_presidencia2022.py` | presidencia2022_1v, _2v | `MMV_NACIONAL_PRESIDENTE_2022_{1v,2v}.csv` | mesa |
| `load_congreso2022.py` | congreso2022, consultaph2022 | `MMV_2022_01_ANTIOQUIA.csv` (UTF-16, se convierte a `data/raw/_work`) y `antioquia_pacto_historico_2022_puestos.csv` | mesa / puesto |
| `load_territoriales2019.py` | territoriales2019 | `data/raw/registraduria/territoriales_2019_antioquia/*.zip` (observatorio) | mesa |
| `load_congreso2018.py` | congreso2018 | datos.gov.co `vkjr-c6fe` (Cámara) y `75f2-fe2s` (Senado); se descargan a `data/raw/_work/congreso2018` | mesa |
| `load_cede.py` | presidencia2018_1v, _2v, territoriales2019_cede (oculta) | CEDE `*.dta.csv` (DANE, coddpto=5) | municipio |

## Salidas

- `data/canon/<eleccion_id>.parquet`: esquema largo canónico (`eleccion_id, fecha, tipo, corporacion, circunscripcion, dane_mun, reg_mun, zona, puesto_reg, puesto_nombre, pid, mesa, comuna_cod, comuna_nombre, partido_cod, partido_nombre, partido_norm, candidato_cod, candidato_nombre, es_persona, votos`). Los códigos 996, 997 y 998 pasan a `VOTOS EN BLANCO`, `VOTOS NULOS` y `VOTOS NO MARCADOS`, y el voto por lista (candidato 0) a `VOTOS POR LA LISTA`; en todos ellos `es_persona=false`.
- `data/canon/puestos.parquet`: registro de pid. Se ancla en Divipole 2026 (`ANT-<dane>-NNNN`, con lat/lng); los puestos que no cruzan reciben un pid nuevo sin coordenadas. `puesto_crosswalk.csv` guarda (eleccion_id, puesto_reg, puesto_nombre, pid, metodo, score) y `unmatched_<eleccion>.csv` lista los pid nuevos.
- `data/canon/partidos.csv`: nombre crudo → `partido_norm`. Las reglas están en `common.PARTY_RULES`: la primera que aplica gana, y un nombre que contiene dos o más partidos se trata como coalición y conserva su propio nombre.
- `data/canon/VALIDACION.md`: totales canon vs fuente, tasas de cruce de pid y comparación mesa vs CEDE.
- `app/public/data/`: `elecciones.json`, `puestos_index.json` y `elecciones/<id>/<corp>/{municipios.json, puestos/<dane>.json, comunas/<dane>.json}`. El formato es el que pidió el frontend: llaves cortas, `c0` = OTROS (agrupa a los candidatos fuera de la lista para que la suma de `v` cuadre) y `pot` solo en 2026 (potencial de Divipole 2026).

## Reglas de codificación

- **Municipio:** el código de la Registraduría `01-XXX` pasa a DANE con `DashboardAnAGain/public/data/reg-to-divipola.json`; los 125 municipios cruzan en todas las elecciones.
- **pid:** el cruce sigue este orden: (1) nombre normalizado exacto dentro del municipio; (2) `token_set_ratio` ≥ 90 dentro del municipio, y de la comuna si ambos lados la traen; (3) mismo código zona-puesto con similitud ≥ 70 (un "PUESTO CABECERA MUNICIPAL" agregado cruza por código); (4) pid nuevo. La asignación es uno a uno dentro de cada elección y elige primero los mejores puntajes. Antes de puntuar se quitan del nombre las palabras genéricas (IE, CER, ESC, SEDE…).
- **Comuna:** se toma de la fuente cuando la trae (2019, 2022, 2023) y, si no, de Divipole 2026 a través del pid. Los corregimientos de Medellín 17–21 se recodifican a 70/80/50/60/90, como en `medellin-comunas.json`.
- **JSON:** Senado y Cámara solo incluyen las circunscripciones nacional y territorial (indígena y afro quedan en el parquet). CITREP es una corporación aparte.
