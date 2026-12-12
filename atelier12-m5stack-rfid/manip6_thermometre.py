# Atelier 12 — M5Stack et badges RFID — Manip 6 : un thermomètre d'ambiance (DS18B20)
# Fablab Ardèche — MicroPython
#
# Câblage (adaptateur DFRobot, 3 bornes) :
#   +  (rouge)        -> 3V3 du M5Stack
#   -  (noir)         -> GND
#   D / signal (vert ou bleu) -> G26
# La résistance de tirage de 4,7 kOhm est déjà sur l'adaptateur DFRobot.
# Le lecteur RFID reste sur le connecteur Grove rouge (G21/G22) : pas de conflit.
#
# Fichier à avoir sur la carte : ili9342.py. onewire et ds18x20 sont fournis avec MicroPython.
#
# À essayer : changer PERIODE_MS, les seuils des couleurs (18 et 26 degrés),
# tenir la sonde dans la main et regarder le maximum monter.

from machine import Pin
from onewire import OneWire
from ds18x20 import DS18X20
from time import sleep_ms
import ili9342
from ili9342 import NOIR, BLANC, JAUNE, ROUGE, BLEU, GRIS

BROCHE = 26
PERIODE_MS = 2000

Pin(25, Pin.OUT, value=0)          # haut-parleur tenu à 0 (sinon il grésille)

ecran = ili9342.Ecran()
ecran.remplir(NOIR)
ecran.texte_centre("Temperature ambiante", 20, GRIS, NOIR, taille=2)

capteur = DS18X20(OneWire(Pin(BROCHE)))
roms = capteur.scan()
print("Capteurs trouves :", roms)
if not roms:
    ecran.texte_centre("Aucun capteur", 110, ROUGE, NOIR, taille=3)
    ecran.texte_centre("Verifier le fil D sur G26", 160, BLANC, NOIR, taille=1)
    raise SystemExit

mini = maxi = None
while True:
    capteur.convert_temp()
    sleep_ms(750)                              # durée de mesure du DS18B20 (12 bits)
    t = capteur.read_temp(roms[0])
    if t is None or t == 85.0:                 # 85 = valeur de démarrage, mesure ratée
        print("lecture ratee")
        continue
    mini = t if mini is None else min(mini, t)
    maxi = t if maxi is None else max(maxi, t)
    couleur = BLEU if t < 18 else (ROUGE if t > 26 else JAUNE)
    ecran.texte_centre("  {:.1f} C  ".format(t), 90, couleur, NOIR, taille=6)
    ecran.texte_centre("  min {:.1f}   max {:.1f}  ".format(mini, maxi), 190, BLANC, NOIR, taille=2)
    print("{:.2f} C".format(t))
    sleep_ms(PERIODE_MS - 750)
