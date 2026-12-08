# Pilote minimal de l'écran ILI9342C 320 x 240 du M5Stack Core (Basic)
# Fablab Ardèche — MicroPython
#
# Le M5Stack Basic n'a pas de PSRAM : une image plein écran (150 Ko) ne tient pas en mémoire.
# On dessine donc par morceaux : rectangles pleins et texte agrandi.
#
# Utilisation :
#   import ili9342
#   ecran = ili9342.Ecran()
#   ecran.remplir(ili9342.NOIR)
#   ecran.rectangle(10, 10, 100, 50, ili9342.ROUGE)
#   ecran.texte("Bonjour", 20, 100, ili9342.BLANC, taille=3)

from machine import Pin, SPI
import framebuf
import time

LARGEUR = 320
HAUTEUR = 240


def couleur(r, g, b):
    """Couleur 16 bits (r, g, b de 0 à 255)."""
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)


NOIR = couleur(0, 0, 0)
BLANC = couleur(255, 255, 255)
ROUGE = couleur(255, 0, 0)
VERT = couleur(0, 200, 0)
BLEU = couleur(0, 90, 255)
GRIS = couleur(60, 60, 60)
JAUNE = couleur(255, 210, 0)


class Ecran:
    def __init__(self):
        # Broches natives du bus SPI (VSPI) : 40 MHz possibles
        self.spi = SPI(2, baudrate=40_000_000, sck=Pin(18), mosi=Pin(23), miso=Pin(19))
        self.cs = Pin(14, Pin.OUT, value=1)
        self.dc = Pin(27, Pin.OUT, value=0)
        self.rst = Pin(33, Pin.OUT, value=1)
        self.retro = Pin(32, Pin.OUT, value=0)   # rétroéclairage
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
        self.rst.value(0)
        time.sleep_ms(20)
        self.rst.value(1)
        time.sleep_ms(120)
        self._cmd(0x01)              # réinitialisation logicielle
        time.sleep_ms(150)
        self._cmd(0x11)              # sortie de veille
        time.sleep_ms(120)
        self._cmd(0x3A, b"\x55")     # couleurs 16 bits
        self._cmd(0x36, b"\x08")     # orientation paysage, ordre des couleurs BGR
        self._cmd(0x21)              # inversion des couleurs (nécessaire sur le M5Stack)
        self._cmd(0x29)              # affichage allumé
        time.sleep_ms(20)

    def _zone(self, x, y, l, h):
        self._cmd(0x2A, bytes([x >> 8, x & 0xFF, (x + l - 1) >> 8, (x + l - 1) & 0xFF]))
        self._cmd(0x2B, bytes([y >> 8, y & 0xFF, (y + h - 1) >> 8, (y + h - 1) & 0xFF]))
        self.cs.value(0)
        self.dc.value(0)
        self.spi.write(b"\x2C")
        self.dc.value(1)

    def rectangle(self, x, y, l, h, c):
        """Rectangle plein."""
        self._zone(x, y, l, h)
        ligne = bytes([c >> 8, c & 0xFF]) * l
        for _ in range(h):
            self.spi.write(ligne)
        self.cs.value(1)

    def remplir(self, c):
        self.rectangle(0, 0, LARGEUR, HAUTEUR, c)

    def texte(self, txt, x, y, c=BLANC, fond=NOIR, taille=1):
        """Texte (sans accents) ; taille 1 = 8 pixels par lettre, 2 = 16, 3 = 24..."""
        l, h = 8 * len(txt), 8
        petit = bytearray(l * h // 8)
        fb = framebuf.FrameBuffer(petit, l, h, framebuf.MONO_HLSB)
        fb.text(txt, 0, 0, 1)
        avant = bytes([c >> 8, c & 0xFF]) * taille
        arriere = bytes([fond >> 8, fond & 0xFF]) * taille
        self._zone(x, y, l * taille, h * taille)
        for ly in range(h):
            ligne = b"".join(avant if fb.pixel(lx, ly) else arriere for lx in range(l))
            for _ in range(taille):
                self.spi.write(ligne)
        self.cs.value(1)

    def texte_centre(self, txt, y, c=BLANC, fond=NOIR, taille=1, x0=0, largeur=LARGEUR):
        x = x0 + (largeur - 8 * len(txt) * taille) // 2
        self.texte(txt, max(x, 0), y, c, fond, taille)
