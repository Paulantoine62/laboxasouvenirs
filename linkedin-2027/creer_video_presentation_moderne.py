# -*- coding: utf-8 -*-
# La Box a Souvenirs — video de presentation LINKEDIN, version MOTION DESIGN MODERNE
# Fond anthracite, gros caracteres qui "pop", photos plein format, decoupes dynamiques,
# barre de progression. 1080x1080 · 24 i/s · muet (musique ajoutee dans LinkedIn).
#   py -3.12 -I -X utf8 creer_video_presentation_moderne.py
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import imageio_ffmpeg
import creer_video as cv

W, H, FPS = cv.W, cv.H, cv.FPS
CARBONE = (23, 20, 17)
BLANC = (246, 243, 237)
GRIS = (163, 152, 136)
OR = cv.ORCLAIR
CREME = (250, 246, 240)


def ease(a):
    a = max(0.0, min(1.0, a))
    return a * a * (3 - 2 * a)


def blank():
    return Image.new("RGB", (W, H), CARBONE)


def spaced_l(d, x, y, txt, fnt, fill, tracking=2):
    """spaced centre comme cv.spaced mais aligne a gauche en x."""
    total = cv.spaced_w(d, txt, fnt, tracking)
    cv.spaced(d, x + total / 2, y, txt, fnt, fill, tracking)
    return total


def fitfont(d, txt, debut, mini, maxw, nom="sans", tr=2):
    t = debut
    f = cv.font(nom, t)
    while t > mini and cv.spaced_w(d, txt, f, tr) > maxw:
        t -= 3
        f = cv.font(nom, t)
    return f, t


