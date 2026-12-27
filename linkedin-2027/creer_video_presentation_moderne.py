# -*- coding: utf-8 -*-
# La Box a Souvenirs — video de presentation LINKEDIN, version MOTION DESIGN MODERNE
# Fond anthracite, gros titres, plein format, decoupes dynamiques, barre de progression.
# 1080x1080 · 24 images/s · muet (la musique est ajoutee dans LinkedIn)
#   py -3.12 creer_video_presentation_moderne.py
import os
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageOps

import creer_video as cv

W, H, FPS = cv.W, cv.H, cv.FPS
CARBONE = (23, 20, 17)
BLANC = (246, 243, 237)
GRIS = (150, 140, 125)
OR = cv.OR
CREME = (247, 241, 230)
LOGO = cv.LOGO1

F_NUM = cv.font("segoesb", 120)
F_URL = cv.font("segoeui", 34)


def blank():
    return Image.new("RGBA", (W, H), CARBONE + (255,))


def fitfont(texte, taille, mini, maxw):
    t = taille
    while t > mini and cv.spaced_w(texte, cv.font("segoesb", t), 0) > maxw:
        t -= 3
    return cv.font("segoesb", t), t


def card(size, rayon):
    c = Image.new("RGBA", (size, size), CREME + (255,))
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size - 1, size - 1], rayon, fill=255)
    c.putalpha(m)
    return c


def logo_card(size, y, a):
    c = card(size, int(size * 0.24))
    lg = LOGO.resize((int(size * 0.66), int(size * 0.66)), Image.LANCZOS)
    lg = cv.center_image(lg, c, int(size * 0.10), alpha=255)
    s = max(24, int(size * (0.82 + 0.18 * a)))
    lg2 = c.resize((s, s), Image.LANCZOS)
    return cv.center_image(lg2, blank(), y, alpha=int(255 * a))


# ---------- scenes ----------
def sc_intro(p):
    a = cv.ease(min(1.0, p * 1.7))
    return logo_card(340, int(370 - (1 - a) * 40), a)


MOTS = None

def sc_mots(i):
    def sc(p):
        im = blank()
        d = ImageDraw.Draw(im)
        a = cv.ease(min(1.0, p * 2.4))
        y = 270
        for j, mot in enumerate(MOTS):
            f, t = fitfont(mot, 104, 60, W - 180)
            txt = cv.spaced(mot, f, (0, 0, 0, 255), 2)
            if j < i:
                im.alpha_composite(txt, (90, y))
            elif j == i:
                dx = int((1 - a) * (W - 90 - txt.width))
                lay = Image.new("RGBA", txt.size, (0, 0, 0, 0))
                lay.paste(txt, mask=txt)
                lay.putalpha(Image.new("L", txt.size, int(255 * a)))
                im.alpha_composite(lay, (90 + dx, y))
            y += int(t * 1.55)
        return im
    return sc


def sc_photo_full(src, kicker, titre):
    def sc(p):
        a = cv.ease(p)
        im = cv.fit_image(src, (W, H), p).convert("RGBA")
        g = Image.new("L", (W, 430), 0)
        gd = ImageDraw.Draw(g)
        for yy in range(430):
            gd.line([(0, yy), (W, yy)], fill=int(205 * (yy / 430) ** 1.5))
        noir = Image.new("RGBA", (W, 430), (10, 8, 6, 255))
        im.paste(noir, (0, H - 430), g)
        dy = int((1 - a) * 70)
        d = ImageDraw.Draw(im)
        d.rectangle([90, H - 330 + dy, 90 + int(70 * a), H - 323 + dy], fill=OR + (255,))
        k = cv.spaced(kicker, cv.font("segoesb", 26), OR + (255,), 6)
        im.alpha_composite(k, (90, H - 292 + dy))
        f, t = fitfont(titre, 80, 42, W - 180)
        tt = cv.spaced(titre, f, (0, 0, 0, 255), 2)
        lay = Image.new("RGBA", tt.size, (0, 0, 0, 0))
        lay.paste(tt, mask=tt)
        lay.putalpha(Image.new("L", tt.size, int(255 * a)))
        im.alpha_composite(lay, (90, H - 232 + dy))
        return im
    return sc


