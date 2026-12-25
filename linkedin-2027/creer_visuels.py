# -*- coding: utf-8 -*-
# Génère les visuels LinkedIn 2027 de La Box à Souvenirs (style du site : crème, or, brun, serif).
# ImageGen n'étant pas disponible, tout est dessiné au pinceau Pillow — relance : py -3.12 -I creer_visuels.py
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(HERE, "..", "site", "assets", "img", "logo-box.png")
F = lambda n: os.path.join("C:/Windows/Fonts", n)

CREME = (250, 246, 240)
ENCRE = (35, 28, 22)
OR = (201, 162, 75)
OR_FOnce = (169, 132, 60)
BRUN = (32, 27, 22)
LIGNE = (229, 220, 207)

def texte(d, xy, s, font, fill, esp=0, centre=None):
    """dessine avec interlettrage optionnel ; centre = x du centre voulu"""
    if esp:
        w = sum(d.textlength(c, font=font) + esp for c in s) - esp
        x = (centre - w / 2) if centre is not None else xy[0]
        y = xy[1]
        for c in s:
            d.text((x, y), c, font=font, fill=fill)
            x += d.textlength(c, font=font) + esp
        return w
    if centre is not None:
        w = d.textlength(s, font=font)
        xy = (centre - w / 2, xy[1])
    d.text(xy, s, font=font, fill=fill)
    return d.textlength(s, font=font)

def wrap(d, s, font, maxw):
    mots, lignes, cur = s.split(), [], ""
    for m in mots:
        t = (cur + " " + m).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lignes.append(cur); cur = m
    if cur: lignes.append(cur)
    return lignes

