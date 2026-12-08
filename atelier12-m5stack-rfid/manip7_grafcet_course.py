# =============================================================================
# Atelier 12 — M5Stack et badges RFID — Manip 7 : GRAFCET à 6 étapes
#              « Course contre la montre » : passe un badge le plus de fois
#              possible en 10 secondes
# =============================================================================
# Fablab Ardèche — MicroPython
#
# Matériel : M5Stack Core (Basic) + lecteur RFID Grove (port A). Rien d'autre.
# Fichiers sur la carte : ili9342.py, mfrc522.py, mfrc522_i2c.py, grafcet_complet.py
# N'importe quel badge fonctionne : pas de numéro à configurer.
#
# GRAFCET :
#
#                    ╔═════════╗
#                    ║ Étape 0 ║  Veille : « A pour jouer »
#                    ╚════╤════╝
#                         ┼  T0 : ↑A
#        ═════════════════╪═════════════════   DIVERGENCE ET
#        │                                 │
#   ┌────┴────┐                       ┌────┴────┐
#   │ Étape 1 │ Passe un badge        │ Étape 3 │ Chrono (7 s)
#   └────┬────┘                       └────┬────┘
#        ├──────────────┐  DIVERGENCE OU   ┼  T3 : 7 s
#        ┼ T1 : ↑badge  │               ┌────┴────┐
#   ┌────┴────┐         │               │ Étape 4 │ Dépêche-toi ! (3 s)
#   │ Étape 2 │ +1 pt   │               └────┬────┘
#   └────┬────┘         │                    ┼  T4 : 3 s
#        ┼ T2 : ↓badge  │               ┌────┴────┐
#        └──► étape 1   │               │ Étape 5 │ Temps écoulé
#        (BOUCLE)       │               └────┬────┘
#                       ═══════════════════════   CONVERGENCE ET
#                                 ┼  T5 : pas de badge posé
#                                 └──► retour à l'étape 0
#
#   La boucle 1 → 2 → 1 tourne pendant que le chrono avance dans l'autre branche.
#   T5 attend les DEUX branches : étape 1 (pas de badge en cours) ET étape 5.
#   Depuis l'étape 1, T1 et T5 sont exclusives (badge posé / pas de badge).
#   Bouton C : réinitialisation (Règle 6).
#
# DEUX TÂCHES :
#   - la boucle GRAFCET, au cycle FIXE de 50 ms : entrées, transitions, actions.
#     Elle ne dessine rien : elle écrit l'état à afficher dans le dictionnaire « vue ».
#   - la tâche d'affichage (_thread) : elle dort jusqu'à ce que la boucle la
#     réveille (verrou « a_dessiner »), redessine ce qui a changé, puis se rendort.
#     Si elle prend 200 ms, l'écran a 200 ms de retard, mais le GRAFCET ne ralentit pas.
#   MicroPython n'exécute qu'une tâche Python à la fois (verrou GIL) : l'affichage
#   travaille pendant que la boucle attend la fin de son cycle.
#   Piège mesuré : une tâche qui se réveille toutes les 10 ms « pour voir » décale
#   les cycles de ±10 ms. Une tâche bloquée sur un verrou ne coûte rien.
#   La boucle compte ses débordements (cycle > 50 ms) : il doit y en avoir zéro.
# =============================================================================

import _thread
from machine import I2C, Pin
from time import ticks_ms, ticks_diff, sleep_ms

from grafcet_complet import Grafcet
import ili9342
from ili9342 import NOIR, BLANC, GRIS, VERT, JAUNE, couleur
from mfrc522_i2c import MFRC522_I2C

ORANGE = couleur(255, 140, 0)
CYCLE_MS = 50            # période FIXE du cycle GRAFCET (lecture de badge : ~30 ms)
DUREE_CHRONO = 7000      # étape 3 : temps normal, en ms
DUREE_FIN = 3000         # étape 4 : « Dépêche-toi ! », en ms
RATES_MAX = 2            # badge considéré retiré après 2 lectures ratées de suite

ecran = ili9342.Ecran()
rfid = MFRC522_I2C(I2C(0, scl=Pin(22), sda=Pin(21), freq=400_000))
bouton_a = Pin(39, Pin.IN)
bouton_c = Pin(37, Pin.IN)

# =============================================================================
# GRAFCET
# =============================================================================

# Entrées surveillées pour les fronts : 0 = bouton A, 1 = badge posé, 2 = bouton C
g = Grafcet(nb_etapes=6, etape_initiale=0, nb_fronts=3)

