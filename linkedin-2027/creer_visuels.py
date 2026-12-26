# -*- coding: utf-8 -*-
# Visuels LinkedIn 2027 — palette exacte du site (crème #faf6f0, encre #231c16, or #c9a24b),
# carte de voeux avec vraies photos d'événements + logos des entreprises partenaires.
# Relance : py -3.12 -I creer_visuels.py
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site", "assets", "img")
LOGO = os.path.join(SITE, "logo-box.png")
F = lambda n: os.path.join("C:/Windows/Fonts", n)

CREME = (250, 246, 240)
ENCRE = (35, 28, 22)
OR = (201, 162, 75)
OR_FOnce = (169, 132, 60)
MUTE = (111, 103, 94)
LOGOS = ["barriere.png", "ingeo.png", "mousquetaires.png", "najeti.png", "rte.png", "tecnomat.png"]
PHOTOS = ["img_4790.webp", "img_5064.webp", "img_4792.webp", "img_4793.webp"]

def save_robuste(img, out):
    import io, time
    buf = io.BytesIO(); img.save(buf, format="PNG")
    for i in range(15):
        try:
            with open(out, "wb") as f: f.write(buf.getvalue())
            return
        except OSError:
            time.sleep(1.2)
    raise OSError("fichier verrouille: " + out)

def texte(d, xy, s, font, fill, esp=0, centre=None):
    if esp:
        w = sum(d.textlength(c, font=font) + esp for c in s) - esp
        x = (centre - w / 2) if centre is not None else xy[0]
        for c in s:
            d.text((x, xy[1]), c, font=font, fill=fill)
            x += d.textlength(c, font=font) + esp
        return w
    if centre is not None:
        xy = (centre - d.textlength(s, font=font) / 2, xy[1])
    d.text(xy, s, font=font, fill=fill)
    return d.textlength(s, font=font)

def photo_coupee(nom, w, h, rayon=18):
    im = Image.open(os.path.join(SITE, nom)).convert("RGB")
    im = ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(0.5, 0.45))
    masque = Image.new("L", (w, h), 0)
    ImageDraw.Draw(masque).rounded_rectangle([0, 0, w - 1, h - 1], radius=rayon, fill=255)
    im.putalpha(masque)
    return im

