# Atelier 12 — M5Stack et badges RFID — Manip 3 : un compteur à boutons
# Fablab Ardèche — MicroPython
#
# Matériel : M5Stack Core (Basic)
# Il faut avoir téléversé ili9342.py sur la carte (cours-exemples/m5stack/).
#
# A : +1     B : remise à zéro     C : -1

from machine import Pin
from time import sleep_ms
import ili9342
from ili9342 import NOIR, BLANC, GRIS, JAUNE

ecran = ili9342.Ecran()

bouton_a = Pin(39, Pin.IN)
bouton_b = Pin(38, Pin.IN)
bouton_c = Pin(37, Pin.IN)

compteur = 0
avant_a = 1          # état des boutons au tour de boucle précédent
avant_b = 1
avant_c = 1


def afficher():
    ecran.rectangle(0, 80, 320, 80, NOIR)                       # effacer l'ancien nombre
    ecran.texte_centre(str(compteur), 90, JAUNE, NOIR, taille=7)


ecran.remplir(NOIR)
ecran.texte_centre("Compteur", 20, BLANC, NOIR, taille=3)
ecran.texte(" +1      zero      -1", 0, 220, GRIS, NOIR, taille=2)
afficher()

while True:
    a = bouton_a.value()
    b = bouton_b.value()
    c = bouton_c.value()

    # On agit seulement au moment de l'appui : le bouton passe de 1 à 0
    if avant_a == 1 and a == 0:
        compteur = compteur + 1
        afficher()
    if avant_b == 1 and b == 0:
        compteur = 0
        afficher()
    if avant_c == 1 and c == 0:
        compteur = compteur - 1
        afficher()

    avant_a = a
    avant_b = b
    avant_c = c
    sleep_ms(20)