def pastille_logo(img, taille, centre_x, y):
    lg = Image.open(LOGO).convert("RGBA")
    r = taille / lg.height
    lg = lg.resize((int(lg.width * r), taille), Image.LANCZOS)
    img.paste(lg, (centre_x - lg.width // 2, y), lg)
    return lg.height

def cadre(d, W, H, marge, c=OR):
    d.rectangle([marge, marge, W - marge, H - marge], outline=c, width=4)
    d.rectangle([marge + 14, marge + 14, W - marge - 14, H - marge - 14], outline=c, width=1)

# ---------------------------------------------------------------- carte de voeux 1080x1350
def carte_voeux(lang="fr"):
    W, H = 1080, 1350
    img = Image.new("RGB", (W, H), CREME)
    d = ImageDraw.Draw(img)
    cadre(d, W, H, 42)
    if lang == "fr":
        eyebrow, titre1, titre2 = "CARTE DE VŒUX", "Belle année", "2027"
        sous = "Que 2027 vous donne mille occasions de célébrer."
        corps = ("Entreprises, comités d'établissement, salles des fêtes et organisateurs en tous genres : "
                 "merci pour votre confiance. Vos événements nous tiennent à cœur — mariages, anniversaires, "
                 "arbres de Noël, séminaires, lancement de produit — et nous serons à vos côtés toute l'année, "
                 "de la première visite à la dernière photo.")
        puce = "NOUVEAU  ·  laboxasouvenirs.fr : devis en ligne, contrat signé en ligne, galerie photo privée de votre événement."
        bas = "laboxasouvenirs.fr  ·  06 72 51 52 68  ·  Saint-Omer, Pas-de-Calais"
    else:
        eyebrow, titre1, titre2 = "NEW YEAR CARD", "Happy New", "Year 2027"
        sous = "May 2027 bring you a thousand reasons to celebrate."
        corps = ("Companies, works councils, venues and event organisers: thank you for your trust. "
                 "We cherish your events — weddings, birthdays, holiday parties, seminars, product launches — "
                 "and we will be by your side all year long, from the first visit to the last photo.")
        puce = "NEW  ·  laboxasouvenirs.fr : online quotes, e-signed contracts, a private photo gallery of your event."
        bas = "laboxasouvenirs.fr  ·  Pas-de-Calais, northern France  ·  English spoken"
    y = 96
    y += pastille_logo(img, 112, W // 2, y) + 22
    f_eye = ImageFont.truetype(F("georgia.ttf"), 26)
    texte(d, (0, y), eyebrow, f_eye, OR_FOnce, esp=7, centre=W // 2); y += 52
    f_t = ImageFont.truetype(F("georgiab.ttf"), 92)
    texte(d, (0, y), titre1, f_t, ENCRE, centre=W // 2); y += 112
    texte(d, (0, y), titre2, ImageFont.truetype(F("georgiab.ttf"), 142), OR, centre=W // 2); y += 178
    f_s = ImageFont.truetype(F("georgiai.ttf"), 36)
    texte(d, (0, y), sous, f_s, ENCRE, centre=W // 2); y += 76
    # filet + losange
    d.line([W // 2 - 170, y, W // 2 - 16, y], fill=OR, width=2)
    d.line([W // 2 + 16, y, W // 2 + 170, y], fill=OR, width=2)
    d.polygon([(W // 2, y - 8), (W // 2 + 8, y), (W // 2, y + 8), (W // 2 - 8, y)], outline=OR)
    y += 56
    f_c = ImageFont.truetype(F("georgia.ttf"), 33)
    for ln in wrap(d, corps, f_c, 850):
        texte(d, (0, y), ln, f_c, ENCRE, centre=W // 2); y += 50
    y += 26
    # puce nouveau site
    f_p = ImageFont.truetype(F("georgiab.ttf"), 27)
    lignes = wrap(d, puce, f_p, 810)
    hpi = len(lignes) * 44 + 46
    d.rounded_rectangle([100, y, W - 100, y + hpi], radius=18, outline=OR_FOnce, width=3)
    yp = y + 25
    for ln in lignes:
        texte(d, (0, yp), ln, f_p, OR_FOnce, centre=W // 2); yp += 44
    f_b = ImageFont.truetype(F("georgia.ttf"), 26)
    texte(d, (0, y + hpi + 54), bas, f_b, (111, 103, 94), centre=W // 2)
    out = os.path.join(HERE, "voeux-2027-carre.png" if lang == "fr" else "voeux-2027-carre-en.png")
    img.save(out)
    print(out)

# ---------------------------------------------------------------- couverture 1584x396
def couverture(lang="fr"):
    W, H = 1584, 396
    img = Image.new("RGB", (W, H), BRUN)
    d = ImageDraw.Draw(img)
    cadre(d, W, H, 18)
    if lang == "fr":
        nom, tag, ligne3 = "La Box à Souvenirs", "Borne photo en bois véritable", "Hauts-de-France  ·  Livraison & installation  ·  Galerie en ligne incluse"
    else:
        nom, tag, ligne3 = "La Box à Souvenirs", "A real wooden photo booth", "Northern France  ·  Delivery & setup  ·  Online gallery included"
    x = 96
    f_n = ImageFont.truetype(F("georgiab.ttf"), 76)
    d.text((x, 76), nom, font=f_n, fill=CREME)
    f_t = ImageFont.truetype(F("georgiai.ttf"), 34)
    d.text((x, 178), tag, font=f_t, fill=OR)
    f_3 = ImageFont.truetype(F("georgia.ttf"), 26)
    d.text((x, 238), ligne3, font=f_3, fill=(214, 203, 188))
    f_u = ImageFont.truetype(F("georgiab.ttf"), 30)
    d.text((x, 300), "laboxasouvenirs.fr", font=f_u, fill=OR)
    # pastille creme derriere le logo (son texte est brun, sinon illisible sur fond sombre)
    cx, cy, R = W - 96 - 130, H // 2, 138
    d.rounded_rectangle([cx - R, cy - R, cx + R, cy + R], radius=R, fill=CREME)
    lg = Image.open(LOGO).convert("RGBA")
    r = 220 / lg.height
    lg = lg.resize((int(lg.width * r), 220), Image.LANCZOS)
    img.paste(lg, (cx - lg.width // 2, cy - lg.height // 2), lg)
    out = os.path.join(HERE, "couverture-pro.png" if lang == "fr" else "couverture-pro-en.png")
    img.save(out)
    print(out)

carte_voeux("fr"); carte_voeux("en"); couverture("fr"); couverture("en")
