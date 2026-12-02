"""Génère le fond néomorphique 480x480 et une maquette annotée pour l'écran Waveshare."""
import math, sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W = H = 480
S = 4  # suréchantillonnage pour l'anticrénelage
BASE = (30, 33, 48)
LIGHT = (52, 57, 80)
DARK = (14, 15, 24)
TXT = (205, 208, 228)
TXT2 = (128, 132, 158)
ACC = (139, 124, 255)
ICE = (90, 200, 250)
AMB = (255, 184, 107)
OUT = sys.argv[1]

FB = "/usr/share/fonts/opentype/inter/"
def font(name, size):
    return ImageFont.truetype(FB + name, size * S)


def shape_mask(kind, box, r=0):
    m = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(m)
    b = [v * S for v in box]
    if kind == "circle":
        d.ellipse(b, fill=255)
    else:
        d.rounded_rectangle(b, radius=r * S, fill=255)
    return m


def colour(c):
    return Image.new("RGB", (W * S, H * S), c)


def raised(img, kind, box, r=0, dist=6, blur=10):
    m = shape_mask(kind, box, r)
    for off, col in (((dist, dist), DARK), ((-dist, -dist), LIGHT)):
        sh = ImageChops.offset(m, off[0] * S, off[1] * S).filter(ImageFilter.GaussianBlur(blur * S))
        img.paste(colour(col), (0, 0), sh)
    # léger dégradé sur la face pour l'effet bombé
    face = colour(BASE)
    img.paste(face, (0, 0), m)
    return m


def inset(img, kind, box, r=0, dist=5, blur=7, fill=None):
    m = shape_mask(kind, box, r)
    img.paste(colour(fill or (26, 28, 42)), (0, 0), m)
    inv = ImageChops.invert(m)
    for off, col in (((dist, dist), DARK), ((-dist, -dist), LIGHT)):
        sh = ImageChops.offset(inv, off[0] * S, off[1] * S).filter(ImageFilter.GaussianBlur(blur * S))
        sh = ImageChops.multiply(sh, m)
        img.paste(colour(col), (0, 0), sh)
    return m


