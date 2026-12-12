# Atelier 03 — Station météo

Deux capteurs et un écran OLED SSD1306 sur un ESP32 classique (MicroPython).

| Fichier | Rôle |
|---|---|
| `manip1_ds18b20.py` | Thermomètre : sonde DS18B20 (1-Wire, GPIO27 + 4,7 kΩ vers 3V3) |
| `manip2_bme280.py` | Station météo : BME280 (I2C) — température, pression, humidité |
| `manip3_serveur_web.py` | Les mêmes mesures sur un téléphone : point d'accès WiFi + page web (192.168.4.1) |
| `bme280.py` | Bibliothèque du BME280 (reconnaît aussi le BMP280, sans humidité) |

Écran OLED et BME280 sur le même bus I2C : SDA → GPIO21, SCL → GPIO22, VCC → 3V3.

À téléverser sur l'ESP32 avant : `ssd1306.py` (dans `cours-exemples/oled/`) et `bme280.py`.

Page de l'atelier : https://fablab.opentek.fr/ateliers/station-meteo/
