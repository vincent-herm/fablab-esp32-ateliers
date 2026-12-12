# Atelier 13 — Modifier sa voix (2 h)

Carte **ESP32 Audio Kit V2.2** (AI-Thinker) : ESP32 + puce audio **AC101** + micro + prise casque, déjà câblés. Rien à brancher, à part le câble USB (port **UART**) et un casque (prise **EARPHONES**).

Groupe de **4 personnes maximum, en binômes** (une carte et un casque par binôme).

L'animateur installe MicroPython 1.29 **SPIRAM** (`audio-kit/basculer.sh micropython`). Le participant télécharge lui-même `son.py` et les manips depuis la page du site, et les téléverse avec Thonny (Affichage → Fichiers, clic droit → Téléverser vers /). La démo en C vient **à la fin**, sur une deuxième carte.

## Déroulé

| Durée | Étape | Fichier |
|---|---|---|
| 10 min | Du micro au casque : échantillonnage, puce audio, bus I2C et I2S | |
| 10 min | Vérifier la carte | `manip01_verifier_carte.py` |
| 10 min | Premier son : un La à 440 Hz | `manip02_premier_son.py` |
| 15 min | Jouer une mélodie | `manip03_melodie.py` |
| 15 min | S'enregistrer et se réécouter | `manip04_enregistrer.py` |
| 15 min | Voix de chipmunk et voix de géant | `manip05_chipmunk_geant.py` |
| 10 min | Sa voix à l'envers | `manip06_envers.py` |
| 15 min | Ajouter un écho | `manip07_echo.py` |
| 20 min | Démo de l'animateur : modificateur de voix en temps réel réglé depuis un téléphone, puis pourquoi le C (hauteur et timbre réglés séparément) | carte en C (animateur) |

## À savoir

- **Deux mondes** : en MicroPython, on enregistre *puis* on transforme (effets en différé). Le temps réel (enregistrer et jouer en même temps, avec 2 ms de calcul par bloc de 6 ms) demande du C. C'est la conclusion de l'atelier, pas un défaut.
- **Bascule MicroPython ↔ C** (animateur, sur son ordinateur) : `projets/ESP32/audio-kit/basculer.sh micropython` ou `basculer.sh modificateur`. Compter 30 à 40 s par carte. Le code C est dans `projets/ESP32/audio-kit/`.
- **Démo C** : Wi-Fi `Modif-Voix`, mot de passe `modifvoix`, adresse `192.168.4.1`. Effets sur les boutons KEY1 à KEY6 ; KEY3 = transformation (hauteur et timbre), 2ᵉ appui = voix fixe.
- **DIP switch** de la carte : interrupteur 1 sur ON, 2 et 4 sur OFF (sinon KEY2 ne marche pas en démo C).
- **Ne pas appuyer sur BOOT** pendant que le son tourne (BOOT est relié à l'horloge de la puce audio). RST redémarre la carte.
- **Niveaux** : volume 50-60, force des notes 0,25 maximum. Plus fort, la sortie casque grésille.
- **Gain du micro** (`GAIN_MICRO`, manip 04) : 3 par défaut. Monter à 4-5 si on parle loin du micro, descendre à 1-2 si « le son sature ».
- **Thonny** : la carte redémarre à chaque connexion du port série (circuit de reset automatique). Si Thonny n'arrive pas à se connecter, cliquer sur Stop/Redémarrer une seconde fois.
- **Manips 05 et 07** : le calcul en MicroPython prend quelques secondes (66 000 échantillons à traiter un par un) — c'est l'occasion de parler de vitesse de calcul.
- Puce audio **AC101**, pas ES8388 : les tutoriels trouvés en ligne pour « ESP32 Audio Kit » visent souvent l'autre version et ne marchent pas sur cette carte.
