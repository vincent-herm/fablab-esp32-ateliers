# Atelier 12 — M5Stack et badges RFID — Manip 4 : lire le numéro d'un badge
# Fablab Ardèche — MicroPython
#
# Matériel : M5Stack Core (Basic) + lecteur RFID Grove (M5Stack), branché sur
# le connecteur Grove rouge (port A) du M5Stack.
# Fichiers à téléverser sur la carte :
#   ili9342.py et mfrc522_i2c.py  (cours-exemples/m5stack/)
#   mfrc522.py                    (composants/rc522-rfid/)
#
# Chaque badge a un numéro unique. Note ceux de tes badges : la manip 5 en a besoin.

from machine import I2C, Pin
from time import sleep_ms
import ili9342
from ili9342 import NOIR, BLANC, GRIS, JAUNE
from mfrc522_i2c import MFRC522_I2C

ecran = ili9342.Ecran()
i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=100_000)
rfid = MFRC522_I2C(i2c)

print("Appareils I2C trouves :", [hex(a) for a in i2c.scan()])   # le lecteur est en 0x28

ecran.remplir(NOIR)
ecran.texte_centre("Lecteur RFID", 20, BLANC, NOIR, taille=3)
ecran.texte_centre("Approche un badge", 110, GRIS, NOIR, taille=2)

while True:
    stat, _ = rfid.request(rfid.REQIDL)          # un badge est-il là ?
    if stat == rfid.OK:
        stat, uid = rfid.anticoll()              # lire son numéro
        if stat == rfid.OK:
            numero = ":".join("%02X" % b for b in uid[:4])
            print("Badge :", numero)
            ecran.rectangle(0, 90, 320, 60, NOIR)
            ecran.texte_centre(numero, 110, JAUNE, NOIR, taille=3)
    sleep_ms(200)
