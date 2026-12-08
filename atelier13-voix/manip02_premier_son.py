# Atelier 13 — Modifier sa voix — Manip 02 : premier son
# Fablab Ardèche — MicroPython
#
# Un son, pour l'ordinateur, c'est une liste de nombres : les « échantillons ».
# Ici, 22 050 nombres par seconde. Pour faire un La (440 vibrations par seconde),
# on calcule une sinusoïde qui fait 440 tours par seconde.
#
# À essayer : changer FREQUENCE_NOTE (220, 880...) et FORCE (0.05 à 0.5).
#
# Matériel : ESP32 Audio Kit V2.2 + casque sur la prise EARPHONES
# À téléverser avant : son.py

from array import array
import math
import son

FREQUENCE_NOTE = 440   # le La du diapason, en hertz
DUREE = 1              # en secondes
FORCE = 0.25           # 0 = muet, 1 = le plus fort possible

son.demarrer(volume=50)

print("Calcul de", son.FREQUENCE * DUREE, "échantillons...")
nombre = son.FREQUENCE * DUREE              # combien d'échantillons calculer
echantillons = array("h", bytes(2 * nombre))
for i in range(nombre):
    t = i / son.FREQUENCE                    # le temps, en secondes
    echantillons[i] = int(32767 * FORCE * math.sin(2 * math.pi * FREQUENCE_NOTE * t))

print("Les 10 premiers échantillons :", list(echantillons[:10]))
son.jouer(echantillons)
print("Terminé.")
