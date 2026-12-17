# Waveshare ESP32-S3-Touch-LCD-4

Pilotes MicroPython pour l'écran tactile 4″ (480 × 480) de Waveshare.
Fiche complète : https://fablab.opentek.fr/doc/composants/waveshare-touch-lcd-4/

**Statut : écrits d'après la documentation officielle, non testés sur la carte.**
Ils conviennent aux versions V1 à V3. La V4 n'a plus de TCA9554.

| Fichier | Rôle |
|---|---|
| `tca9554.py` | Pilote de l'extension d'E/S TCA9554 (8 broches EXIO, I2C) |
| `carte.py` | Numéros de broches de la carte, mise en route sûre, remises à zéro écran et tactile |
| `test_expandeur.py` | Premier essai : bus I2C, TCA9554, buzzer |

## Pas encore fait
- Firmware MicroPython avec LVGL pour l'écran ST7701 et le tactile GT911.
- Bibliothèque de l'horloge PCF85063.
- Validation des durées de remise à zéro et des niveaux actifs (rétroéclairage, buzzer).
