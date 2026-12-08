# Atelier 12 — M5Stack et badges RFID (2 h)

Boîtier **M5Stack Core (Basic)** : ESP32 + écran 320 × 240 + 3 boutons, et un **lecteur RFID Grove** (M5Stack, puce MFRC522 en I2C) branché sur le connecteur Grove rouge (port A). Rien à câbler.

Atelier pensé pour travailler **en copier-coller dans Thonny** : chaque manip est un programme complet et testé. On le colle, on prédit ce qu'il va faire, on le lance, puis on le modifie.

Page du site : https://fablab.opentek.fr/ateliers/m5stack-rfid/

## Fichiers à téléverser sur la carte (une fois)

| Fichier | Où le trouver | Pour |
|---|---|---|
| `ili9342.py` | `../cours-exemples/m5stack/` | l'écran (toutes les manips) |
| `mfrc522.py` | `../composants/rc522-rfid/` | le lecteur RFID (manips 4 à 6) |
| `mfrc522_i2c.py` | `../cours-exemples/m5stack/` | le lecteur RFID en I2C (manips 4 à 6) |
| `grafcet_complet.py` | `../avance/grafcet/` | le moteur GRAFCET (manip 6) |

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
| 25 min | Un GRAFCET piloté par deux badges | `manip6_grafcet_badges.py` |
| 10 min | Questions et rangement | |

## À savoir

- **MicroPython générique ESP32** (testé en v1.29.0). Le M5Stack Basic n'a pas de PSRAM : prendre la version sans SPIRAM, sinon un message d'erreur PSRAM s'affiche à chaque démarrage (sans conséquence).
- **Pas de son.** Le haut-parleur (GPIO25) fait chuter la tension quand le boîtier est alimenté par un hub USB : la carte redémarre (« Brownout detector was triggered »). Les manips ne l'utilisent pas.
- **Thonny et un autre programme ne peuvent pas utiliser le port USB en même temps.** Fermer l'un avant d'ouvrir l'autre.
- **Les numéros de badges** des manips 5 et 6 sont ceux de la carte de test : chacun met les siens, lus à la manip 4.
- Le lecteur RFID Grove est alimenté en 5 V par le connecteur, il est prévu pour. Ne jamais brancher un RC522 nu (atelier 08) en 5 V.
- Police intégrée en ASCII pur : pas d'accents sur l'écran.

## Broches

```
Écran   : SCK 18  MOSI 23  MISO 19  CS 14  DC 27  RST 33  rétroéclairage 32
Boutons : A 39   B 38   C 37   (0 = appuyé)
Grove A : SDA 21  SCL 22  (I2C) — lecteur RFID en 0x28
```
