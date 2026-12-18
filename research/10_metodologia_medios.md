# 10 · Metodología de captación y vinculación de noticias

Implementación: `scripts/medios.py`. Salida: `app/public/data/medios.json`. Corpus: `data/raw/medios.sqlite`
(no versionado). Muestra anotada: `data/out/medios_gold.csv`.

## Problema

Buscar el nombre de un candidato en un agregador devuelve coincidencias sueltas: la búsqueda
`"David Alejandro Toro Ramírez"` traía una nota sobre una explosión en Idlib (Siria). Asignar la noticia al
actor *por la consulta que la trajo* confunde **recuperación** (encontrar notas posibles) con **vinculación**
(decidir que la nota habla de esa persona). La literatura separa las dos etapas.

## Metodología elegida: vinculación de entidades (entity linking) sobre un índice de palabras clave

Es el esquema estándar de *named entity linking* en noticias:

| Etapa | Qué hace aquí | Referencia |
|---|---|---|
| 1. Recuperación | Google News RSS con **expansión de consulta** (nombre completo + forma corta con contexto político/antioqueño) y RSS de medios con resumen (El Colombiano, Minuto30, Telemedellín, La Silla Vacía, El Tiempo Medellín, Caracol, Infobae, Semana). Se acumula en un corpus. | Expansión de consultas: Manning, Raghavan & Schütze, *Introduction to Information Retrieval* (2008), cap. 9 |
| 2. Indexación | Índice invertido SQLite **FTS5** con ranking **BM25** sobre título + resumen, sin tildes. | Robertson & Zaragoza, *The Probabilistic Relevance Framework: BM25 and Beyond* (2009) |
| 3. Generación de candidatos | Por actor, consulta al índice con su **diccionario de alias**: nombre completo, formas estrictas (nombre + primer apellido), apodos de prensa (p. ej. "Fico"), y apellido para el patrón *cargo + apellido*. | Diccionario de superficies: Cucerzan (2007); Shen, Wang & Han, *Entity Linking with a Knowledge Base* (IEEE TKDE, 2015) |
| 4. Desambiguación | Puntaje transparente: fuerza de la mención + contexto propio del actor + medio local. Se vincula solo si supera un umbral calibrado. | Contexto: Bunescu & Paşca (2006), Cucerzan (2007); ambigüedad/"commonness": Milne & Witten, *Learning to Link with Wikipedia* (CIKM 2008) |
| 5. Evaluación | Muestra anotada a mano, estratificada (aceptados y rechazados), con precisión, exhaustividad y F1 por umbral. | Práctica estándar de evaluación en EL (Hachey et al., 2013; Shen et al., 2015) |

Se eligió un modelo de reglas con pesos en lugar de un modelo neuronal (BLINK, REL, ReFinED) porque:
los actores son ~100 figuras regionales casi ausentes de Wikipedia/Wikidata (los enlazadores neuronales
dependen de esa base), el texto disponible es corto (titular y resumen), y el resultado debe ser auditable
para un uso académico y político.

## Puntaje de desambiguación

```
mención   = 1.0 nombre completo | 0.8 forma estricta o alias | 0.7 cargo + apellido ("el gobernador Rendón")
            ×0.8 si aparece solo en el resumen y no en el titular
contexto  = +0.15 si el texto trae vocabulario político, Antioquia/Medellín, el partido o el territorio del actor,
            o el medio es local
local     = +0.10 si el medio es antioqueño
vincular si mención + contexto + local ≥ 0.8
```

Reglas duras:
- **Apellido compartido** por dos o más actores (p. ej. Restrepo) nunca vincula por el patrón cargo + apellido
  (es el criterio de *commonness*: una superficie ambigua no basta sin más evidencia).
- **Homónimos famosos** (Diego Torres, José Luis Marín, Ricardo Jaramillo, Daniel Carvalho) necesitan contexto.
- **Municipios** con nombre ambiguo (Caldas, Bello, Granada…) necesitan "Antioquia"/"Medellín" en el texto
  o provenir de un medio local.

## Resultados

Ver la sección *Evaluación* (se actualiza con `python -I scripts/medios.py --evaluar`).

## Limitaciones

- El titular de Google News no trae cuerpo; las notas que solo dicen "el alcalde" sin nombre se pierden.
- Los RSS de medios guardan solo las últimas ~20–100 notas: el corpus se enriquece corriendo el script a diario.
- La anotación de la muestra la hizo el equipo con asistencia de IA; conviene que una segunda persona
  revise `data/out/medios_gold.csv` (columna `rel`) para medir acuerdo entre anotadores (kappa de Cohen).
- Apodos y homónimos son listas a mano; se amplían cuando la evaluación muestra un falso positivo o negativo.
