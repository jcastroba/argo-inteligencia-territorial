# data/out: Congreso 2026 (Antioquia + nacional)

Fuente: `EscrutinioPH/Nuevo Reporte/Mmv20260314.csv`, el MMV de escrutinio del Congreso del 8 de marzo de 2026, con corte al 14 de marzo. Tiene 10.635.076 filas y 50.084.634 votos, sumando todas las corporaciones.
Para regenerar todo: `python data/etl_congreso2026.py`, que tarda unos 30 s con DuckDB.
`tipo` de cada fila: `persona` (tiene cédula), `lista` (código 00000, voto solo por la lista o lista cerrada), `blanco` (996), `nulo` (997), `no_marcado` (998).

| Archivo | Contenido | Filas |
|---|---|---|
| `congreso2026_antioquia_municipio_candidato.parquet` / `.csv` | Votos por municipio × corporación × circunscripción × partido × candidato, solo para `departamentoCodigo='01'`. Incluye Senado, Cámara (territorial, afro e indígena), Consultas y CITREP | 56.755 (125 municipios, 6.371.759 votos) |
| `congreso2026_antioquia_puesto.parquet` | Lo mismo a nivel de puesto. `puesto_key = mun-zona-puesto`, más nombre, comuna y `n_mesas` | 293.505 (1.282 puestos) |
| `top_por_municipio_antioquia_2026.csv` | Para cada municipio: la persona más votada en Senado y en Cámara, con `pct_validos` (validos = personas + listas + blanco) y `pct_total`. Además trae `partido_mas_votado` (votos de lista + preferentes) | 250 (125 × 2) |
| `top5_nacional_senado_2026.csv` | Las 5 personas más votadas del Senado en todo el país | 5 |
| `top5_nacional_camara_2026.csv` | Las 5 personas más votadas de la Cámara, sumando todos los departamentos | 5 |
| `personajes_prototipo.csv` | Unión deduplicada (cédula + corporación) del top por municipio y los dos top 5 nacionales: votos en Antioquia y nacionales, municipios donde gana, y `rank_en_lista`, `curules_lista` y `elegido` | 42 (26 elegidos) |

## Cómo se calcula `elegido`
Se aplica la cifra repartidora (D'Hondt) sobre este mismo MMV:
- **Senado nacional:** 100 curules y umbral del 3 % de los votos válidos. El reparto queda así: PH 25, CD 17, Liberal 13, Alianza por Colombia 11, Conservador 10, La U 9, CR-ALMA 7, Ahora Colombia 5 y Salvación Nacional 3.
- **Cámara territorial:** umbral del 50 % del cociente electoral (30 % donde hay 2 curules o menos). Solo se calculó para los departamentos que aparecen en la lista: Antioquia (17 curules), Bogotá (18), Bolívar (6) y Córdoba (5). En Antioquia el reparto es CD 7, PH 3, Creemos 2, Liberal 2, Conservador 2 y CR-LAU-MSN-OXI 1, igual que en `EscrutinioPH/Curules_Cifra_Repartidora_Antioquia_2026.xlsx`.
- En las listas con voto preferente quedan elegidos los N candidatos con más votos dentro de la lista. Es un cálculo propio, no la declaratoria del CNE: los cupos de cierre de lista pueden cambiar con el escrutinio final. La prensa coincide en los casos cercanos: Lemos, Blanco, J. D. Gómez y Giraldo quedan fuera.

## Advertencias
- **Listas cerradas:** PH Senado (4,4 M de votos), CD Senado (3,0 M), PH Cámara Antioquia y otras listas menores no tienen filas por persona. En 75 de los 125 municipios, el partido más votado al Senado no es el partido de la persona más votada (en Cámara, 37). Por eso conviene leer `partido_mas_votado` junto al "ganador" persona. Los elegidos de las listas cerradas, como la bancada del PH y el CD en el Senado, no están en `personajes_prototipo`.
- En la fuente hay nombres sin la Ñ, por ejemplo `DANIEL FELIPE BRICEO MONTES` (debe ser Briceño). La llave confiable es la cédula.
- Los votos de Cámara de Antioquia en `personajes` suman las circunscripciones territorial, afro e indígena. La columna `circunscripcion` indica cuál aplica.
