# Threading — plusieurs tâches sur l'ESP32

Le module `_thread` de MicroPython lance une fonction comme une **tâche** à part : elle tourne en boucle pendant que le programme principal continue le sien. Chacun écrit sa boucle comme s'il était seul.

**Attention : ce n'est pas du vrai parallélisme.** L'ESP32 a bien deux cœurs, mais MicroPython n'exécute **qu'une tâche Python à la fois** : un verrou global (le *GIL*) les fait se passer la main. On peut le vérifier sur la carte :

```python
>>> import sys
>>> sys.implementation._thread
'GIL'
```

Les tâches avancent donc à tour de rôle, très vite : à l'œil, ça semble simultané. Le gain n'est pas de calculer plus, mais d'**écrire plus simplement** deux choses qui attendent chacune de leur côté (un serveur qui attend un client, un capteur qu'on mesure chaque seconde).

---

## Principe

```python
import _thread

def ma_tache():
    while True:
        # ... code qui tourne en boucle, à côté du programme principal
        pass

# Lancer la tâche
_thread.start_new_thread(ma_tache, ())

# Le programme principal continue
while True:
    # ... autre code, qui alterne avec la tâche
    pass
```

---

## Règles importantes

1. **La fonction de la tâche tourne en boucle `while True`** — si elle se termine, la tâche disparaît.
2. **Une tâche n'avance que si les autres lui laissent la main.** `sleep_ms()`, attendre un client réseau ou un verrou laissent la main. Une boucle de calcul sans pause la garde presque pour elle.
3. **Pas de `print()` dans la tâche** si le programme principal en fait aussi (les lignes se mélangent) — préférer écrire dans une variable partagée.
4. **Variables partagées** : un dictionnaire simple suffit pour échanger des données entre les tâches.
5. **Plusieurs tâches sont possibles**, mais chacune réserve de la mémoire : une ou deux en plus du programme principal, c'est raisonnable.
6. **`Ctrl+C` n'arrête que le programme principal** — la tâche continue. Pour tout arrêter : reset (Ctrl+D ou bouton RST).

---

## Pièges mesurés (atelier 12, M5Stack)

Le système ne passe d'une tâche à l'autre que **toutes les 10 ms** environ. Deux conséquences, mesurées sur un GRAFCET à cycle fixe de 50 ms :

- **Une tâche qui se réveille souvent « pour voir » dérègle les autres.** Une tâche d'affichage qui vérifiait toutes les 10 ms s'il y avait du nouveau décalait les cycles de 50 ms entre 40 et 59 ms. Bloquée sur un **verrou** (`_thread.allocate_lock()`) que le programme principal libère quand il y a du nouveau, elle ne coûte plus rien : cycles entre 49 et 51 ms.
- **`sleep_ms()` de moins de 10 ms ne laisse pas la main** : c'est une attente active. Si le programme principal ne laisse que quelques millisecondes libres par cycle, l'autre tâche n'avance presque plus.

Exemple complet : `atelier12-m5stack-rfid/manip7_grafcet_course.py`.

---

## Exemples

| Fichier | Ce qu'il fait |
|---|---|
| `exemple1_deux_leds.py` | LED qui clignote (tâche) + comptage d'un bouton (programme principal) |
| `exemple2_temperature_et_led.py` | LED qui respire en PWM (tâche) + affichage de la température (programme principal) |
| `exemple3_serveur_web_et_capteur.py` | Serveur web (programme principal) + mesure de température en continu (tâche) |
| `exemple4_tout_en_un.py` | Tout ensemble : serveur web, capteur, LED et bouton |

---

## Quand utiliser le threading ?

- **Serveur web + capteurs** : le serveur attend les connexions pendant que les capteurs mesurent
- **Animation + interaction** : une LED ou un écran s'anime pendant qu'on lit des boutons
- **Un affichage lent qui ne doit pas retarder une boucle à cadence fixe** (GRAFCET, régulation)

## Quand NE PAS utiliser le threading ?

- Si une seule boucle `while True` suffit (la plupart des cas simples)
- Pour aller plus vite : deux tâches ne calculent pas plus qu'une seule
- Si les deux tâches ont besoin du même matériel (même bus SPI, même broche)
- Pour des tâches très courtes et régulières (utiliser un `Timer` à la place)
