# 09 · Validación de los modelos electorales

Fecha: 2026-11-07. Alcance: curules (`scripts/hitos.py`, `dhondt` de `app/src/lib/modelos.js`), transferencia de votos (vista Transferencia) y escenarios (vista Escenarios).
Pruebas: `python -I scripts/hitos.py --test` y `node app/src/lib/modelos.test.mjs`.

## 1. Curules frente a los resultados oficiales

### Reglas aplicadas (y de dónde salen)
| Regla | Fuente | Antes | Ahora |
|---|---|---|---|
| Cifra repartidora (D'Hondt) entre las listas que superan el umbral | Art. 263 C.P. (AL 02/2015) | sí | sí |
| Umbral del 50 % del cociente en Cámara, Asamblea y Concejo; cociente = votos válidos (listas + blanco) / curules | Art. 263 C.P. | sí (en `modelos.js` sin blanco) | sí; `dhondt` de la app acepta `blancos` |
| Si ninguna lista supera el umbral, compiten todas | Art. 263 C.P. | no | sí (Python y JS) |
| Circunscripciones de 2 curules: cociente con umbral del 30 % | Art. 263 C.P. | no aplica en Antioquia (Cámara 17, Asamblea 26, concejos ≥ 7) | igual |
| **Segundo a alcaldía o gobernación ocupa una curul**, que no se suma: la cifra repartidora reparte N-1 | Art. 112 C.P. y Ley 1909 de 2018, art. 25 (Estatuto de la Oposición) | **no** | **sí**, con lista de quienes la rechazaron (`RECHAZAN_SEGUNDO`) |
| Tamaño del Concejo | Ley 136 de 1994, art. 22 (por población) | inferido de la lista más larga, **redondeando hacia abajo** (una lista de 12 daba 11 curules, imposible) | lista más larga de 2019 o 2023 y el **menor tamaño legal ≥** esa lista (Ley 1475 de 2011, art. 28: una lista no puede tener más candidatos que curules) |
| Orden dentro de la lista | voto preferente | votos preferentes | igual; las listas cerradas no traen orden en los datos y quedan sin nombre |

El segundo puesto de la Cámara (fórmula vicepresidencial) es nacional y no afecta a Antioquia.

### Tasa de acierto
Partidos = curules por partido que coinciden; nombres = electos en listas con voto preferente que coinciden.

| Corporación | Fuente oficial o de referencia | Partidos antes | Partidos ahora | Nombres antes | Nombres ahora | Notas |
|---|---|---|---|---|---|---|
| Cámara Antioquia 2022 | Declaratoria del CNE (15-07-2022) | 17/17 | 17/17 | 14/14 | 14/14 | 3 de lista cerrada del Pacto (Toro, Boreal, Múnera). En 2023 el Consejo de Estado anuló la curul de Múnera y se la dio a Berrío (CD): frente a esa composición final, 16/17 |
| Cámara Antioquia 2026 | Valora Analitik, El Espectador (escrutinio) | 17/17 | 17/17 | 14/14 | 14/14 | 3 de lista cerrada del Pacto (Muriel, Estrada, Toro) |
| Asamblea 2019 | Minuto30 (preliminar), Telemedellín (Guerra desplaza a Correa), perfil de Guerra | 25/26 | **26/26** | 25/26 | **26/26** | Andrés Guerra (CD, segundo a la Gobernación) aceptó; sale el 5.º conservador (Jorge Alonso Correa) |
| Asamblea 2023 | Directorio oficial asambleadeantioquia.gov.co (2026) | 26/26 | 26/26 | 25/25 | 25/25 | Luis Pérez rechazó la curul. El directorio ya muestra reemplazos (Orjuela anulado, Bedoya renunció, Cano a la Cámara) en la misma lista. 1 de lista cerrada del Pacto (Manuel María García) |
| Concejo Medellín 2019 | Plan Estratégico 2020-2023 del Concejo (lista de los 21) | 20/21 | **21/21** | 19/20 | **20/20** | Antes sobraba Ricardo Yepes (CR-MIRA) y faltaba Alfredo Ramos (CD, segundo). 1 de lista cerrada (Dora Saldarriaga, Estamos Listas) |
| Concejo Medellín 2023 | Valora Analitik (lista de los 21) | 20/21 | **21/21** | 19/20 | **20/20** | Antes Creemos 8 (sobraba Camila Gaviria); oficial Creemos 7 + Upegui (segundo). 1 de lista cerrada (José Luis Marín, Pacto) |
| Concejo Envigado 2023 | Directorio concejoenvigado.gov.co con partido (2026) | 16/17 | **17/17** | — | — | Antes Cambio Radical 1; oficial CD 6 con Jhony Vélez (segundo). Nombres no comparables: el directorio ya tiene reemplazos |
| Concejo Itagüí y Bello 2023 | El Colombiano (renuncia de León Mario Bedoya); aviso judicial (Néstor David Restrepo, concejal electo de Bello) | — | — | — | — | Solo confirman que el segundo a la alcaldía ocupó curul, como predice la regla nueva. No hay lista oficial de 2023 con partido |

**Total verificable: partidos 141/145 (97,2 %) → 145/145 (100 %); nombres en listas abiertas 116/119 (97,5 %) → 119/119 (100 %).** Los 9 electos de listas cerradas no se pueden nombrar con estos datos.

Cambios en el resto del departamento: 250 concejos (125 × 2) aplican ahora la curul del segundo, y 9 concejos cambian de tamaño (Nariño y Amalfi en 2019; Valdivia, El Retiro, Mutatá, Cocorná, Pueblorrico, Remedios y Santo Domingo en 2023).

### Fuentes
- Constitución, art. 263: https://www.constitucioncolombia.com/titulo-9/capitulo-1/articulo-263
- Cámara 2026: https://www.valoraanalitik.com/lista-camara-elegidos-2026-2030-colombia/ · https://www.elespectador.com/colombia/medellin/asi-quedo-la-camara-de-representantes-por-antioquia-solo-cuatro-lograron-conservar-su-curul/
- Cámara 2022: https://www.publimetro.co/noticias/2022/03/14/asi-queda-la-bancada-antioquena-para-los-proximos-cuatro-anos-en-el-congreso-de-la-republica/ (preconteo) · https://www.noticiasrcn.com/colombia/luz-maria-munera-se-quedo-con-la-curul-de-la-camara-424284 (CNE) · https://www.consejodeestado.gov.co/news/2023/05-Ago-2023.php (nulidad parcial)
- Asamblea 2019: https://www.minuto30.com/?p=911156 · https://telemedellin.tv/?p=60273
- Asamblea 2023: https://asambleadeantioquia.gov.co/diputados/ · https://www.valoraanalitik.com/luis-perez-no-acepta-asamblea-antioquia-demanda-rendon/
- Concejo Medellín: https://www.concejodemedellin.gov.co/wp-content/uploads/2023/08/Plan-estrategico-2020-2023-Original_compressed.pdf · https://www.valoraanalitik.com/?p=328647
- Concejo Envigado: https://www.concejoenvigado.gov.co/corporacion/concejales-actuales/
- Concejo Itagüí: https://concejodeitagui.gov.co/directorio-de-concejales/ · https://www.elcolombiano.com/antioquia/renuncia-leon-mario-bedoya-concejo-itagui-elecciones-2027-itagui-IM35823964
- Concejo Bello: https://portalhistorico.ramajudicial.gov.co/documents/2187574/165944555/AvisoComunidad202400001.pdf/f2d97598-f094-4558-a6ff-cd46d965c6f8

## 2. Transferencia de votos (inferencia ecológica)

**Antes:** `estimarFlujos` suponía que en cada puesto los votantes se mezclan al azar (independencia). Eso reparte los votos de cada candidato según el resultado del puesto, así que en zonas mixtas todo parece ir a todos. Ejemplo sintético (en las pruebas): con transferencias reales del 90 % y 20 %, devuelve una mezcla a más de 15 puntos de la verdad.

**Ahora:** `inferenciaEcologica` (en `modelos.js`, corre en el navegador en menos de 1 s con unos 1.300 puestos):
1. **Matriz de transferencia común β** (filas = origen, sumando 1), estimada por máxima verosimilitud con EM. Los votos de destino de cada puesto son multinomiales con probabilidades `a_u · β`. Es el modelo de Goodman con las cotas lógicas incorporadas (sin proporciones negativas ni mayores que 1).
2. **Tabla por puesto**: se parte de `a_ui · β_ij` y se ajusta por IPF a los dos totales del puesto. Luego se suma.
3. **Cotas de Duncan y Davis** por celda y puesto, sumadas: el rango que cualquier método coherente con los datos tiene que respetar.
4. **Diagnósticos**: cobertura (votos de origen en puestos comunes) y desajuste (votos de destino que β no logra ubicar; alto = la transferencia varía entre lugares).

**Validación con datos reales** (puestos de Antioquia, top 6 + otros + blanco/nulo). Fuera de muestra: se ajusta β con la mitad de los puestos y se predice el resultado de destino de la otra mitad.

| Par | Puestos | Cobertura | Desajuste | Error fuera de muestra (EI / media departamental) |
|---|---|---|---|---|
| Presidencia 2026 1V → 2V | 1.279 | 100 % | 1,4 % | 1,1 pp / 7,0 pp |
| Presidencia 2022 2V → 2026 2V | 910 | 86,6 % | 3,4 % | 2,8 pp / 7,4 pp |
| Senado 2026 → Presidencia 2026 1V | 1.275 | 99,5 % | 7,0 % | 2,0 pp / 5,0 pp |

Lecturas que la validación sostiene: Petro 2022 → Cepeda 2026 en 93 % (el método ingenuo daba 37 %), Valencia 1V → De la Espriella 2V en 99 % (68 %) y Fajardo 1V → Cepeda 66 % y De la Espriella 20 %. Para Fajardo las cotas van de 0 a 100 %: la cifra depende por completo del modelo, y la vista lo muestra.

**En la app** (Transferencia.jsx): el Sankey usa EI. La tabla muestra, junto al porcentaje, el **rango posible**, y el pie de página indica puestos comunes, cobertura y desajuste. El método ingenuo queda en `modelos.js` solo como referencia de las pruebas.

## 3. Escenarios

Revisión de `aplicar`:
- **Error corregido:** el swing se sumaba y después se renormalizaba todo, así que +10 puntos a una familia con 50 % daban +4,5. Ahora la familia movida cambia exactamente lo indicado y las familias sin control propio absorben la diferencia en proporción a su peso (hay prueba).
- Alianzas: transfieren una fracción de los votos antes del swing. Es correcto como supuesto, pero en la práctica nunca se transfiere el 100 %.
- Participación: escala todo por igual. No modela participación diferencial por familia.
- Curules del escenario: cifra repartidora por familia, no por lista; la nota de la vista lo aclara e incluye la curul del segundo.

**Prueba hacia atrás** (`backtestSwing`): proyecta la elección anterior del mismo tipo con la variación departamental real, aplicada igual en cada municipio. Mide el error absoluto medio por familia presente y municipio, y el acierto de la familia ganadora. La vista Escenarios lo calcula en vivo para la elección elegida y lo presenta como margen de lectura.

| Proyección (125 municipios) | Error con swing | Sin swing | Acierto de ganador |
|---|---|---|---|
| Presidencia 1V 2022 → 2026 | 3,2 pp | 18,6 pp | 90 % |
| Senado 2022 → 2026 | 4,4 pp | 7,4 pp | 70 % |
| Cámara 2022 → 2026 | 6,4 pp | 8,7 pp | 54 % |
| Cámara 2018 → 2022 | 6,7 pp | 6,9 pp | 54 % |
| Asamblea 2019 → 2023 | 5,4 pp | 5,1 pp | 44 % |
| Concejo 2019 → 2023 | 7,0 pp | 7,1 pp | 39 % |
| Alcaldía 2019 → 2023 | 20,2 pp | 21,9 pp | 34 % |

Conclusión: el swing uniforme sirve para presidencia y Senado. En territoriales no mejora a "todo igual que antes", porque los cambios son locales (candidatos y coaliciones distintos en cada municipio). Los escenarios municipales de alcaldía deben leerse como ilustración, no como pronóstico.

## 4. Límites que quedan
- **Listas cerradas**: 9 curules verificadas sin nombre (no está el orden de inscripción en los datos). Mejora posible: cargar el formulario E-6 de inscripción.
- **Curul del segundo**: se supone aceptada salvo los rechazos conocidos (solo Luis Pérez 2023). En municipios pequeños no hay forma de saberlo sin las declaratorias (formularios E-26) de cada concejo.
- **Tamaño del Concejo**: si ningún partido llenó la lista, el tamaño sale corto. La fuente correcta es la población DANE con la tabla de la Ley 136, art. 22.
- **Decisiones posteriores** (nulidades del Consejo de Estado, pérdidas de investidura, renuncias) no se modelan: el modelo reproduce la declaratoria, no la composición actual.
- **EI**: β es igual en todos los puestos. Si la transferencia cambia mucho entre lugares (desajuste alto), la cifra puntual pierde valor y solo valen las cotas. Opciones mejores: hacer EI por subregión o un RxC bayesiano jerárquico (ei.MD.bayes, fuera del navegador). La diferencia de participación se reparte por igual, porque falta el potencial electoral por puesto para tratar la abstención como una categoría más. En alcaldías, mezclar municipios con candidatos distintos no tiene sentido: hay que filtrar un municipio.
- **Swing**: no modela participación diferencial ni efectos de candidato. La banda es el error histórico, no un intervalo probabilístico.
