# Lecteur RFID MFRC522 en I2C (module Grove M5Stack, adresse 0x28)
# Fablab Ardèche — MicroPython
#
# Réutilise la bibliothèque mfrc522.py de l'atelier RFID (composants/rc522-rfid/) :
# seule la lecture et l'écriture des registres changent. Il faut donc
# téléverser les deux fichiers : mfrc522.py et mfrc522_i2c.py.
#
# Utilisation :
#   from machine import I2C, Pin
#   from mfrc522_i2c import MFRC522_I2C
#   rfid = MFRC522_I2C(I2C(0, scl=Pin(22), sda=Pin(21), freq=400_000))
#
#   numero = rfid.lire_badge()     # "BC:38:C9:49", ou None s'il n'y a pas de badge

from mfrc522 import MFRC522


class MFRC522_I2C(MFRC522):
    def __init__(self, i2c, adresse=0x28):
        self.i2c = i2c
        self.adresse = adresse
        self.rst = None
        self.cs = None
        # tampons utilisés par la bibliothèque d'origine
        self.regBuf = bytearray(4)
        self.blockWriteBuf = bytearray(18)
        self.authBuf = bytearray(12)
        self.wregBuf = bytearray(2)
        self.rregBuf = bytearray(1)
        self.recvBuf = bytearray(16)
        self.recvMv = memoryview(self.recvBuf)
        self._halt = bytearray(4)
        self.init()
        # Délai d'abandon de la puce quand aucun badge ne répond : 10 au lieu de 30
        # (environ 5 ms au lieu de 15 ms). Suffisant pour lire le numéro d'un badge.
        self._wreg(0x2D, 10)

    def _wreg(self, reg, val):
        self.i2c.writeto_mem(self.adresse, reg, bytes([val & 0xFF]))

    def _rreg(self, reg):
        return self.i2c.readfrom_mem(self.adresse, reg, 1)[0]

    def version(self):
        return self._rreg(0x37)    # 0x91 = v1.0, 0x92 = v2.0

    def lire_badge(self):
        """Numéro du badge posé ("AA:BB:CC:DD"), ou None.

        Un badge posé est vu à CHAQUE appel : après la lecture, on le met en veille
        (commande HALT), et REQALL le réveille au tour suivant. Avec REQIDL seul,
        un badge laissé sur le lecteur n'est vu qu'un appel sur deux.
        """
        stat, _ = self.request(self.REQALL)
        if stat != self.OK:
            return None
        stat, uid = self.anticoll()
        if stat != self.OK:
            return None
        numero = ":".join("%02X" % b for b in uid[:4])
        b = self._halt                              # HALT : 0x50 0x00 + CRC
        b[0], b[1] = 0x50, 0x00
        self._assign_crc(b, 2)
        # Le badge ne répond pas à HALT : on l'envoie avec la commande Transmit
        # (0x04), qui n'attend pas de réponse. Transceive (0x0C) attendait le
        # délai complet pour rien : 17 ms de perdues à chaque lecture.
        self._wreg(0x01, 0x00)                      # module au repos
        self._sflags(0x0A, 0x80)                    # vide la FIFO
        for c in b:
            self._wreg(0x09, c)
        self._wreg(0x01, 0x04)                      # Transmit : part tout seul
        return numero
