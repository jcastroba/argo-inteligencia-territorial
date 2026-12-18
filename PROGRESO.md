# Progreso: Argo, inteligencia política 2027

Estado vivo del trabajo. Una sesión nueva retoma desde aquí.

## Cómo correr
```
cd app && npm install && npx vite --port 5180      # http://localhost:5180
# Perfiles (en este orden):
python -I scripts/congreso_actores.py              # Congreso 2026 (escrutinio + lista oficial) → perfiles base; corte MIN_ANT = 2.600 votos
python -I scripts/sigep.py                         # cargos SIGEP/Ley 2013 y sanciones SIRI por cédula (--dry: simulación)
python -I scripts/vida_digital.py                  # redes y seguidores: data/out/vida_digital/lote*.json → perfiles
python -I scripts/tildes.py                        # tildes en nombres que la Registraduría da sin ellas
python -I scripts/build_actores.py                 # data/actores/*.json → app/public/data/actores.json, red.json, meta.json (sin cédulas)
python etl/run_all.py                              # ETL electoral completo (~6 min) → data/canon + app/public/data/elecciones
python -I scripts/medios.py                        # monitoreo de medios (~25 min) → app/public/data/medios.json
python scripts/ideologia_partidos.py --cobertura   # puntajes ideológicos → app/src/lib/ideologia.json
python -I scripts/fotos.py                         # fotos y logos (Commons; si falta, Senado/Cámara/Asamblea/partidos) → app/public/fotos
python -I scripts/aplicar_clasificacion.py         # coaliciones/firmas por municipio (research/07) → archivos de elección (run_all.py ya lo llama)
python -I scripts/hitos.py                         # hitos territoriales 2018-2026 → app/public/data/hitos/<dane>.json (--test: autoprueba)
node app/src/lib/modelos.test.mjs                  # pruebas de D'Hondt, escenarios y flujos
```

## Hecho
**Datos electorales:** 14 elecciones de 2018 a 2026, de Antioquia, en mesa, puesto, comuna y municipio. Cada total cuadra con su fuente (`data/canon/VALIDACION.md`).
- Congreso: 2018, 2022, 2026.
- Presidencia: 2018 (por municipio), 2022 y 2026 (1V y 2V).
- Territoriales: 2019 y 2023, con Gobernación, Asamblea, Alcaldía, Concejo y JAL.
- Consultas: PH 2022, PH 2025, interpartidistas 2026.
- ID estable de puesto (`pid`) entre años: 1.283 puestos con coordenadas más 358 históricos. Cruce del 84 al 100% según la elección.

**App** (React, D3 y Cytoscape, marca Argo, revisada con Impeccable: quedan 2 hallazgos, ambos de marca):

| Vista | Qué responde |
|---|---|
| Mapa | Recorrido Antioquia → municipio → comuna → puesto, con códigos de 3 letras. Métricas: ganador, partido, balance ideológico, participación y % de un candidato. Panel de medios por municipio |
| Tablero 2027 | 57 aspirantes y padrinos (declarada, mencionada o rumor de prensa), con fuente y fecha |
| Actores | 63 perfiles: línea de tiempo, base electoral (mapa), posturas, contratos, alertas, medios y píldora para reunión. Incluye matriz de posturas actores × temas |
| Red | Grafo de personas, partidos, empresas y entidades. Camino entre A y B. Vínculos no verificados de la Bitácora, ocultos por defecto |
| Contratos | SECOP II en vivo, con alertas (posible fraccionamiento, adición alta, donante contratista) |
| Transferencia | Sankey entre dos elecciones, por municipio o por puesto |
| Escenarios | Variación por familia, alianzas, participación y curules por cifra repartidora |
| Bitácora | Notas y rumores (37 precargados, no verificados), con exportar e importar JSON |

**Research** (`research/`):
- 01 benchmark internacional
- 02 fuentes y API probadas
- 03 sistema de diseño
- 04 panorama 2027
- 05 metodología ideológica (CHES-LA, PREPPS, V-Party; validada con PELA y LAPOP)

## Perfiles y vida digital (2026-12-10)
- **240 actores**: 124 congresistas 2026-2030 (lista oficial post escrutinio: E-3328 del CNE y listados del Senado y la Cámara), 76 candidatos no electos con 2.600 votos o más en Antioquia, 14 funcionarios nacionales con vínculo con Antioquia (Duque, Petro, De la Espriella) 12 figuras clave (Petro, De la Espriella, Rendón, Uribe, Federico Gutiérrez y otros) y los perfiles regionales anteriores.
- Todos con resumen; 233 con trayectoria, 158 con formación, 200 con redes (@usuario) y 184 con cifra de seguidores. 26 sin información pública adicional (marcados en `nota`).
- **Cédulas:** son públicas (PEP), pero solo se usan internamente. Todo el relacionamiento (actores, entidades, cargos, contratos, donantes) se hace por cédula o NIT; noticias y redes, por nombre. La web nunca muestra una cédula como texto (`sin_cedulas` en build_actores.py); sí puede ir dentro de enlaces a SECOP o Cuentas Claras.
- **Redes:** solo fuentes gratuitas. Las cifras de X vienen de un espejo gratuito (api.vxtwitter.com) y se marcan «no oficial». Instagram y YouTube redondean sus cifras. Análisis de publicaciones a fondo: requiere API de pago o la Meta Content Library (pedirla con afiliación universitaria).
- Research nuevo: 11 SIGEP, 12 gobierno nacional, 13 GitHub y redes, 14 estrategia 2027, 15 electos Congreso 2026.

