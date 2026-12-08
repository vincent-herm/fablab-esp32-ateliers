# Atelier 11 — Caméra — Manip 04 : ta webcam Wi-Fi (écran + téléphone)
# Fablab Ardèche — MicroPython
#
# Matériel : carte TTGO T-Camera Plus
# Il faut avoir téléversé st7789.py sur la carte (cours-exemples/camera/).
#
# La carte crée son propre réseau Wi-Fi. Sur le téléphone : se connecter au réseau,
# puis ouvrir http://192.168.4.1 dans Safari ou Chrome.
# L'image s'affiche en même temps sur l'écran de la carte et sur le téléphone.
# Les boutons « Miroir » et « Retourner » corrigent le sens de l'image ;
# le réglage est gardé dans config.json, même après un redémarrage.

import gc
import json
import network
import select
import socket
import time

import jpeg
import st7789
from camera import Camera, FrameSize, PixelFormat

NOM_RESEAU = "Camera-01"        # à changer : un nom différent pour chaque carte de la salle
MOT_DE_PASSE = "fablab2026"     # 8 caractères minimum (WPA2)
CONFIG = "config.json"


def lire_config():
    try:
        with open(CONFIG) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"hmirror": False, "vflip": False}


def ecrire_config(cfg):
    with open(CONFIG, "w") as f:
        json.dump(cfg, f)


# --- Écran ---
ecran = st7789.Ecran()
ecran.message("Demarrage...")

# --- Caméra : JPEG 320 x 240, recadré au centre en 240 x 240 pour l'écran ---
cfg = lire_config()
# 10 MHz : à 20 MHz (réglage par défaut), les images arrivent incomplètes sur cette carte
cam = Camera(frame_size=FrameSize.QVGA, pixel_format=PixelFormat.JPEG, jpeg_quality=80,
             fb_count=2, xclk_freq=10_000_000)
cam.hmirror = cfg["hmirror"]
cam.vflip = cfg["vflip"]
decodeur = jpeg.Decoder(pixel_format="RGB565_BE", scale_width=320, scale_height=240,
                        clipper_width=240, clipper_height=240)

# --- Wi-Fi : point d'accès protégé par mot de passe ---
ap = network.WLAN(network.AP_IF)
ap.active(True)
ap.config(essid=NOM_RESEAU, password=MOT_DE_PASSE, authmode=network.AUTH_WPA2_PSK)
while not ap.active():
    time.sleep(0.1)
ip = ap.ifconfig()[0]
print("Wi-Fi :", NOM_RESEAU, "- ouvrir http://%s" % ip)

PAGE = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Camera</title>
<style>
body{font-family:system-ui,sans-serif;margin:0;padding:1rem;background:#111;color:#eee;text-align:center}
img{width:100%;max-width:640px;border-radius:6px;background:#222;min-height:120px}
button{font-size:1.1rem;padding:.6rem 1.2rem;margin:.5rem;border:0;border-radius:6px;background:#3a7;color:#fff}
#etat{color:#aaa;font-size:.9rem}
</style></head><body>
<h1>Camera</h1>
<img id="v" alt="image de la caméra">
<p id="etat">connexion...</p>
<p><button onclick="go('hmirror')">Miroir &harr;</button>
<button onclick="go('vflip')">Retourner &updownarrow;</button></p>
<script>
const v = document.getElementById('v'), etat = document.getElementById('etat');
let n = 0;
function next(){ v.src = '/photo.jpg?t=' + Date.now(); }
v.onload = () => { etat.textContent = 'images reçues : ' + (++n); next(); };
v.onerror = () => { etat.textContent = 'pas d\\'image de la caméra, nouvel essai...'; setTimeout(next, 1000); };
function go(k){ fetch('/basculer?' + k); }
next();
</script></body></html>"""

derniere_image = None


def traiter(client):
    requete = client.recv(1024).decode()
    ligne = requete.split("\r\n", 1)[0]
    if ligne.startswith("GET /photo.jpg"):
        if derniere_image:
            client.send(b"HTTP/1.1 200 OK\r\nContent-Type: image/jpeg\r\nCache-Control: no-store\r\n\r\n")
            client.send(derniere_image)
        else:
            client.send(b"HTTP/1.1 503 Service Unavailable\r\n\r\n")
    elif ligne.startswith("GET /basculer?"):
        cle = ligne.split("?", 1)[1].split(" ", 1)[0]
        if cle in ("hmirror", "vflip"):
            cfg[cle] = not cfg[cle]
            setattr(cam, cle, cfg[cle])
            ecrire_config(cfg)
        client.send(b"HTTP/1.1 204 No Content\r\n\r\n")
    elif ligne.startswith("GET /hotspot-detect") or ligne.startswith("GET /generate_204"):
        # Tests de connexion des téléphones : on répond « tout va bien » pour éviter la fenêtre de portail.
        client.send(b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n"
                    b"<HTML><HEAD><TITLE>Success</TITLE></HEAD><BODY>Success</BODY></HTML>")
    elif ligne.startswith("GET / "):
        client.send(b"HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\n\r\n")
        client.send(PAGE.encode())
    else:
        client.send(b"HTTP/1.1 404 Not Found\r\n\r\n")


serveur = socket.socket()
serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
serveur.bind(socket.getaddrinfo("0.0.0.0", 80)[0][-1])
serveur.listen(4)
attente = select.poll()
attente.register(serveur, select.POLLIN)

echecs = 0
while True:
    # 1. Une image de la caméra -> écran
    try:
        image = cam.capture()
        if not image:
            raise OSError("image vide")
        derniere_image = bytes(image)
        cam.free_buffer()
        ecran.image(decodeur.decode(derniere_image))
        echecs = 0
    except Exception as e:
        echecs += 1
        if echecs == 5:
            print("Camera : pas d'image ->", e)
            ecran.message("Camera :", "pas d'image", "", "Wi-Fi " + NOM_RESEAU, ip)
        time.sleep_ms(100)

    # 2. Les visiteurs de la page web (sans bloquer l'écran)
    for _ in attente.poll(0):
        client, adresse = serveur.accept()
        try:
            client.settimeout(2)
            traiter(client)
        except OSError as e:
            print("Erreur web :", e)
        finally:
            client.close()
    gc.collect()
