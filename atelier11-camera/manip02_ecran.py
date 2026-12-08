# Atelier 11 — Caméra — Manip 02 : tester l'écran
# Fablab Ardèche — MicroPython
#
# Matériel : carte TTGO T-Camera Plus (écran 1,3" 240 x 240 déjà branché dessus)
# Il faut avoir téléversé st7789.py sur la carte (cours-exemples/camera/).

import time
import st7789
from st7789 import NOIR, BLANC, ROUGE, VERT, BLEU

ecran = st7789.Ecran()

# 1. Trois couleurs, une seconde chacune
for c in (ROUGE, VERT, BLEU):
    ecran.fb.fill(c)
    ecran.afficher()
    time.sleep(1)

# 2. Un cadre et du texte
ecran.fb.fill(NOIR)
ecran.fb.rect(0, 0, 240, 240, BLANC)
ecran.fb.text("haut", 104, 8, BLANC)
ecran.fb.text("ECRAN OK", 88, 116, BLANC)
ecran.afficher()
print("Regarde l'ecran : ECRAN OK dans un cadre blanc")
