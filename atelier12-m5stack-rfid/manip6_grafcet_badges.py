# =============================================================================
# Atelier 12 — M5Stack et badges RFID — Manip 6 : un GRAFCET piloté par deux badges
# =============================================================================
# Fablab Ardèche — MicroPython
#
# Matériel : M5Stack Core (Basic) + lecteur RFID Grove (port A)
# Fichiers sur la carte : ili9342.py, mfrc522.py, mfrc522_i2c.py
#   + grafcet_complet.py, le moteur GRAFCET du fablab (avance/grafcet/)
#
# GRAFCET :
#
#   ╔═══════════╗
#   ║ Étape 0   ║  Attente du badge 1          [C] étape 0 en couleur à l'écran
#   ╚═════╤═════╝
#         ┼  T0 : ↑ badge 1   (front montant d'entrée fm[0])
#   ┌─────┴─────┐
#   │ Étape 1   │  Badge 1 accepté,            [C] étape 1 en couleur à l'écran
#   └─────┬─────┘  attente du badge 2
#         ┼  T1 : ↑ badge 2   (front montant d'entrée fm[1])
#         └──────► retour à l'étape 0
#
#   Bouton C : réinitialisation (Règle 6) → retour à l'étape 0 quoi qu'il arrive.
#
# ENTRÉES :
#   g.entrees[0] = badge 1 posé sur le lecteur
#   g.entrees[1] = badge 2 posé sur le lecteur
#   g.entrees[2] = bouton C (GPIO37, actif à 0)
#
# Un mauvais badge ne fait rien : la réceptivité de la transition reste fausse.
#
# DEUX TÂCHES (comme la manip 7) :
#   - la boucle GRAFCET, au cycle FIXE de 50 ms, ne dessine rien : elle écrit
#     l'état à afficher dans le dictionnaire « vue » avec publier() ;
#   - la tâche d'affichage (_thread) dort sur un verrou, se réveille quand « vue »
#     change, redessine ce qui a changé et se rendort. Le dessin ne retarde
#     jamais le GRAFCET.
# =============================================================================

import _thread
from machine import I2C, Pin
from time import ticks_ms, ticks_diff, sleep_ms

from grafcet_complet import Grafcet
import ili9342
from ili9342 import NOIR, BLANC, GRIS, VERT, JAUNE, ROUGE, couleur
from mfrc522_i2c import MFRC522_I2C

# --- Badges : remplace par les numéros de TES deux badges (manip 4) ---
BADGE_1 = "BC:38:C9:49"
BADGE_2 = "54:FD:6B:D9"

CYCLE_MS = 50          # période FIXE du cycle GRAFCET (lecture de badge : ~30 ms)
RATES_MAX = 2          # badge considéré retiré après 2 lectures ratées de suite

# --- Matériel ---
ecran = ili9342.Ecran()
rfid = MFRC522_I2C(I2C(0, scl=Pin(22), sda=Pin(21), freq=400_000))
bouton_c = Pin(37, Pin.IN)
haut_parleur = Pin(25, Pin.OUT, value=0)   # muet : un bip fait chuter la tension sur USB (brownout)

# =============================================================================
# GRAFCET
# =============================================================================

g = Grafcet(nb_etapes=2, etape_initiale=0, nb_fronts=3)

T = [
    (0, (0,), (1,)),    # T0 : badge 1 → étape 1
    (1, (1,), (0,)),    # T1 : badge 2 → retour étape 0
]
transitions = [False] * len(T)

badge_pose = None      # numéro du badge actuellement posé (None : aucun)
rates = 0
dernier_badge = ""

# État à afficher, écrit par la boucle GRAFCET, lu par la tâche d'affichage
vue = {
    "etapes": (True, False),
    "message": ("Etape 0", "badge 1 ?", JAUNE, ""),   # ligne 1, ligne 2, couleur, dernier badge
}
a_dessiner = _thread.allocate_lock()   # libéré = « il y a du nouveau à dessiner »


def publier(cle, valeur):
    """Écrit une valeur à afficher et réveille la tâche d'affichage si elle a changé."""
    if vue[cle] != valeur:
        vue[cle] = valeur
        if a_dessiner.locked():
            a_dessiner.release()


def message(ligne1, ligne2, c):
    publier("message", (ligne1, ligne2, c, dernier_badge))

# =============================================================================
# TÂCHE D'AFFICHAGE
# =============================================================================

ORANGE = couleur(255, 140, 0)
X, L, H = 30, 70, 44            # position et taille des étapes
Y0, Y1 = 40, 140                # ordonnées des deux étapes