def arc(d, cx, cy, r, a0, a1, col, w):
    b = [(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S]
    d.arc(b, a0, a1, fill=col, width=w * S)
    for a in (a0, a1):  # extrémités arrondies
        x = cx + r * math.cos(math.radians(a)) - 0
        y = cy + r * math.sin(math.radians(a))
        rr = w / 2 - 0.5
        d.ellipse([(x - rr) * S, (y - rr + 0) * S, (x + rr) * S, (y + rr) * S], fill=col)


def text(d, xy, s, f, col, anchor="mm"):
    d.text((xy[0] * S, xy[1] * S), s, font=f, fill=col, anchor=anchor)


# ---------- géométrie ----------
CX, CY, CR = 240, 160, 115           # cadran central
PODS = {                              # tuiles rondes
    "meteo": (62, 95), "temp": (418, 95),
    "humi": (62, 215), "light": (418, 215),
}
PR = 48
AGENDA = (12, 290, 468, 340)
MEDIA = (12, 352, 468, 468)


def background():
    img = colour(BASE)
    raised(img, "circle", (CX - CR, CY - CR, CX + CR, CY + CR), dist=8, blur=12)
    inset(img, "circle", (CX - 92, CY - 92, CX + 92, CY + 92), dist=6, blur=8)
    for (x, y) in PODS.values():
        raised(img, "circle", (x - PR, y - PR, x + PR, y + PR), dist=6, blur=9)
    inset(img, "rect", AGENDA, r=25, dist=4, blur=6)
    raised(img, "rect", MEDIA, r=26, dist=7, blur=11)
    for x in (300, 360, 420):  # boutons précédent / lecture / suivant
        rr = 22 if x != 360 else 26
        raised(img, "circle", (x - rr, 410 - rr, x + rr, 410 + rr), dist=4, blur=6)
    inset(img, "rect", (32, 440, 270, 448), r=4, dist=2, blur=3)  # rail de progression
    return img


def overlay(img):
    d = ImageDraw.Draw(img)
    # pistes et arcs (widgets LVGL)
    arc(d, CX, CY, 104, 100, 260, (40, 44, 64), 8)
    arc(d, CX, CY, 104, 280, 440, (40, 44, 64), 8)
    arc(d, CX, CY, 104, 100, 100 + 46, ICE, 8)          # ext. 4,6 °C, remplit du bas vers le haut
    arc(d, CX, CY, 104, 440 - 88, 440, ACC, 8)          # salon 21 °C, mode Reverse
    arc(d, CX, CY, 84, 0, 360, (36, 39, 58), 4)
    arc(d, CX, CY, 84, -90, -90 + 348, ACC, 4)          # secondes
    text(d, (CX, CY - 8), "20:58", font("InterDisplay-Medium.otf", 50), TXT)
    text(d, (CX, CY + 32), "Mer. 2 décembre", font("Inter-Regular.otf", 14), TXT2)

    fv, fl = font("Inter-SemiBold.otf", 20), font("Inter-Regular.otf", 11)
    # météo : lune stylisée
    x, y = PODS["meteo"]
    d.ellipse([(x - 15) * S, (y - 30) * S, (x + 15) * S, (y) * S], fill=(222, 224, 236))
    d.ellipse([(x - 6) * S, (y - 34) * S, (x + 22) * S, (y - 6) * S], fill=BASE)
    text(d, (x, y + 14), "4,6°C", fv, TXT); text(d, (x, y + 32), "Dégagé", fl, TXT2)
    # salon
    x, y = PODS["temp"]
    d.rounded_rectangle([(x - 4) * S, (y - 34) * S, (x + 4) * S, (y - 10) * S], radius=4 * S, outline=ACC, width=2 * S)
    d.ellipse([(x - 7) * S, (y - 14) * S, (x + 7) * S, (y) * S], fill=ACC)
    text(d, (x, y + 14), "21,0°C", fv, TXT); text(d, (x, y + 32), "Salon", fl, TXT2)
    # humidité
    x, y = PODS["humi"]
    d.polygon([(x * S, (y - 34) * S), ((x - 10) * S, (y - 16) * S), ((x + 10) * S, (y - 16) * S)], fill=ICE)
    d.ellipse([(x - 10) * S, (y - 24) * S, (x + 10) * S, (y - 4) * S], fill=ICE)
    text(d, (x, y + 14), "48 %", fv, TXT); text(d, (x, y + 32), "Atelier", fl, TXT2)
    # lumière : bouton allumé avec halo
    x, y = PODS["light"]
    arc(d, x, y, 45, 0, 360, ACC, 2)
    d.ellipse([(x - 11) * S, (y - 34) * S, (x + 11) * S, (y - 12) * S], fill=AMB)
    d.rectangle([(x - 5) * S, (y - 12) * S, (x + 5) * S, (y - 6) * S], fill=(170, 150, 120))
    text(d, (x, y + 14), "ON", fv, AMB); text(d, (x, y + 32), "Bureau", fl, TXT2)

    # agenda
    x0, y0, x1, y1 = AGENDA
    d.rounded_rectangle([(x0 + 14) * S, (y0 + 13) * S, (x0 + 38) * S, (y0 + 37) * S], radius=5 * S, outline=ACC, width=2 * S)
    d.line([(x0 + 14) * S, (y0 + 20) * S, (x0 + 38) * S, (y0 + 20) * S], fill=ACC, width=2 * S)
    text(d, (x0 + 52, y0 + 25), "Demain 09:30", font("Inter-SemiBold.otf", 15), TXT, "lm")
    text(d, (x0 + 168, y0 + 25), "Réunion projet réseau", font("Inter-Regular.otf", 15), TXT2, "lm")
    text(d, (x1 - 18, y0 + 25), "dans 13 h", font("Inter-Medium.otf", 12), AMB, "rm")

    # média
    text(d, (36, 384), "Titre du morceau", font("Inter-SemiBold.otf", 17), TXT, "lm")
    text(d, (36, 408), "Artiste · Album", font("Inter-Regular.otf", 13), TXT2, "lm")
    d.rounded_rectangle([34 * S, 442 * S, 150 * S, 446 * S], radius=2 * S, fill=ACC)
    text(d, (282, 444), "1:42", font("Inter-Regular.otf", 10), TXT2, "lm")
    for x, kind in ((300, "prev"), (360, "play"), (420, "next")):
        c = ACC if kind == "play" else TXT
        if kind == "play":
            d.polygon([((x - 7) * S, 400 * S), ((x - 7) * S, 420 * S), ((x + 10) * S, 410 * S)], fill=c)
        else:
            sgn = -1 if kind == "prev" else 1
            d.polygon([((x - 6 * sgn) * S, 402 * S), ((x - 6 * sgn) * S, 418 * S), ((x + 5 * sgn) * S, 410 * S)], fill=c)
            d.rectangle([(x + 5 * sgn - 1) * S, 402 * S, (x + 5 * sgn + 1) * S, 418 * S], fill=c)
    # barre d'état
    text(d, (240, 20), "●  Wi-Fi   ●  HA", font("Inter-Regular.otf", 10), TXT2)


os.makedirs(OUT, exist_ok=True)
bg = background()
bg.resize((W, H), Image.LANCZOS).save(f"{OUT}/fond_neumo_480.png")
overlay(bg)
bg.resize((W * 2, H * 2), Image.LANCZOS).save(f"{OUT}/maquette_v2_960.png")
print("ok")
