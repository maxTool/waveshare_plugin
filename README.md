# waveshare_plugin

Firmwares ESPHome + LVGL pour l'écran **Waveshare ESP32-S3-Touch-LCD-4B** (480x480 tactile),
intégrés à Home Assistant via l'API native ESPHome.

Chaque sous-dossier est un firmware autonome :

| Dossier | Rôle |
|---|---|
| [`WaveTest/`](WaveTest/) | Firmware de test minimal : affichage, tactile, connexion HA, 2 capteurs et 1 lumière |
| [`wavePicoTest/`](wavePicoTest/) | Maquette Picopixel retranscrite en YAML LVGL : cadran horloge, arcs de température, courbe |

## Matériel

| Élément | Détail |
|---|---|
| SoC | ESP32-S3 N16R8 (16 Mo flash, 8 Mo PSRAM octal) |
| Écran | 4" IPS 480x480, contrôleur ST7701S en RGB 16 bits |
| Tactile | GT911, I2C 0x14 |
| Expander | TCA9554 (compatible `pca9554`), I2C 0x20 : CS/MOSI/CLK du LCD sur EXIO0-2 |
| Bus I2C | SDA GPIO47, SCL GPIO48 |
| Rétroéclairage | GPIO4 (PWM, logique inversée) |

## Crédits

L'initialisation du ST7701S et les timings RGB proviennent du projet MIT
[ESP32-S3-Touch-LCD-4B-ESPHome-Home-Assistant-Voice-Satellite](https://github.com/MatthieuBoulord/ESP32-S3-Touch-LCD-4B-ESPHome-Home-Assistant-Voice-Satellite)
(© 2026 Matthieu Boulord).

## Compilation via GitHub Actions

Chaque push sur `main` touchant `WaveTest/` lance la compilation
(workflow [`build-wavetest.yml`](.github/workflows/build-wavetest.yml), ESPHome 2026.11.1).
Elle peut aussi être lancée à la main : onglet **Actions** > *Build WaveTest* > *Run workflow*.

**Prérequis, une seule fois** : dans *Settings > Secrets and variables > Actions*, créer les secrets
`WIFI_SSID`, `WIFI_PASSWORD` et `API_KEY` (mêmes valeurs que le `secrets.yaml` d'ESPHome Builder).

**Récupérer et flasher le firmware**

1. Onglet **Actions** > dernière exécution réussie > section *Artifacts* > télécharger le zip, puis le décompresser.
2. Premier flash (USB) : ouvrir [web.esphome.io](https://web.esphome.io) dans Chrome ou Edge,
   *Connect*, choisir le port de l'écran, puis *Install* avec le fichier `*.factory.bin`.
3. Mises à jour suivantes (OTA) : ouvrir `http://wavetest.local` (ou l'IP de l'écran),
   section *OTA Update*, puis envoyer le fichier `*.ota.bin`.