## Cruce donantes 2019 → contratistas (hecho)
- 845 donantes de campañas 2019 en Antioquia aparecen después como contratistas del Estado.
- Patrón fuerte: 85 donantes con 302 contratos por $18.321 M, firmados con la entidad que gobernaba el candidato que apoyaron y durante su periodo.
- Dónde verlo: vista Contratos y alertas en los perfiles. Método en `research/06_donantes_contratistas.md`; script en `scripts/donantes_contratistas.py`.
- 2023 no fue posible: no hay dataset abierto. Hay que pedirlo al CNE con un derecho de petición.

## Calidad de datos 2026 (prioridad del usuario)
- Presidencia 2026 1V y 2V: escrutinio oficial, con partidos oficiales. La inversión de nulos y no marcados de la 2V, corregida.
- Congreso 2026, Senado y Cámara: escrutinio con corte del 17 de julio de 2026. Frente al corte del 14 de marzo, +1.399 votos y ningún ganador municipal cambia. CITREP y las consultas 2026 siguen con el corte de marzo, porque el corte de julio no las incluye.
- D'Hondt propio del Senado con el corte de julio: La U pasa de 9 a 8 curules y Salvación Nacional de 3 a 4. Ninguno de los perfilados cambia. No es la declaratoria oficial.

## Problemas conocidos
- **Presidencia 2026 1V:** Murillo y Caicedo tienen 0 votos en el escrutinio aunque sumaron votos en el preconteo. Así viene de la fuente.
- **Puestos:** las equivalencias entre años con puntaje 70–80 en `puesto_crosswalk.csv` merecen revisión manual.
- **Medios:** el conteo de nombres comunes (Diego Torres, Juan Espinal) está inflado por homónimos, y las figuras nacionales salen dominadas por noticias de fuera de Antioquia.
- **Ideología:** revisión del 2026-11-06 en research/05 §8 (reglas corregidas; Coalición Colombia, Somos, ASI, ALMA y otras con puntaje). Coaliciones y grupos por firmas clasificados por municipio con avales, militancia o respaldo público (research/07, `data/out/clasificacion_firmas.csv`): votos de alcaldía con puntaje del 57,6% al 83,3% en 2023 y del 64,2% al 77,7% en 2019. Quedan 116 filas sin investigar (casi todas segundos lugares de municipios pequeños y listas a concejo). Sin puntaje por evidencia contradictoria: Romper el Sistema, Gente en Movimiento, AICO, ADA, PRE y Tú Puedes/El Parche. Si menos del 60% de los votos está clasificado, el territorio queda sin etiqueta.
- **Hitos:** las curules del Concejo, la Cámara y la Asamblea salen de la cifra repartidora propia, no de la declaratoria oficial. El Senado solo cuenta actores perfilados. La prensa solo tiene 2026.
- **Fotos:** 107 de 471 nodos y aspirantes (87 personas). Primero Wikimedia Commons (licencia libre); si falta, retrato oficial del Senado, la Cámara o la Asamblea de Antioquia, o logo de la web del partido, para uso académico con la fuente en `fotos.json` y en el pie de foto. El emparejamiento descarta homónimos, choques de apellido y nodos compuestos. Sin foto: Manzur (no figura en el listado del Senado) y la mayoría de familiares, contratistas y concejales (el Concejo de Medellín no asocia nombres a sus fotos).
- **Bitácora:** vive en el navegador (localStorage). Hay que exportar el JSON como respaldo.

## Pendiente
0. Revisar a mano `data/out/sigep_revision.csv` (3 perfiles) y las identidades dudosas de redes marcadas «probable». Las 24 fechas «sin verificar» de `data/out/gobierno_nacional.csv` contra el Diario Oficial.
1. Cuentas Claras 2022/2023/2026 (anexo 6.2B en PDF) → donantes en todos los perfiles.
2. RUES (`c82u-588k`) y declaraciones de la Ley 2013 (`83qu-fqy5`) → red familiar y empresarial.
3. Congreso Visible → proyectos de ley por congresista.
4. Meta Ad Library y YouTube cuando estén las llaves (`.env`).
5. Llevar la Bitácora a un almacenamiento compartido si la usa más de un analista.
