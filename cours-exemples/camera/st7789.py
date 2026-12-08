# Pilote minimal de l'écran ST7789 240 x 240 de la carte TTGO T-Camera Plus
# Fablab Ardèche — MicroPython
#
# Utilisation :
#   import st7789
#   ecran = st7789.Ecran()
#   ecran.fb.fill(0)                                    # dessiner en mémoire (framebuf)
#   ecran.fb.text("Bonjour", 80, 116, st7789.BLANC)
#   ecran.afficher()                                    # envoyer le dessin vers l'écran
#   ecran.image(pixels)                                 # ou envoyer une image RGB565 déjà prête

from machine import Pin, SPI
import framebuf
import time

LARGEUR = 240
HAUTEUR = 240


def couleur(r, g, b):
    """Couleur pour le framebuf (r, g, b de 0 à 255)."""
    c = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
    # L'écran attend l'octet de poids fort en premier, framebuf l'écrit en second : on échange.
    return ((c & 0xFF) << 8) | (c >> 8)


NOIR = couleur(0, 0, 0)
BLANC = couleur(255, 255, 255)
ROUGE = couleur(255, 0, 0)
VERT = couleur(0, 255, 0)
BLEU = couleur(0, 0, 255)


class Ecran:
    def __init__(self, sck=21, mosi=19, cs=12, dc=15, retro=2):
        # 26 MHz maximum : au-delà, l'ESP32 refuse sur ces broches (et plante)
        self.spi = SPI(1, baudrate=26_000_000, polarity=0, phase=0, sck=Pin(sck), mosi=Pin(mosi))
        self.cs = Pin(cs, Pin.OUT, value=1)
        self.dc = Pin(dc, Pin.OUT, value=0)
        self.retro = Pin(retro, Pin.OUT, value=0)    # rétroéclairage
        self.tampon = bytearray(LARGEUR * HAUTEUR * 2)
        self.fb = framebuf.FrameBuffer(self.tampon, LARGEUR, HAUTEUR, framebuf.RGB565)
        self._init()
        self.retro.value(1)

    def _cmd(self, c, donnees=None):
        self.cs.value(0)
        self.dc.value(0)
        self.spi.write(bytes([c]))
        if donnees:
            self.dc.value(1)
            self.spi.write(donnees)
        self.cs.value(1)

    def _init(self):
        self._cmd(0x01)              # réinitialisation logicielle
        time.sleep_ms(150)
        self._cmd(0x11)              # sortie de veille
        time.sleep_ms(120)
        self._cmd(0x3A, b"\x55")     # couleurs 16 bits (RGB565)
        self._cmd(0x36, b"\x00")     # orientation
        self._cmd(0x21)              # inversion (nécessaire sur ces écrans IPS)
        self._cmd(0x13)              # mode normal
        self._cmd(0x29)              # affichage allumé
        time.sleep_ms(20)

    def image(self, pixels, x=0, y=0, l=LARGEUR, h=HAUTEUR):
        """Envoie un tampon RGB565 (octet de poids fort en premier) de l x h pixels."""
        self._cmd(0x2A, bytes([x >> 8, x & 0xFF, (x + l - 1) >> 8, (x + l - 1) & 0xFF]))
        self._cmd(0x2B, bytes([y >> 8, y & 0xFF, (y + h - 1) >> 8, (y + h - 1) & 0xFF]))
        self.cs.value(0)
        self.dc.value(0)
        self.spi.write(b"\x2C")
        self.dc.value(1)
        self.spi.write(pixels)
        self.cs.value(1)

    def afficher(self):
        """Envoie le dessin du framebuf vers l'écran."""
        self.image(self.tampon)

    def message(self, *lignes):
        """Efface l'écran et écrit quelques lignes centrées (sans accents)."""
        self.fb.fill(NOIR)
        y = (HAUTEUR - 14 * len(lignes)) // 2
        for i, ligne in enumerate(lignes):
            self.fb.text(ligne, (LARGEUR - 8 * len(ligne)) // 2, y + 14 * i, BLANC)
        self.afficher()
