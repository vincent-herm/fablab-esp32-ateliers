# Atelier 12 — M5Stack et badges RFID — Manip 5 : badge accepté ou refusé
# Fablab Ardèche — MicroPython
#
# Matériel : M5Stack Core (Basic) + lecteur RFID Grove (port A)
# Fichiers sur la carte : ili9342.py, mfrc522.py, mfrc522_i2c.py
#
# Mets dans la liste les numéros de TES badges, lus à la manip 4.

from machine import I2C, Pin
from time import sleep_ms
import ili9342
from ili9342 import NOIR, BLANC, GRIS, VERT, ROUGE
from mfrc522_i2c import MFRC522_I2C

BADGES_AUTORISES = [
    "BC:38:C9:49",       # remplace par le numéro de ton badge
]

ecran = ili9342.Ecran()
rfid = MFRC522_I2C(I2C(0, scl=Pin(22), sda=Pin(21), freq=100_000))


def attente():
    ecran.remplir(NOIR)
    ecran.texte_centre("Porte fermee", 60, BLANC, NOIR, taille=3)
    ecran.texte_centre("Approche ton badge", 130, GRIS, NOIR, taille=2)


attente()

while True:
    stat, _ = rfid.request(rfid.REQIDL)
    if stat == rfid.OK:
        stat, uid = rfid.anticoll()
        if stat == rfid.OK:
            numero = ":".join("%02X" % b for b in uid[:4])
            if numero in BADGES_AUTORISES:
                fond = VERT
                ecran.remplir(fond)
                ecran.texte_centre("ACCES OK", 90, BLANC, fond, taille=4)
                print("Accepte :", numero)
            else:
                fond = ROUGE
                ecran.remplir(fond)
                ecran.texte_centre("REFUSE", 90, BLANC, fond, taille=4)
                print("Refuse :", numero)
            ecran.texte_centre(numero, 160, BLANC, fond, taille=2)
            sleep_ms(2000)               # le message reste 2 secondes
            attente()
    sleep_ms(200)
