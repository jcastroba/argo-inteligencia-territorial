# Progreso: Argo, inteligencia política 2027

Estado vivo del trabajo. Cualquier sesión nueva retoma desde aquí.

## Objetivo
Tablero de inteligencia política para las regionales 2027, empezando por Antioquia, en tres capas:
- **Territorio:** resultados históricos 2019–2026 y fuerza progresista/conservadora.
- **Actores:** perfil, línea de tiempo, red, contratos SECOP y financiación de campaña (Cuentas Claras).
- **Escenarios:** transferencia de votos, simulador y bitácora de inteligencia.

Auditoría del usuario: **6 nov 2026, 12:00**.

## Reglas de datos (no negociables)
- Se perfila **solo a figuras públicas** (electos, candidatos, aspirantes, funcionarios) con **fuentes públicas citadas**.
- Los familiares y terceros entran **solo si aparecen en registros públicos** vinculados a la figura (SECOP, Cuentas Claras, RUES, declaraciones de la Ley 2013).
- Rumores y datos extraoficiales van a la **Bitácora**, siempre con la etiqueta `no verificado`, su fuente y la fecha. Nunca se muestran como hechos ni se publican.
- Los "patrones extraños" son **alertas para revisar**, no acusaciones.
- Fuera del sistema: InfoVotantes, bases de simpatizantes y contactos (Ley 1581).
- La app es interna y local (no se publica).

## Agentes lanzados (6 nov, 03:40)
- [ ] Benchmark internacional → `research/01_benchmark_internacional.md`
- [ ] Fuentes y API (SECOP, Cuentas Claras, observatorio 2019, Congreso) → `research/02_fuentes_datos_api.md`
- [ ] Top congresistas 2026 por municipio y nacional → `data/out/personajes_prototipo.csv`
- [ ] Diseño, marca Argo y códigos de municipios → `research/03_diseno.md`, `data/out/codigos_municipios_antioquia.csv`

## Siguiente
1. ETL electoral 2019 (todas las corporaciones), 2022, 2023, 2025 y 2026 → esquema canónico (ver CONTEXTO.md §3–4).
2. App: fork de DashboardAnAGain (React + Vite + D3) más el grafo de nodos.
3. Perfiles de actores con SECOP y Cuentas Claras.
