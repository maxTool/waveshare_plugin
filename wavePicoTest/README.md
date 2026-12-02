# wavePicoTest

Maquette réalisée dans **Picopixel**, retranscrite en YAML LVGL ESPHome (LVGL 9.6 dans ESPHome 2026.11).
L'export C de Picopixel (LVGL 8) sert de référence de mise en page ; il n'est pas compilé tel quel.

## Correspondance des widgets

| Widget Picopixel | Position / taille | Rôle dans le firmware |
|---|---|---|
| `screen_1` | 480x480, dégradé vertical 0x1C1830 → 0xFFFFFF | Fond |
| `container_5` | 140,40 200x200 | Cadran central |
| `arc_temp_ext` | arc gauche 100°→260°, -10..40 | Température extérieure (attribut `temperature` de l'entité météo) |
| `arc_temp_salon` | arc droit 280°→80°, 10..30, sens inverse | `sensor.capteur_salon_temperature` |
| `container_1` | disque 172x172 | Fond du cadran |
| `arc_time` | cercle 152x152 | Secondes de la minute en cours |
| `lbl_time` / `lbl_date` | centre du cadran | Heure et date (HA) |
| `container_4` + `chart_temp_salon` | 348,147 120x127 | Courbe des 10 derniers relevés du salon (1 point / 10 min) |
| `container_2` | 348,12 120x127, bordure | Vide (à définir) |
| `container_3` | 12,147 120x127 | Vide (à définir) |
| `container_6` | 12,282 456x70 | Vide (agenda prévu) |
| `container_7` | 12,364 456x104 | Vide (lecteur Spotify prévu) |

## Écarts volontaires par rapport à l'export

- **Courbe** : ESPHome n'a pas de widget `chart` ; elle est tracée avec un widget `line` de même taille.
- **Arcs** : l'export ne stylise que la piste (`LV_PART_MAIN`). La piste garde la couleur à faible opacité
  et la partie « valeur » (`indicator`) la reçoit en plein ; la poignée est masquée.
- **`arc_time`** : recentré (10,10 au lieu de 24,24 qui débordait du disque) et passé en cercle complet départ en haut.
- **Textes** : Noto Sans 14 « Label » remplacé par Montserrat 48 (heure) et 20 (date).

## Compilation et flash

Workflow [`build-wavepicotest.yml`](../.github/workflows/build-wavepicotest.yml) : mêmes secrets et même procédure
que WaveTest (voir le [README principal](../README.md)). L'appareil apparaît dans Home Assistant sous le nom `wavepicotest`.
