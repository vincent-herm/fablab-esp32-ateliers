# son.py — pilote audio pour l'ESP32 Audio Kit V2.2 (puce audio AC101)
# Fablab Ardèche — MicroPython
#
# À téléverser sur la carte avant les manips (Thonny : Affichage → Fichiers,
# clic droit sur son.py → Téléverser vers /).
#
# Ce que fait ce fichier :
#   - régler la puce audio AC101 (par le bus I2C)
#   - envoyer et recevoir le son (par le bus I2S)
#   - fournir des fonctions simples : note(), bip(), enregistrer(), jouer()
#
# Le son est en mono, 16 bits, 22 050 échantillons par seconde.
# Un échantillon est un nombre entre -32768 et 32767.

from machine import I2S, Pin, SoftI2C, mem32
from array import array
import math
import time

FREQUENCE = 22050  # échantillons par seconde

# --- Broches de la carte ---
I2C_SDA, I2C_SCL = 33, 32      # réglages de la puce audio
I2S_BCK, I2S_WS = 27, 26       # horloges du son
I2S_SORTIE, I2S_ENTREE = 25, 35
AMPLI_HP = 21                  # ampli des haut-parleurs

_ADRESSE = 0x1A                # adresse I2C de l'AC101
_i2c = None
_i2s = None
_sens = None                   # "jouer" ou "enregistrer"


def _ecrire(registre, valeur):
    _i2c.writeto_mem(_ADRESSE, registre, bytes((valeur >> 8, valeur & 0xFF)))


def _lire(registre):
    b = _i2c.readfrom_mem(_ADRESSE, registre, 2)
    return (b[0] << 8) | b[1]


def _horloge_gpio0():
    # L'AC101 a besoin d'une horloge maître (MCLK) sur GPIO0 : on la sort à la main.
    reg = 0x3FF49044
    mem32[reg] = (mem32[reg] & ~(0x7 << 12)) | (1 << 12)
    mem32[0x3FF49000] = 0xFFF0


def _ouvrir(sens):
    global _i2s, _sens
    if _sens == sens:
        return
    if _i2s:
        _i2s.deinit()
    if sens == "jouer":
        _i2s = I2S(0, sck=Pin(I2S_BCK), ws=Pin(I2S_WS), sd=Pin(I2S_SORTIE), mode=I2S.TX,
                   bits=16, format=I2S.MONO, rate=FREQUENCE, ibuf=20000)
    else:
        _i2s = I2S(0, sck=Pin(I2S_BCK), ws=Pin(I2S_WS), sd=Pin(I2S_ENTREE), mode=I2S.RX,
                   bits=16, format=I2S.MONO, rate=FREQUENCE, ibuf=20000)
    _horloge_gpio0()
    _sens = sens


def demarrer(volume=60, gain_micro=3):
    """Allume la puce audio. volume : 0 à 100 (casque). gain_micro : 0 à 7."""
    global _i2c
    _i2c = SoftI2C(sda=Pin(I2C_SDA), scl=Pin(I2C_SCL), freq=100000)
    Pin(AMPLI_HP, Pin.OUT, value=0)
    _ouvrir("jouer")                 # l'horloge doit tourner avant de régler la puce
    _ecrire(0x00, 0x0123)            # remise à zéro
    time.sleep_ms(100)
    if _lire(0x00) != 0x0101:
        raise OSError("Puce audio AC101 introuvable")
    taux = {8000: 0x0000, 11025: 0x1000, 16000: 0x3000, 22050: 0x4000, 44100: 0x7000}[FREQUENCE]
    reglages = (
        (0x58, 0xE880), (0x01, 0x014F), (0x02, 0x8600), (0x03, 0x8B08),
        (0x04, 0x800C), (0x05, 0x800C), (0x06, taux), (0x10, 0x8850),
        (0x11, 0xC000), (0x12, 0xC000), (0x13, 0x2200),
        (0x51, 0x2040),                          # entrée : micro de la carte
        (0x52, 0x8800 | (gain_micro << 12)),     # préampli du micro
        (0x40, 0x8000), (0x50, 0xBBC3), (0x4C, 0xCC00), (0x48, 0x8000),
        (0x54, 0x0081), (0x53, 0xFF80), (0x56, 0xC3C1), (0x56, 0xCB00),
    )
    for registre, valeur in reglages:
        _ecrire(registre, valeur)
    time.sleep_ms(100)
    _ecrire(0x56, 0xFBC0)
    _ecrire(0x58, 0xEAA0)
    regler_volume(volume)


def regler_volume(volume):
    """Volume du casque, de 0 à 100."""
    v = max(0, min(100, volume)) * 63 // 100
    _ecrire(0x56, (_lire(0x56) & ~(0x3F << 4)) | (v << 4))


def jouer(echantillons):
    """Joue un tableau d'échantillons (array('h'))."""
    _ouvrir("jouer")
    vue = memoryview(echantillons)
    for i in range(0, len(echantillons), 2048):
        _i2s.write(vue[i:i + 2048])


def silence(duree_ms):
    jouer(array("h", bytes(FREQUENCE * duree_ms // 1000 * 2)))


def note(frequence, duree_ms, force=0.25):
    """Joue une note pure (sinusoïde). force : 0 à 1.
    On ne calcule qu'une vibration, puis on la répète : c'est instantané."""
    _ouvrir("jouer")
    periode = max(2, round(FREQUENCE / frequence))   # échantillons par vibration
    repetitions = max(1, 2048 // periode)
    amplitude = int(32767 * force)
    bloc = array("h", bytes(2 * periode * repetitions))
    for i in range(periode):
        v = int(amplitude * math.sin(2 * math.pi * i / periode))
        for r in range(repetitions):
            bloc[r * periode + i] = v
    total = FREQUENCE * duree_ms // 1000
    while total > 0:
        k = min(total, len(bloc))
        _i2s.write(memoryview(bloc)[:k])
        total -= k


def bip():
    note(1000, 150, 0.15)
    silence(100)


def enregistrer(secondes):
    """Enregistre le micro pendant `secondes`, renvoie un array('h')."""
    _ouvrir("enregistrer")
    poubelle = bytearray(4096)
    for _ in range(FREQUENCE * 2 * 3 // 10 // 4096 + 1):  # 0,3 s : parasite de démarrage
        _i2s.readinto(poubelle)
    son = array("h", bytes(int(FREQUENCE * secondes) * 2))
    vue = memoryview(son)
    pos = 0
    while pos < len(son):
        pos += _i2s.readinto(vue[pos:pos + 2048]) // 2
    return son


def niveau(echantillons):
    """Crête du son, en % du maximum."""
    crete = 0
    for i in range(0, len(echantillons), 4):
        v = abs(echantillons[i])
        if v > crete:
            crete = v
    return crete * 100 // 32768
