# Atelier 13 — Modifier sa voix — Manip 06 : sa voix à l'envers
# Fablab Ardèche — MicroPython
#
# On lit la liste d'échantillons en partant de la fin.
# Défi : enregistrer une phrase dite à l'envers, puis la remettre à l'endroit...
#
# Matériel : ESP32 Audio Kit V2.2 + casque sur la prise EARPHONES
# À téléverser avant : son.py

from array import array
import son

son.demarrer(volume=60)
print("Parlez après le bip...")
son.bip()
voix = son.enregistrer(3)
n = len(voix)

envers = array("h", bytes(2 * n))
for i in range(n):
    envers[i] = voix[n - 1 - i]

print("À l'endroit...")
son.jouer(voix)
son.silence(500)
print("À l'envers...")
son.jouer(envers)
print("Terminé.")
