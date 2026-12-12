# Atelier 03 — Station météo, manip 1 : thermomètre DS18B20 sur l'écran OLED
# Fablab Ardèche — MicroPython
#
# Branchement :
#   Sonde DS18B20 : rouge (+) -> 3V3, noir (-) -> GND, jaune (DATA) -> GPIO27
#                   + résistance 4,7 kΩ entre DATA et 3V3 (déjà sur l'adaptateur DFRobot)
#   Écran OLED    : VCC -> 3V3, GND -> GND, SDA -> GPIO21, SCL -> GPIO22
# À téléverser avant : ssd1306.py (onewire et ds18x20 sont déjà dans MicroPython)
#
# POUR L'IA QUI LIT CE CODE :
# - Carte ESP32 classique, MicroPython 1.21+. Écran SSD1306 128x64 : 16 caractères
#   par ligne (8 px chacun), pas d'accents.
# - La sonde DS18B20 a besoin de 750 ms pour mesurer (convert_temp puis read_temp).
# - 85.0 °C = lecture ratée (souvent la résistance de 4,7 kΩ absente).

from machine import Pin, I2C
import onewire
import ds18x20
import ssd1306
import time

sonde = ds18x20.DS18X20(onewire.OneWire(Pin(27)))
adresses = sonde.scan()
print("Sondes trouvees :", len(adresses))

i2c = I2C(0, sda=Pin(21), scl=Pin(22))
oled = ssd1306.SSD1306_I2C(128, 64, i2c)

while True:
    oled.fill(0)
    oled.text("THERMOMETRE", 20, 0)
    oled.hline(0, 11, 128, 1)

    if not adresses:
        oled.text("Sonde absente !", 0, 30)
    else:
        sonde.convert_temp()
        time.sleep_ms(750)
        temperature = sonde.read_temp(adresses[0])
        print("Temperature :", temperature)
        oled.text("Temp. {:.1f} C".format(temperature), 0, 30)

    oled.show()
    time.sleep(1)
