# Lote B: bitácora (2026-11-06)

## Alcance
- **(a)** Filas 22-42 de `data/out/personajes_prototipo.csv`: 21 JSON. Los votos y el campo `elegido` salen del CSV (MMV de escrutinio).
- **(b)** Elegidos de listas cerradas por Antioquia: 11 JSON más, agregados a `data/out/personajes_extra_listas_cerradas.csv` (archivo nuevo con encabezado).
  - CD Senado (5): Esteban Quintero, Hernán Cadavid, Juan Espinal, Julia Correa, María Clara Posada.
  - PH Senado (3): Carolina Corcho, Isabel Zuleta, Kamelia Zuluaga.
  - PH Cámara Antioquia (3): Hernán Muriel, Luz Verónica Estrada, Alejandro Toro.
  - Fuentes: El Colombiano, "Antioquia no tenía menos de 12 senadores..." (12-mar-2026), y "lista completa tras el fin de los escrutinios" (30-mar-2026, CNE sin cambios en Antioquia).
  - Los otros 3 senadores antioqueños (Lopera, Montoya y Daniel Restrepo) ya estaban en `personajes_prototipo.csv`, así que no se duplicaron.

## Método
- **SECOP:** consultas a Socrata sin token. Para (a) se cruzó por cédula en `jbjy-vk9h` (SECOP II) y en `rpmr-utcd` (SECOP Integrado). Para (b) no hay cédula, así que se cruzó por nombre exacto y cada contrato quedó marcado como "posible homónimo". Se guardan hasta 10 contratos, priorizando la entidad relevante (Buenavista para Ana Paola García, Soledad para Pulgar) y luego el valor.
- **Exclusiones SECOP:** dos filas con otro contratista (Yoanina Arrazola y Cristhian Cano, ruido del dataset). En Isabel Zuleta se descartaron todos: son contratos de una abogada homónima, con uno de enero de 2026, cuando ella ya era senadora.
- **Cuentas Claras:** en datos.gov.co solo existe el dataset de ingresos de 2019 (`jgra-rz2t`). Los donantes de 2022 y 2026 no se pudieron recuperar públicamente, por eso `financiacion` queda vacío en todos los perfiles, con nota.
- **Campo extra `nota`:** cada JSON trae este campo, que no está en el esquema, para registrar la limitación de Cuentas Claras, que las listas cerradas no tienen votos individuales y que las redes no fueron verificadas.
- **`electoral.votos`:** en listas cerradas es `null`.
- **Redes:** solo se cargó el X de Hernán Muriel (@Hernan_MurielP, según Vanguardia). El resto queda vacío porque no se verificaron cuentas oficiales.

## Hallazgos (alertas)
- **Ana Paola García Soto** (media): 9 contratos con la Alcaldía de Buenavista (2012-2020, $404 M). 6 de ellos, por $224 M, caen en años en que la prensa ubica como alcalde a Félix Gutiérrez Córdoba, a quien La Silla Vacía identifica como su esposo. En total tiene 31 contratos con 9 alcaldías, por $1.451 M. Además, la Procuraduría abrió en 2023 una indagación por presunta compra de votos.
- **Yessid Pulgar Daza** (media): 11 contratos con EDUMAS e IMTTRASOL de Soledad (2020-2023, $145 M). Soledad es el fortín del clan Pulgar; su hermano Eduardo fue condenado por intentar sobornar a un juez.
- **Alejandro Toro** (media): La Silla Vacía reporta contratos por $500 M a su familia en el gobierno de Quintero. No se identificaron en SECOP.
- **María Camila Salas** (baja): pasó de la Secretaría de Hacienda de Cartagena a la Cámara. Es cuñada del gobernador Yamil Arana.
- **Nelson Carmona** (baja): según La Silla Vacía, contrató como alcalde una asesoría de comunicaciones que favoreció a su estratega de campaña.

## Controversias destacadas
- **Manzur:** caso UNGRD, con medida de aseguramiento (11-mar-2026) y llamado a juicio en firme.
- **Briceño:** demanda de pérdida de investidura admitida (17-sep-2026), denuncia penal por las sedes de campaña y arresto por desacato.
- **Zuleta:** indagatoria en la Corte Suprema (caso "Pipe Tuluá").
- **Lidio García:** la investigación por parapolítica prescribió en 2022.
- **Madera:** suspendido por la Procuraduría en 2023.

## Pendientes y límites
- **Perfiles delgados por falta de prensa:** Fabián Betancur y Luz Verónica Estrada. Héctor Rendón y Marcos Madera tienen poco perfil para 2026.
- **Datos contradictorios:**
  - Formación de Julia Correa: El Colombiano dice abogada; Las2orillas, ingeniera sanitaria.
  - Votos de Pulgar: 146 mil (La Silla Vacía) frente a 148.773 (MMV).
- **Afirmación por verificar:** el "clan" que La Silla Vacía atribuye a Germán Hoyos (hospital de Caucasia) quedó como `denuncia_prensa` y conviene revisarlo contra el texto original.
- **Paola Holguín:** renunció en junio de 2026 a su curul y al CD. No aparece entre los 11 elegidos de marzo de 2026, así que no se perfiló.
- **Pocos datos legislativos:** Congreso Visible no se consultó a fondo por tiempo. `legislativo` solo tiene lo que trae la prensa y los comunicados del Senado.
- **Clanes del Caribe:** quedaron en `relaciones`, todos con fuente: Blel (padre condenado, hermano exgobernador), García-Turbay (primo Dumek, hermano José Félix, tío David Turbay), Pulgar, Manzur (padre Julio, parapolítica), Salas (Arana y Blel Saad), Rangel (Besaile y Zuleta Bechara) y Ruiz (esposo Benítez).

## Archivos
- 32 JSON en `data/actores/`, generados con un script temporal (no se dejó en el repo).
