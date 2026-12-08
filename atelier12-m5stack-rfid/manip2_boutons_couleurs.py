# Atelier 12 — M5Stack et badges RFID — Manip 2 : trois boutons, trois couleurs
# Fablab Ardèche — MicroPython
#
# Matériel : M5Stack Core (Basic)
# Il faut avoir téléversé ili9342.py sur la carte (cours-exemples/m5stack/).
#
# Les trois boutons sous l'écran s'appellent A, B et C.
# Un bouton vaut 1 quand il est relâché, et 0 quand on appuie dessus.

from machine import Pin
from time import sleep_ms
import ili9342
from ili9342 import NOIR, BLANC, ROUGE, VERT, BLEU

ecran = ili9342.Ecran()

bouton_a = Pin(39, Pin.IN)
bouton_b = Pin(38, Pin.IN)
bouton_c = Pin(37, Pin.IN)

ecran.remplir(NOIR)
ecran.texte_centre("Appuie sur A, B ou C", 110, BLANC, NOIR, taille=2)

while True:
    if bouton_a.value() == 0:
        ecran.remplir(ROUGE)
        print("A")
    if bouton_b.value() == 0:
        ecran.remplir(VERT)
        print("B")
    if bouton_c.value() == 0:
        ecran.remplir(BLEU)
        print("C")
    sleep_ms(50)