def logo_card(size, a):
    """Rond logo sur pastille creme, facon icone d'appli."""
    c = Image.new("RGB", (size, size), CREME)
    masque = Image.new("L", (size, size), 0)
    ImageDraw.Draw(masque).rounded_rectangle((0, 0, size - 1, size - 1), int(size * 0.24), fill=255)
    lg = cv.logo_img(int(size * 0.68))
    c.paste(lg, ((size - lg.width) // 2, (size - lg.height) // 2), lg)
    out = Image.new("RGB", (size, size), CARBONE)
    out.paste(c, (0, 0), masque)
    return out


# ---------- scenes : builder(p) -> RGB, p brut 0..1 dans la scene ----------
def sc_intro(p):
    a = ease(p * 1.7)
    im = blank()
    s = int(330 * (0.80 + 0.20 * a))
    carte = logo_card(max(40, s), a)
    im.paste(carte, ((W - carte.width) // 2, (H - carte.height) // 2 - 60))
    return im


def sc_mots(i, mots):
    def sc(p):
        a = ease(p * 2.4)
        im = blank()
        d = ImageDraw.Draw(im, "RGBA")
        y = 260
        for j, mot in enumerate(mots):
            f, t = fitfont(d, mot, 100, 56, W - 180)
            if j < i:
                spaced_l(d, 90, y, mot, f, (96, 88, 78), 2)
                y += int(t * 1.5)
            elif j == i:
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                od = ImageDraw.Draw(ov)
                total = cv.spaced_w(od, mot, f, 2)
                dx = int((1 - a) * (W - 180 - total))
                cv.spaced(od, 90 + dx + total / 2, y, mot, f, OR + (int(255 * a),), 2)
                im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
                break
        return im
    return sc


def sc_photo_full(nom, kicker, titre):
    src = cv.carree(nom)
    def sc(p):
        a = ease(p * 1.8)
        zoom = 1.02 + 0.07 * p
        win = int(1400 / zoom)
        ox = (1400 - win) // 2
        im = src.crop((ox, ox, ox + win, ox + win)).resize((W, H), Image.BILINEAR).convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        for i in range(430):
            y = H - 430 + i
            d.line((0, y, W, y), fill=(12, 10, 7, int(205 * (i / 430) ** 1.5)))
        dy = int((1 - a) * 70)
        d.rectangle([90, H - 335 + dy, 90 + int(74 * a), H - 327 + dy], fill=OR + (int(255 * a),))
        spaced_l(d, 90, H - 300 + dy, kicker, cv.font("sans", 27), OR, 6)
        f, t = fitfont(d, titre, 78, 42, W - 180)
        spaced_l(d, 90, H - 238 + dy, titre, f, BLANC + (int(255 * a),), 2)
        return im
    return sc


def sc_stats(items):
    def sc(p):
        im = blank()
        cols = (180, 540, 900)
        for i, (num, lab) in enumerate(items):
            a = ease((p - i * 0.10) * 3.0)
            dy = int((1 - a) * 55)
            d = ImageDraw.Draw(im, "RGBA")
            fn = cv.font("sans", 118)
            total = cv.spaced_w(d, num, fn, 0)
            cv.spaced(d, cols[i], 350 + dy, num, fn, OR + (int(255 * a),), 0)
            fl = cv.font("sansi", 25)
            tl = cv.spaced_w(d, lab, fl, 4)
            if tl > 330:
                fl = cv.font("sansi", 21); tl = cv.spaced_w(d, lab, fl, 4)
            cv.spaced(d, cols[i], 530 + dy, lab, fl, BLANC + (int(230 * a),), 4)
        return im
    return sc


def sc_logos_dark(titre, sous):
    cards = cv.client_logos()
    def sc(p):
        a = ease(p * 1.8)
        im = blank()
        d = ImageDraw.Draw(im, "RGBA")
        f, _ = fitfont(d, titre, 46, 28, W - 160, tr=10)
        cv.spaced(d, W / 2, int(130 - (1 - a) * 34), titre, f, OR + (int(255 * a),), 10)
        CW, CH, gap = 300, 180, 36
        rows = [cards[:3], cards[3:]]
        for r, row in enumerate(rows):
            n = len(row)
            x0 = (W - (n * CW + (n - 1) * gap)) // 2
            y0 = 340 + r * 250 + int((1 - a) * (45 + r * 35))
            for k, lg in enumerate(row):
                sc2 = lg.copy(); sc2.thumbnail((CW - 34, CH - 34), Image.LANCZOS)
                carte = Image.new("RGB", (CW, CH), (255, 255, 255))
                carte.paste(sc2, ((CW - sc2.width) // 2, (CH - sc2.height) // 2))
                masque = Image.new("L", (CW, CH), int(255 * a))
                m2 = Image.new("L", (CW, CH), 0)
                ImageDraw.Draw(m2).rounded_rectangle((0, 0, CW - 1, CH - 1), 18, fill=255)
                from PIL import ImageChops
                masque = ImageChops.multiply(masque, m2)
                im.paste(carte, (x0 + k * (CW + gap), y0), masque)
        f2, _ = fitfont(d, sous, 28, 20, W - 100, nom="sansi", tr=5)
        cv.spaced(d, W / 2, 830, sous, f2, GRIS + (int(235 * a),), 5)
        return im
    return sc


def sc_zone(t1, t2, villes):
    def sc(p):
        a = ease(p * 1.7)
        im = blank()
        d = ImageDraw.Draw(im, "RGBA")
        f, _ = fitfont(d, t1, 72, 40, W - 140)
        cv.spaced(d, W / 2, int(330 - (1 - a) * 40), t1, f, BLANC + (int(255 * a),), 2)
        w = int(280 * a)
        d.rectangle([(W - w) // 2, 455, (W + w) // 2, 461], fill=OR + (int(255 * a),))
        f2, _ = fitfont(d, t2, 58, 34, W - 160)
        cv.spaced(d, W / 2, 510, t2, f2, BLANC + (int(255 * a),), 2)
        f3, _ = fitfont(d, villes, 26, 18, W - 100, nom="sansi", tr=6)
        cv.spaced(d, W / 2, 655, villes, f3, OR + (int(245 * a),), 6)
        return im
    return sc


def sc_cta(cta):
    big, url, tel, suivi = cta
    def sc(p):
        a = ease(p * 1.8)
        im = blank()
        carte = logo_card(max(40, int(230 * (0.85 + 0.15 * a))), a)
        im.paste(carte, ((W - carte.width) // 2, int(95 - (1 - a) * 25)))
        d = ImageDraw.Draw(im, "RGBA")
        f, _ = fitfont(d, big, 66, 38, W - 160)
        cv.spaced(d, W / 2, int(425 - (1 - a) * 28), big, f, BLANC + (int(255 * a),), 2)
        fu = cv.font("sansi", 36)
        cv.spaced(d, W / 2, 545, url, fu, BLANC + (int(235 * a),), 3)
        w = int(430 * a)
        d.rectangle([(W - w) // 2, 620, (W + w) // 2, 622], fill=(72, 63, 53, int(255 * a)))
        ft = cv.font("sans", 36)
        cv.spaced(d, W / 2, 660, tel, ft, OR + (int(240 * a),), 3)
        fs, _ = fitfont(d, suivi, 27, 20, W - 120, nom="sansi", tr=5)
        cv.spaced(d, W / 2, 815, suivi, fs, GRIS + (int(235 * a),), 5)
        return im
    return sc


TEXTS = {
 "fr": dict(
   mots=("SÉMINAIRES.", "SALONS.", "INAUGURATIONS.", "FÊTES D'ENTREPRISE."),
   photos=[("img_4792", "L'OBJET", "UNE BORNE EN BOIS VÉRITABLE"),
           ("img_4793", "VOTRE IMAGE", "VOTRE LOGO SUR CHAQUE TIRAGE"),
           ("img_4788", "LE LENDEMAIN", "LA GALERIE PRIVÉE LIVRÉE")],
   stats=[("300", "PHOTOS PAR SOIRÉE"), ("0", "ANIMATEUR À PRÉVOIR"), ("24 H", "GALERIE LIVRÉE")],
   logos=("ILS NOUS FONT CONFIANCE", "HÔTELLERIE · DISTRIBUTION · INDUSTRIE · AGRICULTURE"),
   zone=("TOUTES LES HAUTS-DE-FRANCE", "JUSQU'À CHEZ VOUS", "SAINT-OMER · CALAIS · BOULOGNE · DUNKERQUE · LILLE"),
   cta=("DEVIS GRATUIT SOUS 24 H", "www.laboxasouvenirs.fr", "06 72 51 52 68",
        "SUIVEZ NOTRE PAGE POUR NOS ACTUS 2027"),
   sortie="video-presentation-moderne.mp4",
 ),
 "en": dict(
   mots=("SEMINARS.", "TRADE SHOWS.", "OPENINGS.", "HOLIDAY PARTIES."),
   photos=[("img_4792", "THE OBJECT", "A REAL WOOD PHOTO BOOTH"),
           ("img_4793", "YOUR BRAND", "YOUR LOGO ON EVERY PRINT"),
           ("img_4788", "THE DAY AFTER", "A PRIVATE GALLERY DELIVERED")],
   stats=[("300", "PRINTS EVERY NIGHT"), ("0", "STAFF TO MANAGE"), ("24 H", "GALLERY DELIVERED")],
   logos=("THEY TRUST US", "HOSPITALITY · RETAIL · INDUSTRY · AGRICULTURE"),
   zone=("ALL ACROSS NORTHERN FRANCE", "RIGHT TO YOUR DOOR", "SAINT-OMER · LILLE · ARRAS · AMIENS · REIMS"),
   cta=("FREE QUOTE WITHIN 24 H", "www.laboxasouvenirs.fr", "+33 6 72 51 52 68",
        "FOLLOW OUR PAGE FOR 2027 NEWS"),
   sortie="video-presentation-moderne-en.mp4",
 ),
}

TF = {"fade": 11, "slide": 10, "cut": 0}


def run(lang):
    T = TEXTS[lang]
    sortir = os.path.join(cv.HERE, T["sortie"])
    segs = [(sc_intro, 1.4, None),
            (sc_mots(0, T["mots"]), 0.46, "cut"), (sc_mots(1, T["mots"]), 0.46, "cut"),
            (sc_mots(2, T["mots"]), 0.46, "cut"), (sc_mots(3, T["mots"]), 0.62, "cut"),
            (sc_photo_full(*T["photos"][0]), 2.0, "slide"),
            (sc_photo_full(*T["photos"][1]), 2.0, "slide"),
            (sc_photo_full(*T["photos"][2]), 2.0, "slide"),
            (sc_stats(T["stats"]), 1.9, "slide"),
            (sc_logos_dark(*T["logos"]), 2.5, "slide"),
            (sc_zone(*T["zone"]), 1.7, "slide"),
            (sc_cta(T["cta"]), 2.3, "slide")]
    total = sum(d for _, d, _ in segs)
    nimg = int(total * FPS)
    print("duree %.1f s · %d images" % (total, nimg), flush=True)
    wf = imageio_ffmpeg.write_frames(sortir, (W, H), fps=FPS, codec="libx264", quality=8,
                                     pix_fmt_out="yuv420p",
                                     output_params=["-movflags", "+faststart"])
    wf.send(None)
    g = 0

    def send(base):
        nonlocal g
        d = ImageDraw.Draw(base)
        d.rectangle([0, H - 7, int(W * (g / nimg)), H], fill=OR)
        wf.send(base.tobytes())
        g += 1

    last = None
    for builder, dur, trans in segs:
        NF = max(2, int(dur * FPS))
        n = TF[trans] if (trans and last is not None) else 0
        for i in range(n):
            a = ease(i / n)
            inc = builder(i / NF)
            if trans == "fade":
                send(Image.blend(last, inc, a))
            else:
                base = blank()
                base.paste(last, (-int(a * W), 0))
                base.paste(inc, (W - int(a * W), 0))
                send(base)
        for i in range(n, NF):
            send(builder(i / NF))
        last = builder((NF - 1) / NF)
        print("  [%s] %d/%d (%d %%)" % (lang, g, nimg, g * 100 // nimg), flush=True)
    wf.close()
    print("TERMINE:", sortir, "|", round(os.path.getsize(sortir) / 1048576, 1), "Mo", flush=True)


if __name__ == "__main__":
    for lang in ("fr", "en"):
        print("Version moderne", lang, "...", flush=True)
        run(lang)
