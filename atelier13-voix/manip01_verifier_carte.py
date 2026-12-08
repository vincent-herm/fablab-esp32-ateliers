# Atelier 13 — Modifier sa voix — Manip 01 : vérifier la carte
# Fablab Ardèche — MicroPython
#
# La carte contient une petite puce dédiée au son, l'AC101. L'ESP32 lui parle
# par le bus I2C (deux fils : SDA et SCL), comme à un capteur.
# On cherche qui répond sur le bus, puis on allume la puce audio.
#
# Matériel : ESP32 Audio Kit V2.2 + casque sur la prise EARPHONES
# À téléverser avant : son.py

from machine import SoftI2C, Pin
import son

bus = SoftI2C(sda=Pin(33), scl=Pin(32))
adresses = bus.scan()
print("Composants trouvés sur le bus I2C :", [hex(a) for a in adresses])

if 0x1A in adresses:
    print("La puce audio AC101 répond à l'adresse 0x1A.")
else:
    print("Pas de puce audio en 0x1A : vérifier le câble et la carte.")

son.demarrer()
print("Puce audio allumée. On peut passer à la manip 02.")
