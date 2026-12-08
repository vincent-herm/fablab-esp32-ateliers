# Atelier 13 — Modifier sa voix — Manip 03 : jouer une mélodie
# Fablab Ardèche — MicroPython
#
# Chaque note de musique a sa fréquence. Monter d'une octave = doubler la fréquence.
# La fonction son.note(frequence, duree_ms) fait le calcul de la manip 02 pour nous.
#
# À essayer : écrire une autre mélodie dans la liste MELODIE.
#
# Matériel : ESP32 Audio Kit V2.2 + casque sur la prise EARPHONES
# À téléverser avant : son.py

import son

NOTES = {"Do": 262, "Re": 294, "Mi": 330, "Fa": 349, "Sol": 392,
         "La": 440, "Si": 494, "Do+": 523}

# Frère Jacques : (note, durée en millisecondes)
MELODIE = [
    ("Do", 400), ("Re", 400), ("Mi", 400), ("Do", 400),
    ("Do", 400), ("Re", 400), ("Mi", 400), ("Do", 400),
    ("Mi", 400), ("Fa", 400), ("Sol", 800),
    ("Mi", 400), ("Fa", 400), ("Sol", 800),
]

son.demarrer(volume=50)
for nom, duree in MELODIE:
    print(nom)
    son.note(NOTES[nom], duree)
    son.silence(40)            # un petit blanc pour détacher les notes
print("Terminé.")
