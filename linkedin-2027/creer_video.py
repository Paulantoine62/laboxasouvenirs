# -*- coding: utf-8 -*-
# Video LinkedIn 2027 — La Box a Souvenirs (1080x1080, muette, FR + EN)
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site", "assets", "img")
CREME = (250, 246, 240); ENCRE = (35, 28, 22); OR = (176, 141, 87); ORCLAIR = (201, 162, 75)
W = H = 1080; FPS = 24; TTRANS = 0.45

def font(name, size):
    paths = {
        "serif": ["C:/Windows/Fonts/georgiab.ttf", "C:/Windows/Fonts/timesbd.ttf"],
        "serifbig": ["C:/Windows/Fonts/georgiab.ttf", "C:/Windows/Fonts/timesbd.ttf"],
        "sans": ["C:/Windows/Fonts/segoesb.ttf", "C:/Windows/Fonts/arialbd.ttf"],
        "sansi": ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"],
    }
    for p in paths[name]:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

LOGOS_DIR = os.path.join(HERE, "..", "..", "PA creation site", "la box", "Logos pro")
LOGOS = ["images (1).png", "images.png", "logo_rte.jpg", "original.png", "tilques .png"]

F_SERIF = font("serifbig", 200); F_MERCI = font("serifbig", 170); F_TITRE = font("serifbig", 96)
F_KICK = font("sans", 40); F_SUB = font("sansi", 34); F_CAP = font("sans", 52); F_URL = font("serifbig", 72)

def spaced(draw, cx, y, txt, fnt, fill, tracking=6):
    widths = [draw.textlength(c, font=fnt) for c in txt]
    total = sum(widths) + tracking * (len(txt) - 1)
    x = cx - total / 2
    for c, w in zip(txt, widths):
        draw.text((x, y), c, font=fnt, fill=fill)
        x += w + tracking

def spaced_w(draw, txt, fnt, tracking):
    return sum(draw.textlength(c, font=fnt) for c in txt) + tracking * (len(txt) - 1)

def blank(bg=CREME):
    im = Image.new("RGB", (W, H), bg)
    return im, ImageDraw.Draw(im)

def logo_img(size):
    lg = Image.open(os.path.join(SITE, "logo-box.png")).convert("RGBA")
    return lg.resize((size, size), Image.LANCZOS)

# ---------- scenes "solide" ----------
def sc_intro(a):
    im, d = blank()
    lg = logo_img(max(16, int(230 * a)))
    im.paste(lg, (int(W/2 - lg.width/2), int(300 - lg.height/2 + (1-a)*40)), lg)
    d.text((W/2, 560), "La Box à Souvenirs", font=font("serifbig", 74), fill=ENCRE, anchor="mm")
    d.line((W/2-70, 640, W/2+70, 640), fill=OR, width=3)
    spaced(d, W/2, 690, "BORNE PHOTO EN BOIS · SAINT-OMER (62)", F_KICK, OR, 5)
    return im

def sc_annee(a, T):
    im, d = blank()
    d.text((W/2, 430), "2027", font=F_SERIF, fill=ENCRE, anchor="mm")
    spaced(d, W/2, 640, T[0], F_KICK, OR, 5)
    return im

_logo_cache = []
def client_logos():
    if _logo_cache: return _logo_cache
    from PIL import ImageChops
    for f in LOGOS:
        p = os.path.join(LOGOS_DIR, f)
        if not os.path.exists(p): continue
        im = Image.open(p).convert("RGBA")
        fond = Image.new("RGBA", im.size, (255, 255, 255, 255))
        fond.alpha_composite(im)
        rgb = fond.convert("RGB")
        diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, (255, 255, 255)))
        bbox = diff.convert("L").point(lambda x: 255 if x > 18 else 0).getbbox()
        if bbox:
            m = 10
            bbox = (max(0, bbox[0]-m), max(0, bbox[1]-m), min(rgb.width, bbox[2]+m), min(rgb.height, bbox[3]+m))
            rgb = rgb.crop(bbox)
        _logo_cache.append(rgb)
    return _logo_cache

