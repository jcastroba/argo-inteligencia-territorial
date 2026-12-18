"""Restore accents in actor names that came without them (Registraduría writes GOMEZ, JOSE, ...).

Word-level dictionary of common Colombian given names and surnames; only the 'nombre' field changes, never the id.
Usage: python -I scripts/tildes.py [--dry]
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAL = {w.lower().translate(str.maketrans('áéíóúÁÉÍÓÚñÑ', 'aeiouAEIOUnN')): w for w in """
José María Andrés Martínez Gómez Sánchez Rodríguez Hernández González Pérez López García Ramírez Jiménez Fernández Díaz
Álvarez Gutiérrez Ramón Julián Sebastián Adrián Iván Héctor Óscar César Víctor Rubén Germán Hernán Mónica Ángela Lucía
Sofía Garcés Yáñez Benítez Velásquez Vásquez Suárez Marín Martín Inés Jesús Simón Nicolás Tomás Joaquín Agustín Efraín
Fabián Damián Raúl Ángel Álvaro Darío Rocío Belén Márquez Méndez Domínguez Ordóñez Núñez Chávez Valdés León Calderón
Rendón Girón Mejía Garzón Ríos Ávila Bolívar Benjamín Jaramillo Muñoz Peña Ibáñez Quiñones Patiño Zúñiga Báez Sáenz
Guzmán Durán Galán Román Millán Colón Tobón Monzón Concepción Asunción Narváez Velázquez Cortés Gálvez Ortíz Sinisterra
Cárdenas Ocampo Echeverri Ángel Arcángel Zapata Hoyos Salazar Ríos Muriel Gallón Durán Ruíz Beltrán Cristóbal Sofía
Medellín Bogotá Córdoba Bolívar Chocó Urabá Andrés Matías Elías Isaías Josué Abraham Rafael Esteban Néstor Edílson
Wílmer Jhonatan Nelson Yesid Ómar Aníbal Ezequiel Moisés Dámaso Herrán Tamayo Gaviria Saldarriaga Úsuga Mosquera
""".split()}
PAL.pop('angel', None)  # 'Ángel' is also a common surname spelled without accent; keep only the given-name sense below
PAL['angel'] = 'Ángel'
for w in ('ruiz', 'ortiz', 'wilmer', 'edilson', 'omar', 'sinisterra', 'jaramillo', 'zapata', 'hoyos', 'salazar', 'muriel',
          'ocampo', 'echeverri', 'mosquera', 'gaviria', 'saldarriaga', 'tamayo', 'jhonatan', 'nelson', 'yesid', 'rafael',
          'esteban', 'abraham', 'cardenas'):
    PAL.pop(w, None)  # usually written without accent, or not a word to touch
PAL.update(cardenas='Cárdenas', rincon='Rincón', carabali='Carabalí', sebastian='Sebastián')
PARTICULAS = {'de', 'del', 'la', 'las', 'los', 'y'}


def fix(nombre):
    out = re.sub(r"[A-Za-zÁÉÍÓÚáéíóúÑñ]+", lambda m: PAL.get(m.group().lower(), m.group()) if m.group()[0].isupper() else m.group(), nombre)
    return re.sub(r"(?<=\S )(De|Del|La|Las|Los|Y)(?= )", lambda m: m.group().lower(), out)  # 'Orlando De La Hoz' -> 'Orlando de la Hoz'


def main(dry):
    n = 0
    for f in sorted((ROOT / 'data/actores').glob('*.json')):
        a = json.loads(f.read_text(encoding='utf-8'))
        nuevo = fix(a.get('nombre', ''))
        if nuevo != a.get('nombre'):
            print(f"{a['nombre']} -> {nuevo}")
            n += 1
            if not dry:
                a['nombre'] = nuevo
                f.write_text(json.dumps(a, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'{n} nombres con tildes restauradas' + (' (simulación)' if dry else ''))


if __name__ == '__main__':
    assert fix('Jose Andres Gomez Ruiz') == 'José Andrés Gómez Ruiz', fix('Jose Andres Gomez Ruiz')
    assert fix('María López') == 'María López'
    assert fix('Orlando Miguel De La Hoz Garcia') == 'Orlando Miguel de la Hoz García', fix('Orlando Miguel De La Hoz Garcia')
    main('--dry' in sys.argv)
