# Atelier 11 — Caméra — Manip 03 : la caméra filmée sur l'écran
# Fablab Ardèche — MicroPython
#
# Matériel : carte TTGO T-Camera Plus
# Il faut avoir téléversé st7789.py sur la carte (cours-exemples/camera/).
#
# Chaque image JPEG 320 x 240 est décompressée, recadrée au centre en 240 x 240,
# puis envoyée vers l'écran. Le Shell affiche le nombre d'images par seconde.

import time
import jpeg
import st7789
from camera import Camera, FrameSize, PixelFormat

MIROIR = False      # True : inverse gauche et droite
RETOURNER = False   # True : inverse haut et bas

ecran = st7789.Ecran()
ecran.message("Demarrage...")

cam = Camera(frame_size=FrameSize.QVGA, pixel_format=PixelFormat.JPEG,
             fb_count=2, xclk_freq=10_000_000)
cam.hmirror = MIROIR
cam.vflip = RETOURNER

decodeur = jpeg.Decoder(pixel_format="RGB565_BE",
                        scale_width=320, scale_height=240,      # taille de l'image
                        clipper_width=240, clipper_height=240)  # on garde le centre

images = 0
debut = time.ticks_ms()
while True:
    photo = cam.capture()
    ecran.image(decodeur.decode(photo))
    images += 1
    if images == 20:
        duree = time.ticks_diff(time.ticks_ms(), debut) / 1000
        print("Images par seconde :", round(images / duree, 1))
        images = 0
        debut = time.ticks_ms()
