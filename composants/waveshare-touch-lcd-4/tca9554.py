# tca9554.py — Pilote MicroPython de l'extension d'entrées/sorties TCA9554
# Fablab Ardèche — Composant : TCA9554 (8 broches, I2C)
# -----------------------------------------------------------------------
# Le TCA9554 ajoute 8 broches (EXIO0 à EXIO7) commandées par l'I2C.
# Sur la Waveshare ESP32-S3-Touch-LCD-4, elles servent à remettre à zéro
# l'écran et le tactile, allumer le rétroéclairage, choisir la carte SD
# et commander le buzzer.
#
# Quatre registres seulement :
#   0 = lecture des broches    1 = sortie
#   2 = inversion de polarité  3 = direction (1 = entrée, 0 = sortie)
#
# STATUT : écrit d'après la fiche du composant, NON TESTÉ sur la carte.
# -----------------------------------------------------------------------

_REG_ENTREE = 0
_REG_SORTIE = 1
_REG_DIRECTION = 3

ADRESSE_DEFAUT = 0x20   # A0, A1, A2 à la masse. Vérifier avec i2c.scan().


class TCA9554:
    def __init__(self, i2c, adresse=ADRESSE_DEFAUT):
        self.i2c = i2c
        self.adresse = adresse
        # Au démarrage du composant, toutes les broches sont des entrées.
        # On relit l'état réel pour ne rien changer à ce qui est déjà réglé.
        self._sortie = self._lire(_REG_SORTIE)
        self._direction = self._lire(_REG_DIRECTION)

    def _lire(self, registre):
        return self.i2c.readfrom_mem(self.adresse, registre, 1)[0]

    def _ecrire(self, registre, valeur):
        self.i2c.writeto_mem(self.adresse, registre, bytes([valeur & 0xFF]))

    def mode(self, broche, sortie):
        """Règle la broche 0-7 en sortie (True) ou en entrée (False)."""
        self._controle(broche)
        if sortie:
            self._direction &= ~(1 << broche)
        else:
            self._direction |= (1 << broche)
        self._ecrire(_REG_DIRECTION, self._direction)

    def ecrire(self, broche, niveau):
        """Met la broche 0-7 à 1 ou à 0 (elle doit être réglée en sortie)."""
        self._controle(broche)
        if niveau:
            self._sortie |= (1 << broche)
        else:
            self._sortie &= ~(1 << broche)
        self._ecrire(_REG_SORTIE, self._sortie)

    def lire(self, broche):
        """Lit la broche 0-7 : renvoie 0 ou 1."""
        self._controle(broche)
        return (self._lire(_REG_ENTREE) >> broche) & 1

    def sortie(self, broche, niveau=0):
        """Raccourci : règle la broche en sortie avec un niveau de départ.

        Le niveau est écrit AVANT de passer la broche en sortie : elle ne
        fait pas un aller-retour par l'ancien niveau.
        """
        self.ecrire(broche, niveau)
        self.mode(broche, True)

    @staticmethod
    def _controle(broche):
        if not 0 <= broche <= 7:
            raise ValueError("broche entre 0 et 7")
