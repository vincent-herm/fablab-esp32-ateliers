# Atelier 03 — Station météo, manip 3 : la météo sur ton téléphone
# Fablab Ardèche — MicroPython
#
# La carte crée son propre réseau WiFi et un petit site web. Sur ton
# téléphone, tu vois la température, la pression et l'humidité, mises à
# jour toutes les 2 secondes. L'écran OLED continue d'afficher en même temps.
#
# COMMENT UTILISER :
#   1. Choisis un NOM_RESEAU qui n'appartient qu'à toi (plusieurs cartes
#      dans la salle : sinon on ne sait plus laquelle est laquelle)
#   2. Lance ce programme dans Thonny
#   3. Téléphone : Réglages → WiFi → ton réseau (mot de passe ci-dessous)
#   4. Navigateur (Safari, Chrome) → tape l'adresse  192.168.4.1
#
# Branchement : le même qu'à la manip 2 (capteur ET écran sur VCC -> 3V3,
#               GND -> GND, SDA -> GPIO21, SCL -> GPIO22)
# À téléverser avant : bme280.py et ssd1306.py
#
# POUR L'IA QUI LIT CE CODE :
# - Carte ESP32 classique, MicroPython 1.21+. Écran SSD1306 128x64 : 16 caractères
#   par ligne (8 px chacun), pas d'accents.
# - bme280.py (fourni avec l'atelier) : BME280(i2c) trouve seul l'adresse 0x76 ou 0x77,
#   lire() renvoie (température en °C, pression en hPa, humidité en %).
#   Avec un BMP280 (sans humidité), l'humidité vaut None.
# - Serveur web minimal avec socket (pas de bibliothèque) : la carte est un
#   point d'accès WiFi (AP_IF), adresse fixe 192.168.4.1.
#   GET /         → la page HTML
#   GET /mesures  → les mesures en JSON, lues par le JavaScript de la page
# - accept() a un délai d'attente d'1 s : quand personne ne demande rien,
#   la boucle rafraîchit l'écran OLED.
# - La page est envoyée par morceaux de 512 octets (un gros send échoue).

from machine import I2C, Pin
import network
import socket
import json
import bme280
import ssd1306

# --- Configuration ---
NOM_RESEAU = "Meteo-Camille"          # à personnaliser
MOT_DE_PASSE = "fablab2026"           # 8 caractères minimum

# --- Capteur et écran (comme à la manip 2) ---
i2c = I2C(0, sda=Pin(21), scl=Pin(22))
capteur = bme280.BME280(i2c)
oled = ssd1306.SSD1306_I2C(128, 64, i2c)

# --- Point d'accès WiFi : la carte crée son propre réseau ---
ap = network.WLAN(network.AP_IF)
ap.active(True)
ap.config(essid=NOM_RESEAU, password=MOT_DE_PASSE, authmode=network.AUTH_WPA_WPA2_PSK)
print("Reseau WiFi :", NOM_RESEAU, " mot de passe :", MOT_DE_PASSE)
print("Adresse     : http://192.168.4.1")

PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:,">
<title>Station meteo</title>
<style>
  body { font-family: -apple-system, sans-serif; background: #0f172a; color: #e2e8f0;
         max-width: 420px; margin: 0 auto; padding: 20px 16px; }
  h1 { text-align: center; font-size: 1rem; letter-spacing: 3px; color: #38bdf8; }
  .carte { background: #1e293b; border-radius: 18px; padding: 18px 20px; margin: 14px 0; }
  .nom { font-size: .75rem; color: #94a3b8; text-transform: uppercase; letter-spacing: 1.5px; }
  .val { font-size: 2.6rem; font-weight: 800; margin-top: 6px; }
  .unite { font-size: 1rem; color: #94a3b8; font-weight: 400; }
  #temp { color: #f97316; } #pres { color: #a78bfa; } #humi { color: #22d3ee; }
  p { text-align: center; font-size: .75rem; color: #64748b; }
</style>
</head>
<body>
<h1>STATION METEO</h1>
<div class="carte"><div class="nom">Temperature</div>
  <div class="val"><span id="temp">--</span> <span class="unite">&deg;C</span></div></div>
<div class="carte"><div class="nom">Pression</div>
  <div class="val"><span id="pres">--</span> <span class="unite">hPa</span></div></div>
<div class="carte"><div class="nom">Humidite</div>
  <div class="val"><span id="humi">--</span> <span class="unite">%</span></div></div>
<p id="etat">Connexion...</p>
<script>
function lire() {
  fetch('/mesures').then(function (r) { return r.json(); }).then(function (m) {
    document.getElementById('temp').textContent = m.temperature.toFixed(1);
    document.getElementById('pres').textContent = m.pression.toFixed(0);
    document.getElementById('humi').textContent =
      m.humidite === null ? 'absent' : m.humidite.toFixed(0);
    document.getElementById('etat').textContent = 'Mis a jour a ' + new Date().toLocaleTimeString();
  }).catch(function () {
    document.getElementById('etat').textContent = 'Carte injoignable';
  });
}
lire();
setInterval(lire, 2000);
</script>
</body>
</html>"""


def afficher_oled(temperature, pression, humidite):
    oled.fill(0)
    oled.text("STATION METEO", 12, 0)
    oled.hline(0, 11, 128, 1)
    oled.text("Temp. {:.1f} C".format(temperature), 0, 20)
    oled.text("Pres. {:.0f} hPa".format(pression), 0, 34)
    if humidite is not None:
        oled.text("Humi. {:.0f} %".format(humidite), 0, 48)
    oled.show()


# --- Serveur web ---
serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
serveur.bind(("", 80))
serveur.listen(5)
serveur.settimeout(1)          # accept() rend la main au bout d'1 s

while True:
    temperature, pression, humidite = capteur.lire()
    afficher_oled(temperature, pression, humidite)

    try:
        conn, adresse = serveur.accept()
    except OSError:
        continue               # personne en 1 s : on remesure et on réaffiche

    try:
        conn.settimeout(3)
        ligne = conn.recv(1024).decode().split("\r\n")[0]

        if "GET /mesures" in ligne:
            mesures = json.dumps({"temperature": temperature,
                                  "pression": pression,
                                  "humidite": humidite})
            conn.send("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n"
                      "Connection: close\r\n\r\n")
            conn.send(mesures)

        elif "GET / " in ligne:
            print("Telephone connecte :", adresse[0])
            conn.send("HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n"
                      "Connection: close\r\n\r\n")
            for i in range(0, len(PAGE), 512):
                conn.send(PAGE[i:i + 512])

        else:
            conn.send("HTTP/1.1 404 Not Found\r\nConnection: close\r\n\r\n")

    except OSError:
        pass                   # connexion coupée par le téléphone : normal
    finally:
        conn.close()