T = [
    (0, (0,),   (1, 3)),   # T0 : ↑A → DIVERGENCE ET (étapes 1 et 3)
    (1, (1,),   (2,)),     # T1 : ↑badge → +1 point
    (2, (2,),   (1,)),     # T2 : ↓badge → retour étape 1 (BOUCLE)
    (3, (3,),   (4,)),     # T3 : 7 s de chrono
    (4, (4,),   (5,)),     # T4 : 3 s de plus
    (5, (1, 5), (0,)),     # T5 : CONVERGENCE ET → retour veille
]
transitions = [False] * len(T)

score = 0
meilleur = 0
en_jeu = False          # une partie a-t-elle été jouée ?
rates = RATES_MAX       # lectures ratées de suite

# État à afficher, écrit par la boucle GRAFCET, lu par la tâche d'affichage
vue = {
    "etapes": (True, False, False, False, False, False),
    "score": 0,
    "bas": ("A : jouer", BLANC),
}
a_dessiner = _thread.allocate_lock()   # libéré = « il y a du nouveau à dessiner »


def publier(cle, valeur):
    """Écrit une valeur à afficher et réveille la tâche d'affichage si elle a changé."""
    if vue[cle] != valeur:
        vue[cle] = valeur
        if a_dessiner.locked():
            a_dessiner.release()

# =============================================================================
# TÂCHE D'AFFICHAGE
# =============================================================================

POSITION = {          # étape : (centre x, haut y)
    0: (160, 4),
    1: (80, 56),
    2: (80, 104),
    3: (240, 56),
    4: (240, 94),
    5: (240, 132),
}
LE, HE = 36, 26       # taille d'une case d'étape


def trait_h(x1, x2, y):
    ecran.rectangle(min(x1, x2), y, abs(x2 - x1) + 2, 2, BLANC)


def trait_v(x, y1, y2):
    ecran.rectangle(x, min(y1, y2), 2, abs(y2 - y1) + 2, BLANC)


def barre(cx, y, texte):
    """Barre de transition et sa réceptivité."""
    ecran.rectangle(cx - 10, y, 22, 3, BLANC)
    ecran.texte(texte, cx + 16, y - 3, GRIS, NOIR)


