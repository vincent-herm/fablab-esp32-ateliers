# test_expandeur.py — Premier essai sur la Waveshare ESP32-S3-Touch-LCD-4
# Fablab Ardèche — à lancer dès la réception de la carte
# -----------------------------------------------------------------------
# Ce script ne touche pas à l'écran. Il vérifie quatre choses, dans l'ordre :
#   1. Le bus I2C voit-il des composants ? (sinon : voir le piège 7-36 V)
#   2. Le TCA9554 répond-il à l'adresse 0x20 ?
#   3. Le buzzer s'active-t-il ? (on l'entend : c'est le test le plus simple)
#   4. Que fait EXIO1 (rétroéclairage) ? Tant que l'écran n'est pas
#      initialisé, on ne voit rien : on le note seulement.
#
# Composants attendus sur le bus : tactile GT911 (0x5D ou 0x14),
# TCA9554 (0x20), horloge PCF85063 (0x51), batterie SW6106 (0x3C).
# -----------------------------------------------------------------------

import time
import carte

VERSION = 2   # 1, 2 ou 3 : voir la sérigraphie sous la nappe de l'écran

i2c = carte.ouvrir_i2c(VERSION)
trouves = i2c.scan()
print("Composants I2C :", [hex(a) for a in trouves])

if not trouves:
    print("Rien sur le bus. Alimentation 7-36 V sans batterie ?")
    print("Voir la fiche : le SW6106 peut bloquer l'I2C. Essayer en USB seul.")
elif 0x20 not in trouves:
    print("TCA9554 absent de 0x20 : prendre l'adresse affichée ci-dessus,")
    print("ou carte V4 (pas de TCA9554).")
else:
    ex = carte.demarrer(i2c)
    print("TCA9554 trouvé. Buzzer : 3 bips courts.")
    for _ in range(3):
        ex.ecrire(carte.EXIO_BUZZER, 1)
        time.sleep_ms(80)
        ex.ecrire(carte.EXIO_BUZZER, 0)
        time.sleep_ms(200)
    print("Rétroéclairage (EXIO1) à 1 pendant 2 s, puis à 0.")
    ex.ecrire(carte.EXIO_RETRO, 1)
    time.sleep(2)
    ex.ecrire(carte.EXIO_RETRO, 0)
    print("Terminé.")
