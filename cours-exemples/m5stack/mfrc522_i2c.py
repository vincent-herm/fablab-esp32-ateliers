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
#   rfid = MFRC522_I2C(I2C(0, scl=Pin(22), sda=Pin(21)))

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
        self.init()

    def _wreg(self, reg, val):
        self.i2c.writeto_mem(self.adresse, reg, bytes([val & 0xFF]))

    def _rreg(self, reg):
        return self.i2c.readfrom_mem(self.adresse, reg, 1)[0]

    def version(self):
        return self._rreg(0x37)    # 0x91 = v1.0, 0x92 = v2.0
