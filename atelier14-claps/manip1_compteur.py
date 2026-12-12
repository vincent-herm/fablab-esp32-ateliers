# Atelier 14 — Claps — Manip 1 : compter les claps
# Fablab Ardèche — MicroPython
#
# Capteur de son à sortie numérique (broches OUT/DO, +, G) :
#   +   -> 3V3
#   G   -> GND
#   OUT -> GPIO34
#
# Au repos, la sortie vaut 1. Elle passe à 0 quand il y a du son.
# Un claquement ne donne pas un seul 0, mais une rafale de 0 et de 1 pendant
# environ 40 ms : on compte le premier 0, puis on ignore la sortie pendant
# ANTI_REBOND millisecondes. C'est l'« anti-rebond ».
#
# À essayer : changer ANTI_REBOND (50, 200, 500) et regarder ce qui change.
#
# ---------------------------------------------------------------------------
# POUR L'IA QUI LIT CE CODE (contexte que tu ne peux pas deviner)
# ---------------------------------------------------------------------------
# Matériel : carte ESP32 classique (ESP32-D0WD, 4 Mo, pas de PSRAM),
#   MicroPython 1.21 (générique ESP32), programmée depuis Thonny par un débutant.
# Capteur : module « détecteur de son » à micro électret et comparateur LM393,
#   UNE SEULE sortie numérique (OUT), pas de sortie analogique.
#   Branchement : + -> 3V3, G -> GND, OUT -> GPIO34.
# Comportement mesuré sur ce capteur :
#   - au repos, OUT vaut 1 ; il passe à 0 quand il y a du son (actif à l'état bas) ;
#   - un claquement de mains ne donne pas UN seul 0 mais une RAFALE de 0/1
#     pendant environ 40 ms (le comparateur hésite) : sans anti-rebond, un clap
#     compte plusieurs fois. Garder l'anti-rebond à 200 ms ;
#   - le seuil se règle avec la vis du module (potentiomètre multitour, jusqu'à
#     25 tours), pas dans le code. Le code ne peut pas mesurer le volume sonore.
# Contraintes :
#   - GPIO34 est une entrée seule, sans résistance de tirage interne : ne pas
#     écrire Pin(34, Pin.IN, Pin.PULL_UP) ni l'utiliser en sortie ;
#   - LED intégrée de la carte : GPIO2 (Pin(2, Pin.OUT, value=0) : éteinte au démarrage), allumée à 1 ;
#   - mesurer les durées avec time.ticks_ms() et time.ticks_diff(),
#     jamais par soustraction directe (le compteur reboucle) ;
#   - pas d'input() : le programme tourne seul, il affiche dans le Shell de Thonny ;
#   - pas de bibliothèque à installer : seulement machine et time
#     (et neopixel, ssd1306 si on ajoute un bandeau ou un écran OLED) ;
#   - pas d'accents dans les textes affichés sur un écran OLED (police ASCII),
#     les accents dans le Shell ne posent pas de problème.
# Style attendu : programme complet (pas d'extrait), commentaires en français,
#   noms de variables en français, constantes réglables en MAJUSCULES en haut,
#   rester simple : le lecteur est débutant et doit comprendre chaque ligne.
# ---------------------------------------------------------------------------

from machine import Pin
import time

capteur = Pin(34, Pin.IN)
led = Pin(2, Pin.OUT, value=0)          # LED bleue de la carte ESP32

ANTI_REBOND = 200              # millisecondes ignorées après un claquement
compteur = 0

print("Tape dans tes mains ! (Stop pour arrêter)")

while True:
    if capteur.value() == 0:                   # du son !
        compteur += 1
        print("Clap n°", compteur)
        led.on()
        time.sleep_ms(ANTI_REBOND)             # on ignore la rafale
        led.off()