def pastille_logo(img, taille, cx, y):
    lg = Image.open(LOGO).convert("RGBA")
    r = taille / lg.height
    lg = lg.resize((int(lg.width * r), taille), Image.LANCZOS)
    img.paste(lg, (cx - lg.width // 2, y), lg)
    return taille

# ---------------------------------------------------------------- carte de voeux 1080x1350
def carte_voeux(lang="fr"):
    W, H = 1080, 1350
    img = Image.new("RGB", (W, H), CREME)
    d = ImageDraw.Draw(img)
    if lang == "fr":
        titre = "Belle année 2027"
        sous = "Nos événements vous accompagnent toute l'année."
        confiance = "ILS NOUS FONT CONFIANCE"
        bas = "laboxasouvenirs.fr  ·  06 72 51 52 68  ·  Hauts-de-France"
    else:
        titre = "Happy New Year 2027"
        sous = "Turning your events into keepsakes, all year long."
        confiance = "TRUSTED BY"
        bas = "laboxasouvenirs.fr  ·  Northern France  ·  English spoken"
    y = 66
    y += pastille_logo(img, 92, W // 2, y) + 22
    f_t = ImageFont.truetype(F("georgiab.ttf"), 76)
    while d.textlength(titre, font=f_t) > W - 180:
        f_t = ImageFont.truetype(F("georgiab.ttf"), f_t.size - 2)
    texte(d, (0, y), titre, f_t, ENCRE, centre=W // 2); y += 100
    texte(d, (0, y), sous, ImageFont.truetype(F("georgiai.ttf"), 31), MUTE, centre=W // 2); y += 62
    # grille de 4 photos
    m = 90; gap = 16
    pw = (W - 2 * m - gap) // 2
    ph = int(pw * 0.66)
    for i, p in enumerate(PHOTOS):
        x = m + (i % 2) * (pw + gap)
        yy = y + (i // 2) * (ph + gap)
        img.paste(photo_coupee(p, pw, ph), (x, yy), photo_coupee(p, pw, ph))
    y += 2 * ph + gap + 44
    texte(d, (0, y), confiance, ImageFont.truetype(F("georgia.ttf"), 21), OR_FOnce, esp=5, centre=W // 2); y += 44
    # logos sur pastilles blanches
    n = len(LOGOS); lgap = 16
    lw = (W - 2 * m - (n - 1) * lgap) // n
    lh = int(lw * 0.577)
    for i, nom in enumerate(LOGOS):
        x = m + i * (lw + lgap)
        d.rounded_rectangle([x, y, x + lw, y + lh], radius=10, fill=(255, 255, 255))
        lg = Image.open(os.path.join(SITE, "logos", nom)).convert("RGB")
        r = min((lw - 22) / lg.width, (lh - 18) / lg.height)
        lg = lg.resize((int(lg.width * r), int(lg.height * r)), Image.LANCZOS)
        img.paste(lg, (x + (lw - lg.width) // 2, y + (lh - lg.height) // 2))
    texte(d, (0, H - 120), bas, ImageFont.truetype(F("georgia.ttf"), 25), MUTE, centre=W // 2)
    out = os.path.join(HERE, "voeux-2027-carre.png" if lang == "fr" else "voeux-2027-carre-en.png")
    save_robuste(img, out); print(out)

# ---------------------------------------------------------------- couverture page entreprise 1128x191
def couverture_entreprise(lang="fr"):
    W, H = 1128, 191
    img = Image.new("RGB", (W, H), CREME)
    d = ImageDraw.Draw(img)
    if lang == "fr":
        accroche = "La borne photo de tous vos événements d'entreprise"
        liste = "SÉMINAIRES · ARBRES DE NOËL · CSE · INAUGURATIONS"
    else:
        accroche = "The photo booth for all your corporate events"
        liste = "SEMINARS · HOLIDAY PARTIES · OPENINGS · LAUNCHES"
    x0, x1 = 292, W - 60
    f_a = ImageFont.truetype(F("georgiab.ttf"), 40)
    while d.textlength(accroche, font=f_a) > x1 - x0:
        f_a = ImageFont.truetype(F("georgiab.ttf"), f_a.size - 1)
    ya = 46
    d.text((x0, ya), accroche, font=f_a, fill=ENCRE)
    d.line([x0, ya + 60, x0 + 56, ya + 60], fill=OR, width=2)
    texte(d, (x0, ya + 80), liste, ImageFont.truetype(F("georgia.ttf"), 19), OR_FOnce, esp=3)
    f_u = ImageFont.truetype(F("georgia.ttf"), 20)
    d.text((x1 - d.textlength("laboxasouvenirs.fr", font=f_u), H - 46), "laboxasouvenirs.fr", font=f_u, fill=MUTE)
    out = os.path.join(HERE, "couverture-entreprise.png" if lang == "fr" else "couverture-entreprise-en.png")
    save_robuste(img, out); print(out)

# ---------------------------------------------------------------- couverture profil 1584x396
def couverture(lang="fr"):
    W, H = 1584, 396
    img = Image.new("RGB", (W, H), CREME)
    d = ImageDraw.Draw(img)
    if lang == "fr":
        nom, tag, liste = "La Box à Souvenirs", "Borne photo en bois véritable", "MARIAGES · FÊTES D'ENTREPRISE · HAUTS-DE-FRANCE"
    else:
        nom, tag, liste = "La Box à Souvenirs", "A real wooden photo booth", "WEDDINGS · CORPORATE EVENTS · NORTHERN FRANCE"
    x = 150
    d.text((x, 112), nom, font=ImageFont.truetype(F("georgiab.ttf"), 72), fill=ENCRE)
    d.line([x, 210, x + 64, 210], fill=OR, width=2)
    d.text((x, 232), tag, font=ImageFont.truetype(F("georgiai.ttf"), 32), fill=OR_FOnce)
    texte(d, (x, 288), liste, ImageFont.truetype(F("georgia.ttf"), 22), MUTE, esp=3)
    f_u = ImageFont.truetype(F("georgia.ttf"), 24)
    d.text((W - 80 - d.textlength("laboxasouvenirs.fr", font=f_u), H - 62), "laboxasouvenirs.fr", font=f_u, fill=MUTE)
    out = os.path.join(HERE, "couverture-pro.png" if lang == "fr" else "couverture-pro-en.png")
    save_robuste(img, out); print(out)

carte_voeux("fr"); carte_voeux("en")
couverture_entreprise("fr"); couverture_entreprise("en")
couverture("fr"); couverture("en")
