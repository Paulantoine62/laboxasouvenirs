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

def sc_annee(a):
    im, d = blank()
    d.text((W/2, 430), "2027", font=F_SERIF, fill=ENCRE, anchor="mm")
    spaced(d, W/2, 640, "UNE NOUVELLE ANNÉE D'ÉVÉNEMENTS", F_KICK, OR, 5)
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
    lg = logo_img(180)
    im.paste(lg, (int(W/2-90), 250), lg)
    d.text((W/2, 520), "www.laboxasouvenirs.fr", font=F_URL, fill=ENCRE, anchor="mm")
    d.line((W/2-240, 600, W/2+240, 600), fill=OR, width=3)
    spaced(d, W/2, 660, T[0], F_KICK, ENCRE, 4)
    spaced(d, W/2, 740, T[1], F_KICK, OR, 4)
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
   merc=("À toutes les entreprises qui nous ont fait confiance",),
   bonne=("BONNE ANNÉE",),
   cta=("DEVIS GRATUIT SOUS 24 H · 06 72 51 52 68", "SÉMINAIRES · CSE · INAUGURATIONS"),
   photos=[("img_3426","SÉMINAIRES & CONVENSIONS"),
           ("img_4792","INAUGURATIONS & MAGASINS"),("img_4788","SALONS & PORTES OUVERTES"),
           ("img_5064","FÊTES DE CSE"),("img_7470","ET LES FAMILLES AUSSI, BIEN SÛR")],
   logo=("VOTRE LOGO", "SUR CHAQUE PHOTO")),
 "en": dict(
   merc=("To every business that trusted us this year",),
   bonne=("HAPPY NEW YEAR",),
   cta=("FREE QUOTE WITHIN 24 H · +33 6 72 51 52 68", "SEMINARS · CHRISTMAS PARTIES · OPENINGS"),
   photos=[("img_3426","SEMINARS & CONFERENCES"),
           ("img_4792","OPENINGS & STORE LAUNCHES"),("img_4788","TRADE SHOWS"),
           ("img_5064","STAFF COMMITTEE EVENTS"),("img_7470","AND FAMILY EVENTS TOO")],
   logo=("YOUR LOGO", "ON EVERY PRINT")),
}

def build(lang, out):
    T = TEXTS[lang]
    scenes = []
    scenes.append((1.9, lambda a: sc_intro(a)))
    scenes.append((1.6, lambda a: sc_annee(a)))
    for i, (nom, cap) in enumerate(T["photos"]):
        pan = 1 if i % 2 else -1
        scenes.append((1.55, (lambda n, c, p: (lambda a: sc_photo(a, n, c, 1.0, 1.14, p)))(nom, cap, pan)))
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
