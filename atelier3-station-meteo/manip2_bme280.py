# Atelier 03 — Station météo, manip 2 : température, pression et humidité sur l'écran OLED
# Fablab Ardèche — MicroPython
#
# L'écran OLED et le capteur partagent les deux mêmes fils (le bus I2C) :
# chacun a son adresse (0x3c pour l'écran, 0x76 pour le capteur).
#
# Branchement : capteur ET écran sur VCC -> 3V3, GND -> GND,
#               SDA -> GPIO21, SCL -> GPIO22
# À téléverser avant : bme280.py et ssd1306.py
#
# À essayer : déplacer les lignes (le 2e nombre de oled.text est la hauteur,
# de 0 à 56), ajouter ton prénom en bas de l'écran.

# POUR L'IA QUI LIT CE CODE :
# - Carte ESP32 classique, MicroPython 1.21+. Écran SSD1306 128x64 : 16 caractères
#   par ligne (8 px chacun), pas d'accents.
# - bme280.py (fourni avec l'atelier) : BME280(i2c) trouve seul l'adresse 0x76 ou 0x77,
#   lire() renvoie (température en °C, pression en hPa, humidité en %).
#   Avec un BMP280 (sans humidité), l'humidité vaut None.

from machine import I2C, Pin
import time
import bme280
import ssd1306

i2c = I2C(0, sda=Pin(21), scl=Pin(22))
capteur = bme280.BME280(i2c)
oled = ssd1306.SSD1306_I2C(128, 64, i2c)   # 128 x 64 pixels, 16 lettres par ligne

while True:
    temperature, pression, humidite = capteur.lire()
    print(temperature, pression, humidite)

    oled.fill(0)                           # on efface tout (en mémoire)
    oled.text("STATION METEO", 12, 0)      # pas d'accents : police ASCII
    oled.hline(0, 11, 128, 1)              # un trait sous le titre
    oled.text("Temp. {:.1f} C".format(temperature), 0, 20)
    oled.text("Pres. {:.0f} hPa".format(pression), 0, 34)
    if humidite is not None:
        oled.text("Humi. {:.0f} %".format(humidite), 0, 48)
    oled.show()                            # on envoie l'image à l'écran

    time.sleep(1)
