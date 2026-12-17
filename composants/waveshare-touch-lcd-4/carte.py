# carte.py — Waveshare ESP32-S3-Touch-LCD-4 : broches et mise en route
# Fablab Ardèche — Carte : ESP32-S3-Touch-LCD-4 (versions V1 à V3)
# -----------------------------------------------------------------------
# Regroupe les numéros de broches relevés dans la documentation officielle
# de Waveshare (16/12/2026) et prépare le TCA9554.
#
# ATTENTION : la V4 de la carte n'a plus de TCA9554 (une puce CH32V003 le
# remplace) : ce fichier ne convient qu'aux versions V1 à V3. La version
# se lit sur la sérigraphie sous la nappe de l'écran (aucune marque = V1.0).
#
# STATUT : NON TESTÉ sur la carte. Les niveaux « actif » (rétroéclairage,
# buzzer) sont à confirmer à la première mise sous tension.
# -----------------------------------------------------------------------

from machine import Pin, I2C
import time
from tca9554 import TCA9554

# --- Broches de l'ESP32-S3 ---------------------------------------------
I2C_SDA = 15          # tactile, horloge, TCA9554 (V2 et V3)
I2C_SCL = 7
I2C_SDA_V1 = 8        # V1 seulement : le TCA9554 a son propre bus
I2C_SCL_V1 = 9
TACTILE_INT = 16
RS485_RX = 43
RS485_TX = 44
CAN_RX = 0
CAN_TX = 6
SD_MOSI = 1
SD_SCK = 2
SD_MISO = 4
LCD_SPI_SDA = 1       # initialisation de l'écran (SPI 3 fils)
LCD_SPI_SCL = 2
LCD_CS = 42
LCD_PCLK = 41
LCD_HSYNC = 38
LCD_VSYNC = 39
LCD_DE = 40

# --- Sorties du TCA9554 (EXIO) -----------------------------------------
EXIO_TACTILE_RST = 0
EXIO_RETRO = 1        # BL_EN
EXIO_ECRAN_RST = 2
EXIO_SD_CS = 3
EXIO_BUZZER = 5       # BEE_EN
EXIO_DO1 = 7          # sortie numérique


def ouvrir_i2c(version=2, frequence=400000):
    """Renvoie le bus I2C du TCA9554. version = 1, 2 ou 3."""
    if version == 1:
        return I2C(1, sda=Pin(I2C_SDA_V1), scl=Pin(I2C_SCL_V1), freq=frequence)
    return I2C(0, sda=Pin(I2C_SDA), scl=Pin(I2C_SCL), freq=frequence)


def demarrer(i2c):
    """Met la carte dans un état sûr et renvoie le TCA9554.

    - carte SD désélectionnée (CS à 1) : à faire AVANT d'initialiser
      l'écran, car la SD partage le bus SPI avec lui ;
    - buzzer, sortie DO1 et rétroéclairage à 0.
    """
    ex = TCA9554(i2c)
    ex.sortie(EXIO_SD_CS, 1)
    ex.sortie(EXIO_BUZZER, 0)
    ex.sortie(EXIO_DO1, 0)
    ex.sortie(EXIO_RETRO, 0)
    ex.sortie(EXIO_ECRAN_RST, 1)
    ex.sortie(EXIO_TACTILE_RST, 1)
    return ex


def reset_ecran(ex):
    """Impulsion de remise à zéro de l'écran (durées à valider)."""
    ex.ecrire(EXIO_ECRAN_RST, 0)
    time.sleep_ms(20)
    ex.ecrire(EXIO_ECRAN_RST, 1)
    time.sleep_ms(120)


def reset_tactile(ex):
    """Impulsion de remise à zéro du tactile (durées à valider)."""
    ex.ecrire(EXIO_TACTILE_RST, 0)
    time.sleep_ms(10)
    ex.ecrire(EXIO_TACTILE_RST, 1)
    time.sleep_ms(50)


def rs485():
    """UART du bornier RS-485 (direction gérée par la carte).

    GPIO43 est aussi la console série après un reset : la configurer ici
    en UART1 la détache de la console. À valider sur la carte.
    """
    from machine import UART
    return UART(1, baudrate=9600, tx=Pin(RS485_TX), rx=Pin(RS485_RX))
