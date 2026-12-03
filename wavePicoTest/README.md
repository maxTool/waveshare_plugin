# wavePicoTest

Maquette réalisée dans **Picopixel**, retranscrite en YAML LVGL ESPHome (LVGL 9.6 dans ESPHome 2026.11).
L'export C de Picopixel (LVGL 8) sert de référence de mise en page ; il n'est pas compilé tel quel.

## Écrans

| Écran | Contenu | Navigation |
|---|---|---|
| `screen_1` | Tableau de bord (cadran, arcs, tuiles), fond néomorphique `fond_neumo_480` | « Lumieres » → `screen_2`, « Imprimante » → `screen_3` |
| `screen_2` | Fond néomorphique, bouton `bt_back` | `bt_back` → `screen_1` |
| `screen_3` | Zone de texte, curseur de luminosité, roller, image | roller → `screen_1`, image → `screen_1` |

Les transitions de l'export (fondu ou glissement de 500 ms) sont remplacées par un changement instantané :
le rendu LVGL étant logiciel, une animation plein écran est saccadée. Les substitutions `page_anim` et
`page_anim_time` permettent d'en réessayer une (par exemple `OVER_LEFT` en 200 ms). Le démarrage se fait sur `screen_1`
(l'export Picopixel démarre sur `screen_3`, premier écran de sa liste).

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
| `container_8` + `ri_tools_line_64_ffffff` + `lbl_temp_atelier` | pastille 12,45 100x97 | `sensor.esp_companion_temperature_atelier` |
| `container_3` + `couch_ffffff` + `lbl_temp_salon` | pastille 12,166 100x97 | `sensor.capteur_salon_temperature` |
| `container_2` + `fork_knife_ffffff` + `lbl_temp_cuisine` | pastille 369,44 100x97 | `sensor.capteur_cuisine_temperature` |
| `container_4` + `chart_temp_salon` | pastille 379,173 83x82, bordure noire 5 px | Courbe des 10 derniers relevés du salon (1 point / 10 min) |
| `container_6` + `lbl_meteo` | 12,282 456x70, label vert en 209,27 | État de l'entité météo traduit en français et température extérieure (« Éclaircies · 4,6 °C ») |
| `container_7` + `bt_page_2` / `bt_page_3` | 12,364 456x104 | Boutons de navigation vers `screen_2` et `screen_3` |
| `sl_luminosite` (`screen_3`) | 169,122 202x22, 0..100 | Luminosité de `light.hue_color_lamp_1` (attribut `brightness` 0-255 → %), envoyée à HA au relâchement |
| `txar_texte`, `rl_pages`, `image_1`, `bt_back`, `dropdown_1`, `ri_alarm_snooze_line_ffffff` | voir export | Repris tels quels (navigation ou décor) |

## Images

| Fichier | Origine |
|---|---|
| `images/fond_neumo_480.png` | Identique à `design/v2/fond_neumo_480.png` (vérifié pixel à pixel avec l'export) |
| `images/vortex_113.png` | Extraite de l'export (1254x1254) et réduite à 113x113, sa taille affichée (zoom 23/256) : 25 Ko au lieu de 3 Mo en flash |
| `images/couch_32.png`, `fork_knife_32.png`, `alarm_snooze_32.png` | Icônes blanches 32x32 extraites de l'export (tableau ARGB8888 → PNG avec transparence) |
| `images/tools_31.png` | Icône 64x64 de l'export réduite à 31x31, sa taille affichée (zoom 124/256) |

## Écarts volontaires par rapport à l'export

- **Courbe** : ESPHome n'a pas de widget `chart` ; elle est tracée avec un widget `line` de même taille.
- **Arcs** : l'export ne stylise que la piste (`LV_PART_MAIN`). La piste garde la couleur à faible opacité
  et la partie « valeur » (`indicator`) la reçoit en plein ; la poignée est masquée.
- **`arc_time`** : recentré (10,10 au lieu de 24,24 qui débordait du disque) et passé en cercle complet départ en haut.
- **Textes** : Noto Sans 14 « Label » remplacé par Montserrat 48 (heure), 20 (date) et 16 (pastilles et météo,
  avec accents et « ° », absents de la police par défaut).
- **Libellés des pastilles** : placés en 31,41 en taille automatique dans l'export ; centrés horizontalement
  (`TOP_MID`, y 41) pour que la valeur reste centrée quelle que soit sa longueur.
- **Courbe du salon** : le graphique (124x127) déborde de sa pastille (83x82) comme dans l'export ; la courbe
  est tracée dans la partie visible et la pastille découpe ses coins (`clip_corner`).
- **Luminosité** : la commande `light.turn_on` avec `brightness_pct` part au relâchement du curseur
  (pas à chaque pixel), pour ne pas saturer Home Assistant. Nécessite l'option « Autoriser l'appareil
  à exécuter des actions Home Assistant » sur l'appareil `wavepicotest`.

## Performances

- **Tampon LVGL** : 12 % de l'écran (57,6 Ko), alloué en RAM interne, où le rendu est plus rapide qu'en PSRAM.
- **Compteur FPS / CPU** : le package [`packages/perf_monitor.yaml`](packages/perf_monitor.yaml) active le moniteur
  de performances de LVGL (bas droite de l'écran). L'interrupteur **« Compteur FPS/CPU »** (interface web de l'appareil
  et Home Assistant, section Configuration) l'affiche ou le masque ; masqué par défaut, état conservé au redémarrage.
  Retirer la ligne `perf:` de `packages:` pour l'enlever du firmware.
  Le FPS tombe à 0 quand rien ne bouge, c'est normal : il faut le lire pendant un changement de page ou un glissement.

## Compilation et flash

Workflow [`build-wavepicotest.yml`](../.github/workflows/build-wavepicotest.yml) : mêmes secrets et même procédure
que WaveTest (voir le [README principal](../README.md)). L'appareil apparaît dans Home Assistant sous le nom `wavepicotest`.
