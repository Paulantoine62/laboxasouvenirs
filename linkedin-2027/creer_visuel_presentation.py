# -*- coding: utf-8 -*-
# Visuel de presentation LinkedIn (arrivee sur la plateforme) 1080x1080 FR + EN
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import creer_video as cv
from PIL import Image, ImageDraw, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = cv.SITE
W = H = 1080
CREME = cv.CREME; ENCRE = cv.ENCRE; OR = cv.OR; ORCLAIR = (201, 162, 75)
font = cv.font; spaced = cv.spaced; spaced_w = cv.spaced_w

def rounded(im, r):
    masque = Image.new("L", im.size, 0)
    ImageDraw.Draw(masque).rounded_rectangle((0, 0, im.width-1, im.height-1), r, fill=255)
    out = im.convert("RGBA"); out.putalpha(masque)
    return out

def photo_band(nom, larg, haut):
    im = Image.open(os.path.join(SITE, nom + ".webp")).convert("RGB")
    im = ImageOps.fit(im, (larg, haut), Image.LANCZOS, centering=(0.5, 0.45))
    return rounded(im, 22)

CONTENU = {
 "fr": dict(
   titre=("La borne photo en bois", "des événements d'entreprise"),
   points=["Vos couleurs et votre logo sur chaque tirage",
           "Galerie privée livrée le lendemain de l'événement",
           "Une animation autonome — rien à gérer le jour J"],
   ville=("SAINT-OMER · CALAIS · BOULOGNE · DUNKERQUE · LILLE",),
   bas=("www.laboxasouvenirs.fr", "DEVIS GRATUIT SOUS 24 H · 06 72 51 52 68")),
 "en": dict(
   titre=("The wooden photo booth", "made for corporate events"),
   points=["Your colours and your logo on every print",
           "Private gallery delivered the morning after",
           "A self-running attraction — nothing to manage on the day"],
   ville=("SAINT-OMER · CALAIS · BOULOGNE · DUNKERQUE · LILLE",),
   bas=("www.laboxasouvenirs.fr", "FREE QUOTE WITHIN 24 H · +33 6 72 51 52 68")),
}

def carte(lang, out):
    T = CONTENU[lang]
    im = Image.new("RGB", (W, H), CREME)
    d = ImageDraw.Draw(im)
    # logo en haut
    lg = cv.logo_img(150)
    im.paste(lg, (int(W/2-75), 58), lg)
    # titre serif 2 lignes
    t = 56
    f = font("serifbig", t)
    while t > 36 and max(spaced_w(d, L, f, 2) for L in T["titre"]) > W - 150:
        t -= 2; f = font("serifbig", t)
    y = 265
    for L in T["titre"]:
        d.text((W/2, y), L, font=f, fill=ENCRE, anchor="mm"); y += 72
    d.line((W/2-90, y-6, W/2+90, y-6), fill=OR, width=3)
    # photo centrale
    band = photo_band("img_4792", 960, 330)
    im.paste(band, (int(W/2-480), 400), band)
    # 3 points
    y = 778
    fp = font("sansi", 27)
    for p in T["points"]:
        txt = "—  " + p
        tw = d.textlength(txt, font=fp)
        d.text(((W-tw)/2, y), txt, font=fp, fill=ENCRE)
        y += 50
    # villes
    fv = font("sans", 25)
    spaced(d, W/2, y+16, T["ville"][0], fv, OR, 4)
    # pied : site + devis
    d.text((W/2, y+78), T["bas"][0], font=font("serifbig", 36), fill=ENCRE, anchor="mm")
    fb = font("sans", 20)
    spaced(d, W/2, y+122, T["bas"][1], fb, ENCRE, 3)
    im.save(out, quality=92)
    print("carte:", out)

if __name__ == "__main__":
    for lang, nom in [("fr", "presentation-linkedin.png"), ("en", "presentation-linkedin-en.png")]:
        carte(lang, os.path.join(HERE, nom))