def sc_logos(a, T):
    im, d = blank()
    tt = 40
    f = font("sans", tt)
    while tt > 26 and spaced_w(d, T[0], f, 7) > W - 120:
        tt -= 2; f = font("sans", tt)
    spaced(d, W/2, 210, T[0], f, OR, 7)
    cards = client_logos()
    CW, CH, gap = 300, 180, 36
    rows = [cards[:3], cards[3:]]
    for row, y in zip(rows, (360, 600)):
        n = len(row)
        x0 = (W - (n*CW + (n-1)*gap)) // 2
        for i, lg in enumerate(row):
            sc = lg.copy(); sc.thumbnail((CW-34, CH-34), Image.LANCZOS)
            x = x0 + i*(CW+gap)
            card = Image.new("RGB", (CW, CH), (255, 255, 255))
            card.paste(sc, ((CW-sc.width)//2, (CH-sc.height)//2))
            masque = Image.new("L", (CW, CH), 0)
            ImageDraw.Draw(masque).rounded_rectangle((0, 0, CW-1, CH-1), 18, fill=255)
            im.paste(card, (x, y), masque)
            d.rounded_rectangle((x, y, x+CW-1, y+CH-1), 18, outline=(226, 216, 200), width=2)
    f2 = font("sans", 30)
    t2 = 30
    while t2 > 20 and spaced_w(d, T[1], f2, 5) > W - 100:
        t2 -= 2; f2 = font("sans", t2)
    spaced(d, W/2, 860, T[1], f2, ENCRE, 5)
    return im

def sc_merci(a, T):
    im, d = blank()
    d.text((W/2, 400), "MERCI", font=F_MERCI, fill=ENCRE, anchor="mm")
    d.line((W/2-260, 540, W/2+260, 540), fill=OR, width=3)
    d.text((W/2, 610), T[0], font=F_SUB, fill=ENCRE, anchor="mm")
    return im

def sc_bonne(a, T):
    im, d = blank()
    spaced(d, W/2, 380, T[0], F_KICK, OR, 8)
    d.text((W/2, 540), "2027", font=F_SERIF, fill=ENCRE, anchor="mm")
    return im

def sc_cta(a, T):
    im, d = blank()
    lg = logo_img(170)
    im.paste(lg, (int(W/2-85), 220), lg)
    d.text((W/2, 490), "www.laboxasouvenirs.fr", font=F_URL, fill=ENCRE, anchor="mm")
    d.line((W/2-240, 570, W/2+240, 570), fill=OR, width=3)
    for y, txt, col, base in ((640, T[0], OR, 34), (715, T[1], ENCRE, 28), (790, T[2], ENCRE, 28)):
        f = font("sans", base)
        t = base
        while t > 18 and spaced_w(d, txt, f, 4) > W - 100:
            t -= 2; f = font("sans", t)
        spaced(d, W/2, y, txt, f, col, 4)
    return im

# ---------- scenes photo (Ken Burns) ----------
_sq_cache = {}
def carree(nom, cote=1400):
    if nom in _sq_cache: return _sq_cache[nom]
    im = Image.open(os.path.join(SITE, nom + ".webp")).convert("RGB")
    s = im.size
    c = min(s)
    im = im.crop(((s[0]-c)//2, (s[1]-c)//2, (s[0]-c)//2 + c, (s[1]-c)//2 + c)).resize((cote, cote), Image.BILINEAR)
    _sq_cache[nom] = im
    return im

def sc_photo(a, nom, cap, zoomfrom=1.0, zoomto=1.13, panx=0.0):
    src = carree(nom)
    zoom = zoomfrom + (zoomto - zoomfrom) * a
    win = int(1400 / zoom)
    ox = int((1400 - win) / 2 + panx * (1400 - win) / 2)
    oy = int((1400 - win) / 2)
    ox = max(0, min(1400 - win, ox))
    im = src.crop((ox, oy, ox + win, oy + win)).resize((W, H), Image.BILINEAR)
    d = ImageDraw.Draw(im, "RGBA")
    # bandeau bas fonce pour la lisibilite
    for i in range(300):
        y = H - 300 + i
        d.line((0, y, W, y), fill=(20, 16, 10, int(190 * (i / 300) ** 2)))
    if not cap:
        return im
    fcap = F_CAP
    tc = 52
    while tc > 36 and spaced_w(d, cap, fcap, 5) > W - 120:
        tc -= 3; fcap = font("sans", tc)
    alpha = min(1, a * 3)
    if a < 1:
        ov = Image.new("RGBA", (W, H), (0,0,0,0)); od = ImageDraw.Draw(ov)
        spaced(od, W/2, H-170, cap, fcap, (255,255,255, int(255*alpha)), 5)
        od.rectangle((W/2-110, H-215, W/2+110, H-211), fill=(201,162,75, int(255*alpha)))
        im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    else:
        spaced(d, W/2, H-170, cap, fcap, (255,255,255,255), 5)
        d.rectangle((W/2-110, H-215, W/2+110, H-211), fill=(201,162,75,255))
    return im

def sc_logo_photo(a, nom, cap1, cap2):
    im = sc_photo(1.0, nom, "")
    # voile nettement plus fonce pour la lisibilite
    voile = Image.new("RGBA", (W, H), (18, 14, 9, 165))
    im = Image.alpha_composite(im.convert("RGBA"), voile).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    # taille auto pour que chaque ligne tienne avec des marges
    taille = 86
    while taille > 40:
        f = font("serifbig", taille)
        if max(spaced_w(d, cap1, f, 6), spaced_w(d, cap2, f, 6)) <= W - 140:
            break
        taille -= 4
    spaced(d, W/2, H/2-130, cap1, f, (255,255,255,255), 6)
    spaced(d, W/2, H/2-10, cap2, f, (201,162,75,255), 6)
    d.line((W/2-150, H/2+120, W/2+150, H/2+120), fill=(255,255,255,255), width=3)
    return im

TEXTS = {
 "fr": dict(
   annee=("POUR VOS ÉVÉNEMENTS D'ENTREPRISE",),
   merc=("À toutes les entreprises qui nous ont fait confiance",),
   bonne=("BONNE ANNÉE",),
   cta=("NOUVEAU SITE — PAGE PROFESSIONNELS DÉDIÉE", "DEVIS GRATUIT SOUS 24 H · 06 72 51 52 68", "SÉMINAIRES · CSE · INAUGURATIONS"),
   photos=[("img_4792","SÉMINAIRES & CONVENSIONS"),("img_5064","SALONS & PORTRAITS DE RÉSEAU"),
           ("img_4788","SOIRÉES D'ENTREPRISE"),("img_4789","INAUGURATIONS & MAGASINS")],
   logos=("ELLES NOUS FONT CONFIANCE", "HÔTELLERIE · DISTRIBUTION · INDUSTRIE · AGRICULTURE"),
   logo=("VOTRE LOGO", "SUR CHAQUE PHOTO")),
 "en": dict(
   annee=("FOR YOUR CORPORATE EVENTS",),
   merc=("To every business that trusted us this year",),
   bonne=("HAPPY NEW YEAR",),
   cta=("NEW WEBSITE — DEDICATED BUSINESS PAGE", "FREE QUOTE WITHIN 24 H · +33 6 72 51 52 68", "SEMINARS · HOLIDAY PARTIES · OPENINGS"),
   photos=[("img_4792","SEMINARS & CONVENTIONS"),("img_5064","TRADE SHOWS & NETWORK EVENTS"),
           ("img_4788","CORPORATE EVENINGS"),("img_4789","OPENINGS & STORE LAUNCHES")],
   logos=("THEY TRUST US", "HOSPITALITY · RETAIL · INDUSTRY · AGRICULTURE"),
   logo=("YOUR LOGO", "ON EVERY PRINT")),
}

def build(lang, out):
    T = TEXTS[lang]
    scenes = []
    scenes.append((1.9, lambda a: sc_intro(a)))
    scenes.append((1.6, lambda a: sc_annee(a, T["annee"])))
    for i, (nom, cap) in enumerate(T["photos"]):
        pan = 1 if i % 2 else -1
        scenes.append((1.55, (lambda n, c, p: (lambda a: sc_photo(a, n, c, 1.0, 1.14, p)))(nom, cap, pan)))
    scenes.append((3.2, lambda a: sc_logos(a, T["logos"])))
    scenes.append((3.4, lambda a: sc_logo_photo(a, "img_4793", T["logo"][0], T["logo"][1])))
    scenes.append((2.3, lambda a: sc_merci(a, T["merc"])))
    scenes.append((1.9, lambda a: sc_bonne(a, T["bonne"])))
    scenes.append((2.6, lambda a: sc_cta(a, T["cta"])))
    durs = [s[0] for s in scenes]
    total = sum(durs) - TTRANS * (len(scenes) - 1)
    nimg = int(total * FPS)
    import imageio_ffmpeg
    wr = imageio_ffmpeg.write_frames(out, (W, H), fps=FPS, codec="libx264", quality=8,
                                     output_params=["-pix_fmt","yuv420p","-movflags","+faststart"])
    wr.send(None)
    # boundaries
    bnds = []
    t0 = 0.0
    for du in durs:
        bnds.append((t0, t0 + du)); t0 += du - TTRANS
    done = 0
    for f in range(nimg):
        tau = f / FPS
        for si, (a0, a1) in enumerate(bnds):
            if tau < a1 - 1e-6:
                sc = scenes[si][1]
                a = min(1.0, max(0.0, (tau - a0) / (a1 - a0)))
                # easing doux
                ae = a * a * (3 - 2 * a)
                frame = sc(1.0 if si and tau - a0 < TTRANS and a0 > 0 else ae)
                if si and tau - a0 < TTRANS:
                    # fondu depuis la scene precedente (image figee fin precedente)
                    prev = scenes[si-1][1](1.0)
                    k = (tau - a0) / TTRANS
                    frame = Image.blend(prev, frame, k)
                break
        wr.send(frame.tobytes())
        done += 1
        if done % 48 == 0:
            print(f"  [{lang}] {done}/{nimg} images ({done*100//nimg} %)", flush=True)
    wr.close()
    print("TERMINE:", out, "|", round(os.path.getsize(out)/1e6, 1), "Mo", flush=True)

if __name__ == "__main__":
    for lang, nom in [("fr", "video-linkedin-2027.mp4"), ("en", "video-linkedin-2027-en.mp4")]:
        print("Video", lang, "...", flush=True)
        build(lang, os.path.join(HERE, nom))
