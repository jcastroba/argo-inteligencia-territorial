# Progreso: Argo, inteligencia política 2027

Estado vivo del trabajo. Una sesión nueva retoma desde aquí.

## Cómo correr
```
cd app && npm install && npx vite --port 5180      # http://localhost:5180
python -I scripts/build_actores.py                 # data/actores/*.json → app/public/data/actores.json y red.json
node app/src/lib/modelos.test.mjs                  # pruebas de D'Hondt, escenarios y flujos
```

## Hecho (6 nov, hasta ~07:30)
- **App** (React + Vite + D3 + Cytoscape, marca Argo). Ocho vistas sin errores en consola:
  - Mapa: Antioquia → municipio → comuna → puesto, con códigos de 3 letras.
  - Tablero 2027: 57 aspirantes y padrinos.
  - Actores: 63 perfiles con línea de tiempo y píldora para reunión.
  - Red: nodos y camino entre A y B.
  - Contratos: SECOP II en vivo, con alertas.
  - Transferencia: Sankey.
  - Escenarios: familias, alianzas y D'Hondt.
  - Bitácora: 37 rumores precargados, marcados como no verificados.
- **Datos en la app:** Territoriales 2023 (5 corporaciones, por mesa), Congreso 2026, Consultas 2026 y Presidencia 2026 1V/2V.
- **Research:**
  - `01_benchmark_internacional.md`
  - `02_fuentes_datos_api.md`: IDs de SECOP, RUES, Ley 2013, Cuentas Claras 2019 y Congreso Visible.
  - `03_diseno.md`
  - `04_panorama_2027_antioquia.md`
- **Commits:** `40ef337`, `1366f21`.

## En curso al cortar (agentes en segundo plano; su salida queda en disco aunque se corte la sesión)
- **ETL:** Presidencia 2022, Congreso 2022, **Territoriales 2019 por mesa** (ZIP en `data/raw/registraduria/`) y 2018 → `app/public/data/elecciones/`. Verificar `app/public/data/elecciones.json` y `data/canon/VALIDACION.md`.
- **Ideología académica** (V-Party, CHES, PELA, LAPOP) → `app/src/lib/ideologia.json` y `research/05_metodologia_ideologica.md`. **Pendiente:** conectar ese JSON en `app/src/lib/familias.js` (hoy usa reglas provisionales). Los nombres de coalición locales ("POR ANTIOQUIA FIRME") salen grises hasta conectarlo.

## Pendiente
1. Conectar `ideologia.json` en `familias.js` y en el índice territorial.
2. Cuentas Claras: 2019 (`jgra-rz2t`, revisar la escala ×100) y PDF del anexo 6.2B para 2022/2023/2026 → `financiacion` en los perfiles → alerta donante-contratista.
3. Cruces masivos con RUES (`c82u-588k`) y Ley 2013 (`83qu-fqy5`) para la red familiar y empresarial.
4. Congreso Visible: proyectos de ley por congresista.
5. Monitoreo de medios (Google News RSS y GDELT por municipio) y YouTube cuando haya clave.
6. Correr `npx impeccable detect app/` antes de la demo.
7. Llaves de API: `app/.env.local` → `VITE_SOCRATA_APP_TOKEN`; `.env` → `YOUTUBE_API_KEY`, `META_ADS_TOKEN`.
