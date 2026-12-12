# Atelier 12 — M5Stack et badges RFID (2 h)

Boîtier **M5Stack Core (Basic)** : ESP32 + écran 320 × 240 + 3 boutons, et un **lecteur RFID Grove** (M5Stack, puce MFRC522 en I2C) branché sur le connecteur Grove rouge (port A). Rien à câbler.

Atelier pensé pour travailler **en copier-coller dans Thonny** : chaque manip est un programme complet et testé. On le colle, on prédit ce qu'il va faire, on le lance, puis on le modifie.

Page du site : https://fablab.opentek.fr/ateliers/m5stack-rfid/

## Fichiers à téléverser sur la carte (une fois)

| Fichier | Où le trouver | Pour |
|---|---|---|
| `ili9342.py` | `../cours-exemples/m5stack/` | l'écran (toutes les manips) |
| `mfrc522.py` | `../composants/rc522-rfid/` | le lecteur RFID (manips 4, 5, 7 et 8) |
| `mfrc522_i2c.py` | `../cours-exemples/m5stack/` | le lecteur RFID en I2C (manips 4, 5, 7 et 8) |
| `grafcet_complet.py` | `../avance/grafcet/` | le moteur GRAFCET (manips 7 et 8) |

Thonny : Affichage → Fichiers, clic droit sur le fichier → Téléverser vers /.

## Déroulé

| Durée | Étape | Fichier |
|---|---|---|
| 10 min | Installer Thonny, brancher, téléverser `ili9342.py` | |
| 10 min | Ton prénom sur l'écran | `manip1_ecran_prenom.py` |
| 15 min | Trois boutons, trois couleurs | `manip2_boutons_couleurs.py` |
| 15 min | Un compteur à boutons | `manip3_compteur.py` |
| 15 min | Lire le numéro d'un badge | `manip4_lire_badge.py` |
| 20 min | Badge accepté ou refusé | `manip5_badge_accepte.py` |
| 15 min | Un thermomètre d'ambiance (sonde DS18B20 sur G26) | `manip6_thermometre.py` |
| 25 min | Un GRAFCET piloté par deux badges | `manip7_grafcet_badges.py` |
| 10 min | Questions et rangement | |
| bonus | GRAFCET à 6 étapes : divergence ET, boucle en parallèle, divergence OU, convergence ET | `manip8_grafcet_course.py` |

## À savoir

- **MicroPython générique ESP32** (testé en v1.29.0). Le M5Stack Basic n'a pas de PSRAM : prendre la version sans SPIRAM, sinon un message d'erreur PSRAM s'affiche à chaque démarrage (sans conséquence).
- **Pas de son.** Le haut-parleur (GPIO25) fait chuter la tension quand le boîtier est alimenté par un hub USB : la carte redémarre (« Brownout detector was triggered »). Les manips ne l'utilisent pas.
- **Thonny et un autre programme ne peuvent pas utiliser le port USB en même temps.** Fermer l'un avant d'ouvrir l'autre.
- **Les numéros de badges** des manips 5 et 7 sont ceux de la carte de test : chacun met les siens, lus à la manip 4.
- Le lecteur RFID Grove est alimenté en 5 V par le connecteur, il est prévu pour. Ne jamais brancher un RC522 nu (atelier 08) en 5 V.
- Police intégrée en ASCII pur : pas d'accents sur l'écran.
- **`mfrc522.py` corrigé le 08/12/2026** : sans badge, une lecture attendait toujours 2 000 interrogations de la puce (1,5 s en I2C). Elle s'arrête maintenant sur le délai de la puce (25 ms). Utiliser la version du dépôt.
- **Manip 6 : sonde DS18B20** sur adaptateur DFRobot (3 bornes, résistance de 4,7 kΩ intégrée) : + → 3V3, − → GND, D → G26. `onewire` et `ds18x20` sont dans MicroPython, rien à téléverser. Une mesure prend 750 ms ; 85,0 °C = valeur de démarrage (mesure ratée), ignorée.
- **Manips 7 et 8 : cycle de 50 ms.** Une lecture de badge prend environ 30 ms en I2C (réveil, numéro, mise en veille), 12 ms sans badge. `lire_badge()` voit un badge posé à chaque cycle grâce à la commande HALT, envoyée sans attendre de réponse (le badge n'en donne pas) ; avec `REQIDL` seul (manips 4 et 5), il n'est vu qu'un tour sur deux. Le retrait est détecté après 2 lectures ratées, soit environ 100 ms.
- **Manip 7 : une seule boucle, volontairement.** Elle dessine elle-même la case de l'étape qui change : ce cycle-là dure environ 110 ms au lieu de 50 (mesuré : 96 ms sans badge). Sans importance, ce GRAFCET n'a aucune temporisation. Le programme reste lisible pour un débutant.
- **Manip 8 : deux tâches**, parce qu'elle a des temporisations (le moteur compte 50 ms par cycle, un cycle de 110 ms fausserait le chrono). La boucle GRAFCET ne dessine rien : elle écrit l'état à afficher dans un dictionnaire (`publier()`). Une tâche `_thread` dort sur un verrou, se réveille quand l'état change et redessine seulement ce qui a changé. Le dessin peut prendre 200 ms, le GRAFCET garde ses 50 ms. Mesuré sur la carte : cycles entre 49 et 51 ms, zéro débordement, écran à jour en 44 ms en médiane.
- **Pièges mesurés avec `_thread` :** MicroPython sur ESP32 n'exécute qu'une tâche à la fois (verrou GIL, pas de deuxième cœur), et le système ne passe d'une tâche à l'autre que toutes les 10 ms.
  - Une tâche d'affichage qui se réveille toutes les 10 ms « pour voir » décale les cycles de ±10 ms. Une tâche bloquée sur un verrou ne coûte rien.
  - `sleep_ms()` de moins de 10 ms est une attente active qui ne lâche pas la main : si le cycle laisse moins de 10 ms libres, l'affichage n'avance plus. C'est pour ça que la lecture du badge a été raccourcie (38 → 30 ms).
- `ili9342.texte()` fait le gros du travail en C (`framebuf`) : environ 9 ms pour « 12 pts » en taille 2, deux fois plus vite qu'avant.
- Manips 7 et 8 : on dessine le GRAFCET une seule fois, puis on ne redessine que ce qui change. Remplir tout l'écran à chaque cycle serait lent et clignoterait, et une image complète ne tient pas en mémoire (pas de PSRAM).

## Broches

```
Écran   : SCK 18  MOSI 23  MISO 19  CS 14  DC 27  RST 33  rétroéclairage 32
Boutons : A 39   B 38   C 37   (0 = appuyé)
Grove A : SDA 21  SCL 22  (I2C) — lecteur RFID en 0x28
```
