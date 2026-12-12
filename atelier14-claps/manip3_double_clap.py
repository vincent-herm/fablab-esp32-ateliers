# Atelier 14 — Claps — Manip 3 : le double clap
# Fablab Ardèche — MicroPython
#
# Seuls DEUX claps rapprochés allument ou éteignent la LED.
# Un clap seul (ou un bruit isolé) ne fait rien : c'est ce qui rend
# l'interrupteur fiable.
#
# Capteur de son à sortie numérique : + -> 3V3, G -> GND, OUT -> GPIO34
#
# À essayer : changer ECART_MAX (300, 600, 1000) et voir si c'est plus
# facile ou plus difficile de réussir un double clap.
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

ANTI_REBOND = 200              # ms ignorées juste après un clap (la rafale)
ECART_MAX = 600                # ms maximum entre les deux claps
allumee = False
dernier_clap = None            # heure du clap précédent

print("Double clap : allumer / éteindre. Un clap seul ne fait rien.")

while True:
    if capteur.value() == 0:                       # du son !
        maintenant = time.ticks_ms()
        if dernier_clap is not None and time.ticks_diff(maintenant, dernier_clap) < ECART_MAX:
            ecart = time.ticks_diff(maintenant, dernier_clap)
            allumee = not allumee
            led.value(allumee)
            print("Double clap (", ecart, "ms ) -> LED", "allumée" if allumee else "éteinte")
            dernier_clap = None                    # on repart de zéro
        else:
            print("Clap seul... (un deuxième, vite !)")
            dernier_clap = maintenant
        time.sleep_ms(ANTI_REBOND)                 # on ignore la rafale
