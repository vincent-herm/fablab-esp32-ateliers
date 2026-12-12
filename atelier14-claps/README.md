# Atelier 14 — Claps : piloter l'ESP32 en tapant dans ses mains (1 h 30)

Un **capteur de son à sortie numérique** (micro électret + comparateur LM393, broches OUT, +, G) et la LED bleue de l'ESP32. Quatre manips : compter les claps, un interrupteur à claps, le double clap, puis une serrure à code secret frappé dans les mains.

Atelier pensé pour travailler **en copier-coller dans Thonny** : chaque manip est un programme complet et testé. Chaque fichier contient un bloc « POUR L'IA QUI LIT CE CODE » : on peut le donner tel quel à une IA de discussion pour le faire évoluer, elle aura le contexte matériel.

Page du site : https://fablab.opentek.fr/ateliers/claps/

## Branchement

| Capteur | ESP32 |
|---|---|
| + | 3V3 |
| G | GND |
| OUT | GPIO34 |

Aucune bibliothèque à téléverser.

## Déroulé

| Durée | Étape | Fichier |
|---|---|---|
| 10 min | Brancher, régler la vis du capteur (LED du module éteinte au repos) | |
| 15 min | Compter les claps, découvrir l'anti-rebond | `manip1_compteur.py` |
| 15 min | Un clap allume, un clap éteint | `manip2_interrupteur.py` |
| 20 min | Le double clap : un bruit seul ne déclenche plus rien | `manip3_double_clap.py` |
| 25 min | Le code secret « clap… clap-clap » | `manip4_code_secret.py` |
| bonus | Faire évoluer un programme avec une IA | |

## À savoir (mesuré le 12/12/2026)

- **Au repos, OUT vaut 1 ; il passe à 0 quand il y a du son.**
- **Un clap = une rafale** de 0 et de 1 pendant environ 40 ms (le comparateur hésite autour du seuil). Sans anti-rebond, un clap compte plusieurs fois. Les 4 manips utilisent 200 ms.
- **Le seuil se règle à la vis**, pas dans le code. Le potentiomètre bleu (W104) est **multitour** : jusqu'à 25 tours, et il patine en butée sans bloquer (on a l'impression qu'il tourne dans le vide). Tourner jusqu'à ce que la LED « état » du module s'éteigne au repos, puis revenir doucement jusqu'à ce qu'elle clignote aux claps.
- Le module a **deux LED** : alimentation (toujours allumée) et état (allumée quand le son dépasse le seuil).
- **Code secret** : seul le **rapport** des écarts compte (« long » = au moins 1,5 fois le plus court), pas le tempo. La carte juge dès le dernier coup du code ; si on s'arrête avant, elle juge après un silence de 2 fois le plus long écart. Code bon : LED fixe 3 s ; code faux : rien.
- La LED de la carte (GPIO2) est éteinte au démarrage de chaque manip (`value=0`) : sinon elle garde l'état laissé par le programme précédent.
- GPIO34 est une entrée seule, sans résistance de tirage interne.
- Un premier module, à sortie analogique (AO), ne donnait que 0 V sur AO : écarté. Son programme d'essai reste dans `composants/capteur-son/`.
