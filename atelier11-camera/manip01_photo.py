# Atelier 11 — Caméra — Manip 01 : prendre une photo
# Fablab Ardèche — MicroPython
#
# Matériel : carte TTGO T-Camera Plus (caméra OV2640 déjà branchée dessus)
# MicroPython spécial caméra installé (voir le README de l'atelier).
#
# La photo est enregistrée sur la carte sous le nom photo.jpg.
# Pour la voir : Thonny > Affichage > Fichiers, clic droit sur photo.jpg > Télécharger,
# puis ouvre-la sur ton ordinateur.

from camera import Camera, FrameSize, PixelFormat

# 10 MHz : à 20 MHz (réglage par défaut), les images arrivent incomplètes sur cette carte
cam = Camera(frame_size=FrameSize.QVGA,         # 320 x 240 pixels
             pixel_format=PixelFormat.JPEG,     # image déjà compressée
             xclk_freq=10_000_000)

print("Capteur :", cam.get_sensor_name())

for i in range(5):              # les premières images sont souvent trop claires ou trop sombres
    cam.capture()

photo = bytes(cam.capture())
print("Taille de la photo :", len(photo), "octets")

with open("photo.jpg", "wb") as f:
    f.write(photo)
print("Enregistrée sous photo.jpg")

cam.deinit()                    # libère la caméra pour le programme suivant
