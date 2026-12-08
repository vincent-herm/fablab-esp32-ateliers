# Atelier 13 — Modifier sa voix — Manip 05 : voix de chipmunk et voix de géant
# Fablab Ardèche — MicroPython
#
# Voix de chipmunk : on garde un échantillon sur deux. Le son dure deux fois
# moins longtemps et vibre deux fois plus vite : une octave plus aigu.
# Voix de géant : on répète chaque échantillon deux fois. Plus long, plus grave.
# C'est l'effet d'un disque ou d'une cassette qu'on accélère ou qu'on ralentit.
#
# À essayer : garder un échantillon sur trois (encore plus aigu).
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

print("Calcul de la voix de chipmunk...")
chipmunk = array("h", bytes(n))           # n octets = n/2 échantillons
for i in range(n // 2):
    chipmunk[i] = voix[2 * i]             # un échantillon sur deux

print("Calcul de la voix de géant...")
geant = array("h", bytes(4 * n))          # deux fois plus d'échantillons
for i in range(n):
    geant[2 * i] = voix[i]                # chaque échantillon est répété
    geant[2 * i + 1] = voix[i]

print("Original...")
son.jouer(voix)
son.silence(500)
print("Chipmunk...")
son.jouer(chipmunk)
son.silence(500)
print("Géant...")
son.jouer(geant)
print("Terminé.")
