# Test du capteur BMP280 / BME280 (température, pression ; humidité pour le BME280)
# Fablab Ardèche — MicroPython
#
# Branchement sur un ESP32 classique (bus I2C) :
#   VCC -> 3V3      GND -> GND
#   SDA -> GPIO21   SCL -> GPIO22
#   (CSB et SDO, s'ils existent : ne rien brancher)
#
# Aucune bibliothèque à téléverser : le calcul (formules de la fiche technique
# Bosch) est dans ce fichier.

from machine import I2C, Pin
import time

i2c = I2C(0, sda=Pin(21), scl=Pin(22), freq=100000)

adresses = i2c.scan()
print("Adresses I2C trouvées :", [hex(a) for a in adresses])
adr = 0x76 if 0x76 in adresses else (0x77 if 0x77 in adresses else None)
if adr is None:
    raise SystemExit("Pas de capteur en 0x76 ni 0x77 : vérifier SDA/SCL et l'alimentation")

ident = i2c.readfrom_mem(adr, 0xD0, 1)[0]
noms = {0x58: "BMP280", 0x60: "BME280", 0x56: "BMP280 (échantillon)", 0x57: "BMP280 (échantillon)"}
nom = noms.get(ident, "inconnu")
print("Capteur en", hex(adr), ": identifiant", hex(ident), "=", nom)


def u16(b, i):
    return b[i] | (b[i + 1] << 8)


def s16(b, i):
    v = u16(b, i)
    return v - 65536 if v > 32767 else v


# Coefficients d'étalonnage gravés dans chaque capteur
c = i2c.readfrom_mem(adr, 0x88, 24)
T1, T2, T3 = u16(c, 0), s16(c, 2), s16(c, 4)
P = [u16(c, 6)] + [s16(c, 8 + 2 * k) for k in range(8)]   # P1..P9

humidite = ident == 0x60
if humidite:
    H1 = i2c.readfrom_mem(adr, 0xA1, 1)[0]
    h = i2c.readfrom_mem(adr, 0xE1, 7)
    H2 = s16(h, 0)
    H3 = h[2]
    H4 = (h[3] << 4) | (h[4] & 0x0F)
    H4 = H4 - 4096 if H4 > 2047 else H4
    H5 = (h[5] << 4) | (h[4] >> 4)
    H5 = H5 - 4096 if H5 > 2047 else H5
    H6 = h[6] - 256 if h[6] > 127 else h[6]
    i2c.writeto_mem(adr, 0xF2, b"\x01")                  # humidité x1

i2c.writeto_mem(adr, 0xF4, b"\x27")                      # temp x1, pression x1, mode normal
time.sleep_ms(100)

while True:
    d = i2c.readfrom_mem(adr, 0xF7, 8)
    adc_p = (d[0] << 12) | (d[1] << 4) | (d[2] >> 4)
    adc_t = (d[3] << 12) | (d[4] << 4) | (d[5] >> 4)

    v1 = (adc_t / 16384 - T1 / 1024) * T2
    v2 = (adc_t / 131072 - T1 / 8192) ** 2 * T3
    t_fine = v1 + v2
    temperature = t_fine / 5120

    v1 = t_fine / 2 - 64000
    v2 = v1 * v1 * P[5] / 32768 + v1 * P[4] * 2
    v2 = v2 / 4 + P[3] * 65536
    v1 = (P[2] * v1 * v1 / 524288 + P[1] * v1) / 524288
    v1 = (1 + v1 / 32768) * P[0]
    if v1 == 0:
        pression = 0
    else:
        p = 1048576 - adc_p
        p = (p - v2 / 4096) * 6250 / v1
        v1 = P[8] * p * p / 2147483648
        v2 = p * P[7] / 32768
        pression = (p + (v1 + v2 + P[6]) / 16) / 100      # en hPa

    texte = "{:.2f} °C   {:.1f} hPa".format(temperature, pression)
    if humidite:
        adc_h = (d[6] << 8) | d[7]
        x = t_fine - 76800
        x = (adc_h - (H4 * 64 + H5 / 16384 * x)) * (H2 / 65536 * (1 + H6 / 67108864 * x * (1 + H3 / 67108864 * x)))
        x = x * (1 - H1 * x / 524288)
        texte += "   {:.1f} %".format(max(0, min(100, x)))
    print(texte)
    time.sleep(1)
