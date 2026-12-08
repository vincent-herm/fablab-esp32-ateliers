# Atelier 13 — Modifier sa voix — Manip 04 : s'enregistrer et se réécouter
# Fablab Ardèche — MicroPython
#
# Le micro est le petit cylindre noir marqué MIC1 sur la carte.
# Après le bip, parlez près du micro pendant 3 secondes.
# Le son est rangé dans la mémoire de l'ESP32 : 66 150 nombres pour 3 secondes.
#
# À essayer : changer DUREE, ou GAIN_MICRO (0 à 7) si le son est trop faible ou saturé.
#
# Matériel : ESP32 Audio Kit V2.2 + casque sur la prise EARPHONES
# À téléverser avant : son.py

import son

DUREE = 3        # secondes d'enregistrement
GAIN_MICRO = 3   # amplification du micro, de 0 à 7

son.demarrer(volume=60, gain_micro=GAIN_MICRO)

print("Parlez après le bip...")
son.bip()
voix = son.enregistrer(DUREE)
print("Enregistré :", len(voix), "échantillons.")
print("Niveau maximal :", son.niveau(voix), "%")
if son.niveau(voix) > 95:
    print("Attention : le son sature. Baissez GAIN_MICRO.")

print("Réécoute...")
son.jouer(voix)
print("Terminé.")