def sc_stats(items):
    def sc(p):
        im = blank()
        cols = [180, 540, 900]
        for i, (num, lab) in enumerate(items):
            a = cv.ease(min(1.0, max(0.0, (p - i * 0.10) * 3.0)))
            dy = int((1 - a) * 50)
            n = cv.spaced(num, F_NUM, (0, 0, 0, 255), 0)
            lay = Image.new("RGBA", n.size, (0, 0, 0, 0))
            lay.paste(n, mask=n)
            lay.putalpha(Image.new("L", n.size, int(255 * a)))
            im.alpha_composite(lay, (cols[i] - n.width // 2, 380 + dy))
            l = cv.spaced(lab, cv.font("segoeui", 24), BLANC + (255,), 4)
            lay2 = Image.new("RGBA", l.size, (0, 0, 0, 0))
            lay2.paste(l, mask=l)
            lay2.putalpha(Image.new("L", l.size, int(220 * a)))
            im.alpha_composite(lay2, (cols[i] - l.width // 2, 545 + dy))
        return im
    return sc


def sc_logos_dark(titre, sous):
    log = cv.client_logos()
    def sc(p):
        a = cv.ease(p)
        im = blank()
        t = cv.spaced(titre, cv.font("segoesb", 44), OR + (255,), 10)
        im.alpha_composite(t, ((W - t.width) // 2, int(120 - (1 - a) * 30)))
        CW, CH, gap = 300, 180, 36
        rows = [log[:3], log[3:]]
        for r, row in enumerate(rows):
            n = len(row)
            tw = n * CW + (n - 1) * gap
            x0 = (W - tw) // 2
            y0 = 330 + r * 250 + int((1 - a) * (40 + r * 30))
            for i, lg in enumerate(row[:n]):
                lg = cv.center_image(lg, Image.new("RGBA", (CW, CH), (255, 255, 255, 255)), (CH - lg.height) // 2)
                carte = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
                dd = ImageDraw.Draw(carte)
                dd.rounded_rectangle([0, 0, CW - 1, CH - 1], 18, fill=(255, 255, 255, 255),
                                     outline=(240, 234, 222, 255), width=2)
                carte.alpha_composite(lg)
                carte = carte.resize((CW, CH), Image.LANCZOS)
                carte.putalpha(Image.new("L", (CW, CH), int(255 * a)))
                im.alpha_composite(carte, (x0 + i * (CW + gap), y0))
        s = cv.spaced(sous, cv.font("segoeui", 26), GRIS + (255,), 5)
        im.alpha_composite(s, ((W - s.width) // 2, 830))
        return im
    return sc


def sc_zone(t1, t2, villes):
    def sc(p):
        a = cv.ease(min(1.0, p * 1.6))
        im = blank()
        d = ImageDraw.Draw(im)
        f, t = fitfont(t1, 74, 42, W - 140)
        tt = cv.spaced(t1, f, (0, 0, 0, 255), 2)
        lay = Image.new("RGBA", tt.size, (0, 0, 0, 0))
        lay.paste(tt, mask=tt)
        lay.putalpha(Image.new("L", tt.size, int(255 * a)))
        im.alpha_composite(lay, ((W - tt.width) // 2, int(330 - (1 - a) * 36)))
        d.rectangle([(W - int(260 * a)) // 2, 470, (W + int(260 * a)) // 2, 476], fill=OR + (255,))
        f2, _ = fitfont(t2, 60, 34, W - 160)
        ttf = cv.spaced(t2, f2, (0, 0, 0, 255), 2)
        lay2 = Image.new("RGBA", ttf.size, (0, 0, 0, 0))
        lay2.paste(ttf, mask=ttf)
        lay2.putalpha(Image.new("L", ttf.size, int(255 * a)))
        im.alpha_composite(lay2, ((W - ttf.width) // 2, 530))
        v = cv.spaced(villes, cv.font("segoeui", 25), OR + (255,), 6)
        v2 = Image.new("RGBA", v.size, (0, 0, 0, 0))
        v2.paste(v, mask=v)
        v2.putalpha(Image.new("L", v.size, int(240 * a)))
        im.alpha_composite(v2, ((W - v.width) // 2, 665))
        return im
    return sc


def sc_cta(log_y, cta):
    big, url, tel, suivi = cta
    def sc(p):
        a = cv.ease(min(1.0, p * 1.8))
        im = logo_card(240, int(90 - (1 - a) * 24), a)
        d = ImageDraw.Draw(im)
        f, t = fitfont(big, 66, 40, W - 160)
        tt = cv.spaced(big, f, (0, 0, 0, 255), 2)
        lay = Image.new("RGBA", tt.size, (0, 0, 0, 0))
        lay.paste(tt, mask=tt)
        lay.putalpha(Image.new("L", tt.size, int(255 * a)))
        im.alpha_composite(lay, ((W - tt.width) // 2, int(430 - (1 - a) * 30)))
        u = cv.spaced(url, F_URL, (0, 0, 0, 255), 3)
        lay2 = Image.new("RGBA", u.size, (0, 0, 0, 0))
        lay2.paste(u, mask=u)
        lay2.putalpha(Image.new("L", u.size, int(230 * a)))
        im.alpha_composite(lay2, ((W - u.width) // 2, 545))
        d.rectangle([(W - int(420 * a)) // 2, 620, (W + int(420 * a)) // 2, 622], fill=(70, 62, 52, 255))
        tel_img = cv.spaced(tel, cv.font("segoesb", 34), (0, 0, 0, 255), 3)
        lay3 = Image.new("RGBA", tel_img.size, (0, 0, 0, 0))
        lay3.paste(tel_img, mask=tel_img)
        lay3.putalpha(Image.new("L", tel_img.size, int(230 * a)))
        im.alpha_composite(lay3, ((W - tel_img.width) // 2, 665))
        s = cv.spaced(suivi, cv.font("segoeui", 26), GRIS + (255,), 5)
        im.alpha_composite(s, ((W - s.width) // 2, 820))
        return im
    return sc


TEXTS = {
 "fr": dict(
   mots=("SÉMINAIRES.", "SALONS.", "INAUGURATIONS.", "FÊTES D'ENTREPRISE."),
   photos=[("img_4792.jpg", "L'OBJET", "UNE BORNE EN BOIS VÉRITABLE"),
           ("img_4793.jpg", "VOTRE IMAGE", "VOTRE LOGO SUR CHAQUE TIRAGE"),
           ("img_4788.jpg", "LE LENDEMAIN", "LA GALERIE PRIVÉE LIVRÉE")],
   stats=[("300", "PHOTOS PAR SOIRÉE"), ("0", "ANIMATEUR À PRÉVOIR"), ("24 H", "GALERIE LIVRÉE")],
   logos=("ILS NOUS FONT CONFIANCE", "HÔTELLERIE · DISTRIBUTION · INDUSTRIE · AGRICULTURE"),
   zone=("TOUTES LES HAUTS-DE-FRANCE", "JUSQU'À CHEZ VOUS", "SAINT-OMER · CALAIS · BOULOGNE · DUNKERQUE · LILLE"),
   cta=("DEVIS GRATUIT SOUS 24 H", "www.laboxasouvenirs.fr", "06 72 51 52 68",
        "SUIVEZ NOTRE PAGE POUR NOS ACTUS 2027"),
   sortie="video-presentation-moderne.mp4",
 ),
 "en": dict(
   mots=("SEMINARS.", "TRADE SHOWS.", "OPENINGS.", "HOLIDAY PARTIES."),
   photos=[("img_4792.jpg", "THE OBJECT", "A REAL WOOD PHOTO BOOTH"),
           ("img_4793.jpg", "YOUR BRAND", "YOUR LOGO ON EVERY PRINT"),
           ("img_4788.jpg", "THE DAY AFTER", "A PRIVATE GALLERY DELIVERED")],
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
    global MOTS
    MOTS = T["mots"]
    sortir = os.path.join(cv.HERE, T["sortie"])
    srcs = {n: cv.load_img(n) for n, _, _ in T["photos"]}
    segs = [(sc_intro, 1.4, None),
            (sc_mots(0), 0.48, "cut"), (sc_mots(1), 0.48, "cut"),
            (sc_mots(2), 0.48, "cut"), (sc_mots(3), 0.60, "cut"),
            (sc_photo_full(srcs[T["photos"][0][0]], T["photos"][0][1], T["photos"][0][2]), 2.0, "slide"),
            (sc_photo_full(srcs[T["photos"][1][0]], T["photos"][1][1], T["photos"][1][2]), 2.0, "slide"),
            (sc_photo_full(srcs[T["photos"][2][0]], T["photos"][2][1], T["photos"][2][2]), 2.0, "slide"),
            (sc_stats(T["stats"]), 1.9, "fade"),
            (sc_logos_dark(T["logos"][0], T["logos"][1]), 2.5, "fade"),
            (sc_zone(*T["zone"]), 1.7, "slide"),
            (sc_cta(90, T["cta"]), 2.3, "fade")]
    total = sum(d for _, d, _ in segs)
    print("duree %.1f s" % total)
    wf = imageio_ffmpeg.write_frames(
        sortir, (W, H), fps=FPS, codec="libx264", quality=8,
        pix_fmt_out="yuv420p", output_params=["-movflags", "+faststart"],
    )
    wf.send(None)
    g = 0
    last = None
    for builder, dur, trans in segs:
        NF = max(2, int(dur * FPS))
        n = TF[trans] if (trans and last is not None) else 0
        for i in range(n):
            a = cv.ease(i / n)
            inc = builder(i / NF)
            if trans == "fade":
                base = Image.blend(last, inc, a)
            else:
                base = blank()
                base.paste(last, (-int(a * W), 0))
                base.paste(inc, (W - int(a * W), 0))
            d = ImageDraw.Draw(base)
            d.rectangle([0, H - 7, int(W * (g / (total * FPS))), H], fill=OR + (255,))
            wf.send(base.convert("RGB").tobytes())
            g += 1
        for i in range(n, NF):
            base = builder(i / NF)
            d = ImageDraw.Draw(base)
            d.rectangle([0, H - 7, int(W * (g / (total * FPS))), H], fill=OR + (255,))
            wf.send(base.convert("RGB").tobytes())
            g += 1
        last = builder((NF - 1) / NF)
    wf.close()
    print("TERMINE:", sortir, "|", round(os.path.getsize(sortir) / 1048576, 1), "Mo")


if __name__ == "__main__":
    for lang in ("fr", "en"):
        print("Version", lang, "...")
        run(lang)
