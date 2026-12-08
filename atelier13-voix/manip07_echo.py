# Atelier 13 — Modifier sa voix — Manip 07 : ajouter un écho
# Fablab Ardèche — MicroPython
#
# Un écho, c'est le son qui revient un peu plus tard et un peu moins fort.
# Pour chaque échantillon : sortie = voix + ATTENUATION × (sortie d'il y a RETARD secondes).
# Comme la sortie contient déjà les échos précédents, ils se répètent en s'éteignant.
#
# À essayer : RETARD = 0.05 (effet « salle de bain »), ATTENUATION = 0.8 (très long).
#
# Matériel : ESP32 Audio Kit V2.2 + casque sur la prise EARPHONES
# À téléverser avant : son.py

from array import array
import son

RETARD = 0.25        # secondes entre deux répétitions
ATTENUATION = 0.5    # chaque répétition garde 50 % du volume

son.demarrer(volume=60)
print("Parlez après le bip...")
son.bip()
voix = son.enregistrer(3)

d = int(RETARD * son.FREQUENCE)          # le retard, en échantillons
n = len(voix) + 6 * d                    # on laisse la place aux derniers échos
sortie = array("h", bytes(2 * n))

print("Calcul de l'écho...")
for i in range(n):
    x = voix[i] if i < len(voix) else 0
    if i >= d:
        x += int(ATTENUATION * sortie[i - d])
    sortie[i] = max(-32768, min(32767, x))   # on évite de dépasser les limites

print("Écoute...")
son.jouer(sortie)
print("Terminé.")
