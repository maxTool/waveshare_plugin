# Design de l'écran

Visuels et maquettes de l'interface 480x480 (ESP32-S3-Touch-LCD-4B), conçus dans Picopixel puis retranscrits en YAML LVGL ESPHome.

## v2 : style néomorphique sombre

| Fichier | Rôle |
|---|---|
| `v2/fond_neumo_480.png` | Fond 480x480 avec le relief précalculé (ombres claires et sombres). À importer comme image plein écran ; les widgets LVGL transparents se posent par-dessus. |
| `v2/maquette_v2_960.png` | Maquette annotée (aperçu x2) avec des valeurs fictives. |
| `v2/neumo.py` | Script Pillow qui régénère les deux images (`python3 neumo.py <dossier_sortie>`). |

Pourquoi un fond précalculé : LVGL ne gère qu'une ombre par objet et le rendu des ombres floues est coûteux sur l'ESP32-S3. Cuire le relief dans une image garde le rendu fluide.

### Géométrie (pixels)

| Zone | Position |
|---|---|
| Cadran central | centre (240, 160), rayon 115 ; creux intérieur rayon 92 |
| Pastille météo | centre (62, 95), rayon 48 |
| Pastille température salon | centre (418, 95), rayon 48 |
| Pastille humidité atelier | centre (62, 215), rayon 48 |
| Pastille lumière bureau | centre (418, 215), rayon 48 |
| Prochain RDV | rectangle 12,290 à 468,340, rayon 25 |
| Lecteur média | rectangle 12,352 à 468,468, rayon 26 ; boutons centrés en (300|360|420, 410) |

### Palette

Fond #1E2130, ombre claire #343950, ombre sombre #0E0F18, texte #CDD0E4 / #80849E, accent violet #8B7CFF, bleu glacier #5AC8FA, ambre #FFB86B.

### Icônes météo (`v2/meteo/`)

16 icônes stylisées en PNG RGBA 48x48, une par état de l'entité `weather` de Home Assistant (le `-` du nom d'état devient `_` dans le nom de fichier). `partlycloudy_night.png` est une variante de nuit, à choisir selon `sun.sun`. `_planche.png` est une planche de contrôle (x2), à ne pas embarquer.

Régénération, éventuellement à une autre taille : `python3 meteo_icons.py v2/meteo 48`.

Côté ESPHome, déclarer chaque fichier dans `image:` avec `type: RGB565` et `transparency: alpha_channel`, puis changer la source d'un widget `image` selon l'état météo.
