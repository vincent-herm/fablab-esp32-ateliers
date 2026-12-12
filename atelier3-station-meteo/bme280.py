# bme280.py — pilote du capteur BME280 / BMP280 (température, pression, humidité)
# Fablab Ardèche — MicroPython
#
# À téléverser sur la carte (Thonny : Affichage -> Fichiers, clic droit -> Téléverser vers /).
#
# Utilisation :
#   from machine import I2C, Pin
#   import bme280
#   capteur = bme280.BME280(I2C(0, sda=Pin(21), scl=Pin(22)))
#   temperature, pression, humidite = capteur.lire()
#     temperature en °C, pression en hPa, humidite en % (None pour un BMP280)
#
# Le BMP280 (même boîtier, même nom commercial) ne mesure pas l'humidité :
# capteur.modele vaut "BME280" ou "BMP280".
# Formules de compensation : fiche technique Bosch (version en nombres décimaux).

import time


def _u16(b, i):
    return b[i] | (b[i + 1] << 8)


def _s16(b, i):
    v = _u16(b, i)
    return v - 65536 if v > 32767 else v


class BME280:
    def __init__(self, i2c, adresse=None):
        self.i2c = i2c
        if adresse is None:
            trouves = i2c.scan()
            adresse = 0x76 if 0x76 in trouves else (0x77 if 0x77 in trouves else None)
            if adresse is None:
                raise OSError("BME280 introuvable en 0x76 ou 0x77 : vérifier SDA, SCL et 3V3")
        self.adresse = adresse
        ident = i2c.readfrom_mem(adresse, 0xD0, 1)[0]
        self.humidite_dispo = ident == 0x60
        self.modele = "BME280" if self.humidite_dispo else "BMP280"

        c = i2c.readfrom_mem(adresse, 0x88, 24)       # étalonnage propre à chaque capteur
        self._T = (_u16(c, 0), _s16(c, 2), _s16(c, 4))
        self._P = [_u16(c, 6)] + [_s16(c, 8 + 2 * k) for k in range(8)]
        if self.humidite_dispo:
            h1 = i2c.readfrom_mem(adresse, 0xA1, 1)[0]
            h = i2c.readfrom_mem(adresse, 0xE1, 7)
            h4 = (h[3] << 4) | (h[4] & 0x0F)
            h5 = (h[5] << 4) | (h[4] >> 4)
            self._H = (h1, _s16(h, 0), h[2],
                       h4 - 4096 if h4 > 2047 else h4,
                       h5 - 4096 if h5 > 2047 else h5,
                       h[6] - 256 if h[6] > 127 else h[6])
            i2c.writeto_mem(adresse, 0xF2, b"\x01")   # humidité : 1 mesure
        i2c.writeto_mem(adresse, 0xF4, b"\x27")       # température et pression, mesure continue
        time.sleep_ms(100)

    def lire(self):
        """Renvoie (température °C, pression hPa, humidité % ou None)."""
        d = self.i2c.readfrom_mem(self.adresse, 0xF7, 8)
        adc_p = (d[0] << 12) | (d[1] << 4) | (d[2] >> 4)
        adc_t = (d[3] << 12) | (d[4] << 4) | (d[5] >> 4)

        T1, T2, T3 = self._T
        v1 = (adc_t / 16384 - T1 / 1024) * T2
        v2 = (adc_t / 131072 - T1 / 8192) ** 2 * T3
        t_fine = v1 + v2
        temperature = t_fine / 5120

        P = self._P
        v1 = t_fine / 2 - 64000
        v2 = v1 * v1 * P[5] / 32768 + v1 * P[4] * 2
        v2 = v2 / 4 + P[3] * 65536
        v1 = (P[2] * v1 * v1 / 524288 + P[1] * v1) / 524288
        v1 = (1 + v1 / 32768) * P[0]
        pression = 0
        if v1:
            p = (1048576 - adc_p - v2 / 4096) * 6250 / v1
            pression = (p + (P[8] * p * p / 2147483648 + p * P[7] / 32768 + P[6]) / 16) / 100

        humidite = None
        if self.humidite_dispo:
            H1, H2, H3, H4, H5, H6 = self._H
            adc_h = (d[6] << 8) | d[7]
            x = t_fine - 76800
            x = (adc_h - (H4 * 64 + H5 / 16384 * x)) * (
                H2 / 65536 * (1 + H6 / 67108864 * x * (1 + H3 / 67108864 * x)))
            x = x * (1 - H1 * x / 524288)
            humidite = max(0.0, min(100.0, x))
        return temperature, pression, humidite
