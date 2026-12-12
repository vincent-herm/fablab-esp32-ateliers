# Atelier 14 — Claps — Manip 4 : le code secret
# Fablab Ardèche — MicroPython
#
# Le code : clap ... (pause) ... clap-clap
#   = un écart LONG, puis un écart COURT entre les claps.
# Seul le RAPPORT des écarts compte, pas le tempo : un écart est « long »
# s'il dure au moins 1,5 fois le plus court. On peut frapper vite ou lentement.
# La carte juge dès le dernier coup du code (ici le 3e) : pas d'attente.
# Si on s'arrête avant, elle juge après un silence de 2 fois le plus long écart
# (au moins 1 s) : c'est ainsi qu'une machine devine qu'on a fini.
#   Code bon     -> LED allumée 3 s (porte ouverte)
#   Code faux    -> rien, la LED reste éteinte (porte fermée) ; le Shell dit pourquoi
#
# Capteur de son à sortie numérique : + -> 3V3, G -> GND, OUT -> GPIO34
#
# À essayer : inventer son propre code, par exemple CODE = ["court", "court", "long"].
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

ANTI_REBOND = 200              # ms ignorées après un clap (la rafale)
RAPPORT_LONG = 1.5             # « long » = au moins 1,5 fois le plus court écart
FIN_MINI = 1000                # ms de silence minimum pour finir le code
CODE = ["long", "court"]       # clap ... clap-clap


def ecouter_sequence():
    """Attend un premier clap, puis note les écarts jusqu'au silence."""
    while capteur.value() == 1:                    # on attend le premier clap
        pass
    dernier = time.ticks_ms()                      # le chrono part au premier clap
    print("Clap !")
    time.sleep_ms(ANTI_REBOND)
    ecarts = []
    plus_long = 0                                  # le plus long écart jusqu'ici
    while time.ticks_diff(time.ticks_ms(), dernier) < max(FIN_MINI, 2 * plus_long):
        if capteur.value() == 0:
            maintenant = time.ticks_ms()
            ecarts.append(time.ticks_diff(maintenant, dernier))
            plus_long = max(plus_long, ecarts[-1])
            print("Clap ! (écart", ecarts[-1], "ms)")
            dernier = maintenant
            time.sleep_ms(ANTI_REBOND)
            if len(ecarts) == len(CODE):           # assez de coups : on juge tout de suite
                break
    return ecarts


print("Frappe le code secret : clap ... clap-clap")

while True:
    ecarts = ecouter_sequence()
    if not ecarts:
        print("Un seul clap : il en faut plusieurs.")
        continue
    plus_court = min(ecarts)
    frappe = ["long" if e >= RAPPORT_LONG * plus_court else "court" for e in ecarts]
    print("Tu as frappé :", frappe)
    if frappe == CODE:
        print(">>> Code bon : porte ouverte !")
        led.on()
        time.sleep(3)
        led.off()
    else:
        print(">>> Refusé. Le code attendu :", CODE)
    print()
