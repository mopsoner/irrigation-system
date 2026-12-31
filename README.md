# Système d'irrigation ESP32

## Déploiement

`main.py` importe plusieurs modules locaux, notamment
`indicators.buzzer` et `connectivity.wifi`. Il ne faut donc pas copier uniquement
`main.py` sur la carte : cela laisserait les dépendances absentes ou dans une
ancienne version.

Depuis la racine du dépôt, déployer toute l'application avec :

```sh
./deploy.sh
```

Le port par défaut est `/dev/ttyUSB0`. Pour utiliser un autre port :

```sh
./deploy.sh /dev/ttyACM0
```

Le script copie les répertoires `actuators`, `cameras`, `connectivity`,
`indicators` et `sensors`, puis les fichiers de configuration et enfin
`main.py`. Il redémarre ensuite la carte. Cette copie complète corrige notamment l'erreur
`ImportError: no module named 'indicators.buzzer'`.

## Caméra OV2640

Le pilote OV2640 est conservé dans le dépôt, mais `main.py` ne l'initialise
pas actuellement : le détecteur PIR a été retiré et le mode capteur de sol
utilise GPIO 34. Pour réactiver la
caméra, il faut d'abord revoir le câblage du capteur et son déclenchement.
Le firmware doit inclure le module MicroPython
`camera` configuré pour le brochage de la carte. Le pilote accepte l'API
fonctionnelle `camera.init()` / `camera.capture()` et l'API objet
`camera.Camera()` avec `capture()` ou `snapshot()`.

Le simple fait que `import camera` fonctionne ne garantit pas qu'il s'agit du
pilote OV2640. Si le message `module camera incompatible` apparaît, vérifier
dans le REPL avec `import camera; print(dir(camera))`, puis installer un firmware
ESP32 avec le pilote caméra natif si aucune des API indiquées ci-dessus n'est
présente.

Lorsqu'il est utilisé, chaque capture est vérifiée avant son enregistrement : une image qui ne
commence pas par la signature JPEG `FF D8` est refusée au lieu de créer un
fichier `.jpg` illisible. Le message `capture non JPEG` signifie que le pilote
renvoie probablement des pixels RGB bruts et doit être configuré en JPEG. Les
anciens fichiers déjà incorrects doivent être supprimés du dossier `/photos`.

## Wi-Fi

Le Wi-Fi ne démarre pas par défaut. Pour réactiver le scan et la connexion,
mettre `WIFI_ENABLED = True` dans `esp32/main.py` et configurer
`esp32/wifi_config.py`.

## Capteur d'humidité du sol HW-390

Connecter `AOUT` à GPIO 34, `VCC` à 3V3 et `GND` à GND. Le programme affiche
le pourcentage d'humidité sur le LCD et la lecture ADC brute (0 à 4095) sur
le port série. Alimenter le
capteur en 3V3 pour garder sa sortie analogique dans la plage de l'ESP32.
Les calibrations configurées sont `SOIL_DRY_RAW = 3000` et `SOIL_WET_RAW = 900`
dans `esp32/main.py`, d'après les mesures fournies. Ajuster ces valeurs avec
les mesures prises dans ta terre sèche et humide.
Le programme lit et affiche les capteurs en continu pendant le test de la
pompe.

La [documentation HW-390 de Sinric Pro](https://github.com/sinricpro/help-docs/blob/master/pages/tutorials/custom-device-types/capacitive-soil-moisture-sensor/HW-390.md)
recommande GPIO 34 (ADC1_CH6) pour ESP32 et indique un exemple de calibration
`DRY=720`, `WET=560` avec une lecture ADC 10 bits. Ces valeurs d'exemple ne
s'appliquent pas directement à la lecture MicroPython 12 bits du projet.

## Pompe et module relais

Le relais est prévu sur GPIO 32. La commande automatique est activée
(`PUMP_ENABLED = True`). Le module est configuré en déclenchement actif à
l'état haut (`PUMP_RELAY_ACTIVE_LOW = False`) : GPIO haut = relais ON, GPIO bas
= relais OFF. Vérifier que le module relais 5 V accepte un signal de commande
3,3 V provenant de l'ESP32.
Le relais reste allumé tant que l'humidité du sol est inférieure à 80 % et
s'éteint dès qu'elle atteint ou dépasse 80 %. En cas d'erreur de lecture des
capteurs, le relais est également coupé. Au démarrage, le pilote commande le
relais à OFF puis lit l'état de sortie GPIO pour initialiser son suivi. Le
seuil et le niveau actif bas du relais sont configurables dans `esp32/main.py`.
Le LCD affiche aussi l'état du relais (`P:ON`, `P:OFF` ou `P:ERR`) à côté de
l'humidité du sol. La console affiche un relevé complet une fois par minute,
avec `Pump: ON`, `Pump: OFF` ou `Pump: ERR`. Les changements d'état de la
pompe restent affichés immédiatement.

Alimenter le module relais selon la tension inscrite sur sa carte. Alimenter
la pompe avec une alimentation séparée de 3 à 4,5 V, capable de fournir son
courant de démarrage. Côté contacts, câbler l'alimentation de la pompe via
COM et NO pour qu'elle reste arrêtée au repos. Ne pas alimenter la pompe
depuis une broche ou le rail 3,3 V de l'ESP32. Le JQC-3FF-S-Z seul ne doit pas
être piloté directement par un GPIO.
