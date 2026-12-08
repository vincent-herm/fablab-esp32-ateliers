# Atelier 11 — Caméra : ta webcam Wi-Fi (2 h)

Carte **TTGO T-Camera Plus** (LilyGO) : ESP32 + 8 Mo de PSRAM + caméra OV2640 + écran 1,3" 240 × 240 déjà câblés. Rien à brancher, à part le câble USB.

Le pilote de l'écran, `st7789.py`, se trouve dans `../cours-exemples/camera/`. Il faut le téléverser sur la carte (Thonny : Affichage → Fichiers, clic droit → Téléverser vers /).

Page du site : https://fablab.opentek.fr/ateliers/camera/

## Avant l'atelier (formateur)

Le MicroPython standard ne sait pas piloter la caméra. Il faut flasher sur chaque carte la version **TTGO_T_CAMERA_PLUS** du projet [micropython-camera-API](https://github.com/cnadler86/micropython-camera-API/releases) (testé avec v0.6.2, MicroPython 1.27) :

```
esptool --port /dev/cu.usbserial-XXXX erase-flash
esptool --port /dev/cu.usbserial-XXXX --baud 115200 write-flash -z 0x1000 firmware.bin
```

Dans Thonny, la même chose se fait avec Outils → Options → Interpréteur → « Installer ou mettre à jour MicroPython », menu ≡ → « Sélectionner une image MicroPython locale ».

Rester à **115200 bauds** : plus vite, des erreurs de transmission sont apparues sur la carte de test. Brancher la carte directement sur l'ordinateur, sans hub.

## Déroulé

| Durée | Étape | Fichier |
|---|---|---|
| 10 min | Présentation : capteur d'image, JPEG, pourquoi l'ESP32 a besoin de PSRAM | |
| 15 min | Prendre une photo et la télécharger | `manip01_photo.py` |
| 10 min | Installer le pilote de l'écran et le tester | `manip02_ecran.py` |
| 25 min | La caméra filmée sur l'écran, mesurer les images par seconde | `manip03_camera_ecran.py` |
| 30 min | La webcam Wi-Fi : écran + téléphone, boutons Miroir / Retourner | `manip04_camera_web.py` |
| 20 min | Discussion : qui peut voir ta caméra ? | |
| 10 min | Questions et rangement | |

## À savoir

- **Horloge de la caméra à 10 MHz** (`xclk_freq=10_000_000`). Au réglage par défaut (20 MHz), la carte de test ne recevait que des images incomplètes : erreurs `FB-SIZE ... != ...` ou JPEG impossible à décoder. Si l'image casse, baisser cette valeur avant d'accuser le matériel.
- **Écran en SPI à 26 MHz maximum.** Au-delà, l'ESP32 refuse sur ces broches et plante (« Guru Meditation »).
- **Une seule caméra à la fois.** Si un programme précédent tourne encore (ou `main.py`), la caméra est occupée : `Failed to capture initial frame`. Débrancher et rebrancher la carte, ou supprimer `main.py`.
- Police intégrée en ASCII pur : pas d'accents sur l'écran.
- Manip 04 : chaque carte doit avoir son propre `NOM_RESEAU`. Mot de passe du réseau : `fablab2026`, adresse `192.168.4.1`. Environ 6 images par seconde.
- La carte n'est plus fabriquée (remplacée par la T-Camera Plus S3, différente).

## Broches internes

```
Caméra : XCLK 4  SIOD 18  SIOC 23  VSYNC 5  HREF 27  PCLK 25
         D0-D7 : 34 13 26 35 39 38 37 36
Écran  : SCK 21  MOSI 19  CS 12  DC 15  rétroéclairage 2
```
