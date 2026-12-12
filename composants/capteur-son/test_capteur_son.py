# Test du capteur de son (module micro + comparateur, broches DO + G AO)
# Fablab Ardèche — MicroPython
#
# Branchement sur un ESP32 classique :
#   +  -> 3V3   (pas 5 V : la sortie AO dépasserait 3,3 V)
#   G  -> GND
#   AO -> GPIO34   (sortie analogique : le niveau du son)
#   DO -> GPIO27   (sortie tout-ou-rien : 0 ou 1 selon le seuil)
#
# La vis du potentiomètre bleu règle le seuil de DO.
# Tourner jusqu'à ce que la LED du module s'éteigne dans le silence,
# puis claquer des mains : la LED du module et la LED de l'ESP32 s'allument.
#
# Le Shell affiche une barre : plus elle est longue, plus le son est fort.

from machine import ADC, Pin
import time

ao = ADC(Pin(34))
ao.atten(ADC.ATTN_11DB)          # mesure de 0 à 3,3 V
do = Pin(27, Pin.IN)
led = Pin(2, Pin.OUT)            # LED bleue de la carte ESP32

print("Parle, siffle ou claque des mains. Stop pour arrêter.")

while True:
    # Le son fait osciller AO autour d'une valeur moyenne :
    # on mesure l'écart entre le plus haut et le plus bas pendant 50 ms.
    mini, maxi = 4095, 0
    debut = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), debut) < 50:
        v = ao.read()
        if v < mini:
            mini = v
        if v > maxi:
            maxi = v
    ecart = maxi - mini

    # Selon les modules, DO vaut 1 ou 0 quand le son dépasse le seuil.
    seuil_depasse = do.value()
    led.value(seuil_depasse)

    barre = "#" * min(60, ecart // 10)
    print("{:4d}  DO={}  {}".format(ecart, seuil_depasse, barre))