def dessiner_fond():
    ecran.remplir(NOIR)
    # étape 0 -> T0 -> divergence ET
    trait_v(160, 30, 46)
    barre(160, 38, "A")
    trait_h(70, 250, 46)
    trait_h(70, 250, 50)                      # double trait = ET
    # branche gauche : 1 -> T1 -> 2 -> T2 -> boucle vers 1
    trait_v(80, 51, 56)
    trait_v(80, 82, 104)
    trait_h(80, 140, 90)                      # départ de la divergence OU
    barre(80, 96, "badge")
    trait_v(80, 130, 146)
    barre(80, 138, "retire")
    trait_h(16, 80, 146)                      # boucle : retour à l'étape 1
    trait_v(16, 52, 146)
    trait_h(16, 80, 52)
    # branche droite : 3 -> T3 -> 4 -> T4 -> 5
    trait_v(240, 51, 56)
    trait_v(240, 82, 94)
    barre(240, 88, "%d s" % (DUREE_CHRONO // 1000))
    trait_v(240, 120, 132)
    barre(240, 126, "%d s" % (DUREE_FIN // 1000))
    trait_v(240, 158, 198)
    # convergence ET (étape 1 par la divergence OU, étape 5) -> T5 -> étape 0
    trait_v(140, 90, 198)
    trait_h(130, 250, 198)
    trait_h(130, 250, 202)                    # double trait = ET
    trait_v(190, 203, 222)
    barre(190, 210, "fin")
    trait_h(190, 310, 222)                    # retour à l'étape 0
    trait_v(310, 17, 222)
    trait_h(178, 310, 17)


def dessiner_etape(i, active):
    cx, y = POSITION[i]
    x = cx - LE // 2
    fond = VERT if active else NOIR
    ecran.rectangle(x, y, LE, HE, BLANC)
    ecran.rectangle(x + 2, y + 2, LE - 4, HE - 4, fond)
    if i == 0:                                # étape initiale : double cadre
        ecran.rectangle(x + 4, y + 4, LE - 8, HE - 8, BLANC)
        ecran.rectangle(x + 5, y + 5, LE - 10, HE - 10, fond)
    ecran.texte(str(i), cx - 7, y + 5, NOIR if active else BLANC, fond, taille=2)


def tache_affichage():
    """Dort jusqu'au prochain changement, redessine ce qui a changé. Sans fin."""
    dessine = {"etapes": [None] * 6, "score": None, "bas": None}
    while True:
        a_dessiner.acquire()                  # bloque ici tant que rien ne change
        etapes = vue["etapes"]                # lecture d'un seul coup (tuple)
        for i in range(6):
            if etapes[i] != dessine["etapes"][i]:
                dessiner_etape(i, etapes[i])
                dessine["etapes"][i] = etapes[i]
        if vue["score"] != dessine["score"]:
            dessine["score"] = vue["score"]
            ecran.texte("%2d pts" % dessine["score"], 4, 4, JAUNE, NOIR, taille=2)
        if vue["bas"] != dessine["bas"]:
            dessine["bas"] = vue["bas"]
            texte, c = dessine["bas"]
            ecran.rectangle(4, 222, 120, 16, NOIR)
            ecran.texte(texte, 4, 222, c, NOIR, taille=2)


# =============================================================================
# CYCLE GRAFCET (aucun dessin ici : on remplit seulement « vue »)
# =============================================================================

def gerer_actions():
    global score, meilleur, en_jeu
    publier("etapes", tuple(g.etapes))        # [C] étapes actives

    if g.rising[0]:                           # veille
        if en_jeu:
            en_jeu = False
            meilleur = max(meilleur, score)
            print("Partie finie :", score, "points - record :", meilleur)
        publier("bas", ("A : jouer", BLANC))
    if g.rising[3]:                           # début de partie (une seule fois, par T0)
        score = 0
        en_jeu = True
        publier("score", 0)
        print("C'est parti !")
    if g.rising[2]:                           # +1 point à chaque badge
        score += 1
        publier("score", score)
    if g.etapes[3] or g.etapes[4]:            # chrono : secondes restantes
        ecoule = g.tempo[3] if g.etapes[3] else DUREE_CHRONO + g.tempo[4]
        restant = max(0, (DUREE_CHRONO + DUREE_FIN - ecoule) // 1000)
        publier("bas", ("%2d s" % restant, ORANGE if g.etapes[4] else BLANC))
    if g.rising[5]:
        publier("bas", ("Stop !", ORANGE))


def affecter_sorties():
    pass   # la sortie (l'écran) est gérée par la tâche d'affichage


def lire_entrees():
    global rates
    if rfid.lire_badge():                     # vu à chaque cycle tant qu'il est posé
        rates = 0
    else:
        rates += 1
    g.entrees[0] = bouton_a.value() == 0
    g.entrees[1] = rates < RATES_MAX          # anti-rebond : 2 lectures ratées = retiré
    g.entrees[2] = bouton_c.value() == 0


def calculer_transitions():
    # Réceptivités pures — le moteur vérifie lui-même les étapes sources (Règle 2)
    transitions[0] = g.fm[0]                  # ↑A
    transitions[1] = g.fm[1]                  # ↑badge (badge posé)
    transitions[2] = g.fd[1]                  # ↓badge (badge retiré)
    transitions[3] = g.tempo[3] > DUREE_CHRONO   # 7 s
    transitions[4] = g.tempo[4] > DUREE_FIN      # 3 s
    transitions[5] = not g.entrees[1]         # pas de badge posé


# =============================================================================
# DÉMARRAGE ET BOUCLE PRINCIPALE (cycle normalisé, période fixe)
# =============================================================================

dessiner_fond()                               # une fois, avant de lancer les deux tâches
_thread.start_new_thread(tache_affichage, ())
print("GRAFCET course pret : A pour jouer, C pour reinitialiser")

debordements = 0
pire_ms = 0
prochain = ticks_ms()

while True:
    debut = ticks_ms()
    if g.fm[2]:                               # bouton C : réinitialisation (Règle 6)
        g.reinitialiser()
        print("Reinitialisation")

    g.franchir(T, transitions)
    g.tick(CYCLE_MS)
    gerer_actions()
    affecter_sorties()
    lire_entrees()
    g.detecter_fronts_entrees()
    calculer_transitions()

    # Contrôle du déterminisme : le cycle doit tenir dans CYCLE_MS
    duree = ticks_diff(ticks_ms(), debut)
    if duree > pire_ms:
        pire_ms = duree
    prochain += CYCLE_MS
    attente = ticks_diff(prochain, ticks_ms())
    if attente > 0:
        sleep_ms(attente)
    else:
        debordements += 1
        print("DEBORDEMENT : cycle de", duree, "ms - total", debordements)
        prochain = ticks_ms()
