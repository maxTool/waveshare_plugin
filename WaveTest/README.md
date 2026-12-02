# WaveTest

Firmware de test minimal pour valider la chaîne matériel → ESPHome → Home Assistant.

**À l'écran** : titre, état de la connexion à Home Assistant, température du salon,
humidité de l'atelier, bouton de commande des lampes du bureau, bouton tactile avec compteur d'appuis.

| Substitution | Entité par défaut |
|---|---|
| `temp_entity` | `sensor.capteur_salon_temperature` |
| `hum_entity` | `sensor.esp_companion_humidite_atelier` |
| `light_entity` | `light.bureau_grp_lampes_bureau` |

## Fichiers

| Fichier | Rôle |
|---|---|
| `wavetest.yaml` | Configuration principale (substitutions, réseau, interface de test) |
| `packages/board_waveshare_s3_4b.yaml` | Socle matériel réutilisable (écran, tactile, expander, rétroéclairage) |
| `secrets.yaml.example` | Clés attendues dans le `secrets.yaml` d'ESPHome Builder |

## Installation dans ESPHome Builder (2026.4 ou plus récent)

1. Copier `wavetest.yaml` et le dossier `packages/` dans le dossier de configuration ESPHome
   (`/config/esphome/` sous Home Assistant OS).
2. Vérifier que `wifi_ssid`, `wifi_password` et `api_key` existent dans `secrets.yaml`.
3. Adapter si besoin les entités dans les substitutions (tableau ci-dessus).
4. Premier flash en USB (port USB natif), puis mises à jour en OTA.
5. Dans Home Assistant, adopter l'appareil `wavetest` découvert par l'intégration ESPHome.
6. **Obligatoire pour la commande des lampes** : Paramètres > Appareils et services > ESPHome >
   `wavetest` > Configurer, puis cocher « Autoriser l'appareil à exécuter des actions Home Assistant ».

## Résultat attendu

- L'écran s'allume environ 1 s après le démarrage.
- « Home Assistant : connecté » passe au vert une fois l'appareil adopté.
- La température et l'humidité s'affichent dans les deux tuiles.
- La tuile « Lampes bureau » devient orange quand les lampes sont allumées ; un appui les bascule.
- Chaque appui sur le bouton incrémente le compteur.
- Le rétroéclairage est réglable depuis Home Assistant (entité « Rétroéclairage »).
