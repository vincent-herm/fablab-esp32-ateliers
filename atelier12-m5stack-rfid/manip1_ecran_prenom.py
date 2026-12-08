# Atelier 12 — M5Stack et badges RFID — Manip 1 : ton prénom sur l'écran
# Fablab Ardèche — MicroPython
#
# Matériel : M5Stack Core (Basic). Rien à brancher, à part le câble USB.
# Il faut avoir téléversé ili9342.py sur la carte (cours-exemples/m5stack/).

import ili9342
from ili9342 import NOIR, BLANC, JAUNE

PRENOM = "Camille"       # écris ton prénom ici (sans accents)

ecran = ili9342.Ecran()

ecran.remplir(NOIR)                                        # tout l'écran en noir
ecran.texte_centre("Bonjour", 60, BLANC, NOIR, taille=3)  # texte, y, couleur, fond, taille
ecran.texte_centre(PRENOM, 120, JAUNE, NOIR, taille=4)

print("Regarde l'ecran du M5Stack !")