def dessiner_fond():
    ecran.remplir(NOIR)
    ecran.texte("GRAFCET RFID", 150, 8, BLANC, NOIR, taille=2)
    # liaisons verticales
    ecran.rectangle(X + L // 2 - 1, Y0 + H, 3, Y1 - Y0 - H, BLANC)
    ecran.rectangle(X + L // 2 - 1, Y1 + H, 3, 26, BLANC)
    # retour à l'étape 0 par la gauche
    ecran.rectangle(8, Y1 + H + 24, X + L // 2 - 6, 3, BLANC)
    ecran.rectangle(8, Y0 - 16, 3, Y1 + H + 27 - (Y0 - 16), BLANC)
    ecran.rectangle(8, Y0 - 16, X + L // 2 - 6, 3, BLANC)
    ecran.rectangle(X + L // 2 - 1, Y0 - 16, 3, 16, BLANC)
    # barres de transition et réceptivités
    ecran.rectangle(X + L // 2 - 14, Y0 + H + 26, 30, 4, BLANC)
    ecran.texte("T0  badge 1", X + L // 2 + 22, Y0 + H + 24, BLANC, NOIR)
    ecran.rectangle(X + L // 2 - 14, Y1 + H + 12, 30, 4, BLANC)
    ecran.texte("T1  badge 2", X + L // 2 + 22, Y1 + H + 10, BLANC, NOIR)


def dessiner_etape(i, active):
    y = Y0 if i == 0 else Y1
    fond = VERT if active else NOIR
    ecran.rectangle(X, y, L, H, BLANC)                     # cadre
    ecran.rectangle(X + 3, y + 3, L - 6, H - 6, NOIR if i == 0 else fond)
    if i == 0:                                             # étape initiale : double cadre
        ecran.rectangle(X + 6, y + 6, L - 12, H - 12, BLANC)
        ecran.rectangle(X + 8, y + 8, L - 16, H - 16, fond)
    ecran.texte(str(i), X + L // 2 - 8, y + H // 2 - 8, NOIR if active else BLANC, fond, taille=2)


def dessiner_message(ligne1, ligne2, c, badge):
    ecran.rectangle(150, 40, 170, 150, NOIR)
    ecran.texte(ligne1, 150, 60, c, NOIR, taille=2)
    ecran.texte(ligne2, 150, 90, c, NOIR, taille=2)
    if badge:
        ecran.texte("dernier badge :", 150, 140, GRIS, NOIR)
        ecran.texte(badge, 150, 156, BLANC, NOIR)


def tache_affichage():
    """Dort jusqu'au prochain changement, redessine ce qui a changé. Sans fin."""
    dessine = {"etapes": [None, None], "message": None}
    while True:
        a_dessiner.acquire()                  # bloque ici tant que rien ne change
        etapes = vue["etapes"]
        for i in range(2):
            if etapes[i] != dessine["etapes"][i]:
                dessiner_etape(i, etapes[i])
                dessine["etapes"][i] = etapes[i]
        if vue["message"] != dessine["message"]:
            dessine["message"] = vue["message"]
            dessiner_message(*dessine["message"])


# =============================================================================
# CYCLE GRAFCET (aucun dessin ici : on remplit seulement « vue »)
# =============================================================================

def gerer_actions():
    publier("etapes", tuple(g.etapes))   # [C] étape active en couleur
    if g.rising[0]:
        message("Etape 0", "badge 1 ?", JAUNE)
    if g.rising[1]:
        message("Etape 1", "badge 2 ?", VERT)
    # Un badge connu présenté au mauvais moment : rien ne change
    if g.etapes[0] and g.fm[1]:
        message("Etape 0", "pas ce badge", ORANGE)
    if g.etapes[1] and g.fm[0]:
        message("Etape 1", "pas ce badge", ORANGE)


def affecter_sorties():
    pass   # la sortie (l'écran) est gérée par la tâche d'affichage


def lire_entrees():
    global dernier_badge, badge_pose, rates
    numero = rfid.lire_badge()          # vu à chaque cycle tant qu'il est posé
    if numero:
        rates = 0
        if numero != badge_pose:        # un badge vient d'être posé
            badge_pose = numero
            dernier_badge = numero
            if numero not in (BADGE_1, BADGE_2):
                message("Etape %d" % (0 if g.etapes[0] else 1), "badge inconnu", ROUGE)
    else:
        rates += 1
        if rates >= RATES_MAX:          # anti-rebond : 2 lectures ratées = retiré
            badge_pose = None
    g.entrees[0] = badge_pose == BADGE_1
    g.entrees[1] = badge_pose == BADGE_2
    g.entrees[2] = bouton_c.value() == 0


def calculer_transitions():
    # Réceptivités pures — le moteur vérifie lui-même les étapes sources (Règle 2)
    transitions[0] = g.fm[0]      # ↑ badge 1
    transitions[1] = g.fm[1]      # ↑ badge 2


# =============================================================================
# DÉMARRAGE ET BOUCLE PRINCIPALE (cycle normalisé, période fixe)
# =============================================================================

dessiner_fond()                           # une fois, avant de lancer les deux tâches
_thread.start_new_thread(tache_affichage, ())
print("GRAFCET RFID pret - badge 1 :", BADGE_1, "- badge 2 :", BADGE_2)

debordements = 0
prochain = ticks_ms()

while True:
    debut = ticks_ms()
    if g.fm[2]:                           # bouton C : réinitialisation (Règle 6)
        g.reinitialiser()
        print("Reinitialisation")

    g.franchir(T, transitions)
    g.tick(CYCLE_MS)
    gerer_actions()
    affecter_sorties()
    lire_entrees()
    g.detecter_fronts_entrees()
    calculer_transitions()

    if g.rising[0] or g.rising[1]:
        print("Etape active :", 0 if g.etapes[0] else 1)

    # Contrôle du déterminisme : le cycle doit tenir dans CYCLE_MS
    prochain += CYCLE_MS
    attente = ticks_diff(prochain, ticks_ms())
    if attente > 0:
        sleep_ms(attente)
    else:
        debordements += 1
        print("DEBORDEMENT : cycle de", ticks_diff(ticks_ms(), debut), "ms - total", debordements)
        prochain = ticks_ms()
