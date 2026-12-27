# -*- coding: utf-8 -*-
# Video LinkedIn de PRESENTATION (arrivee sur LinkedIn) — 1080x1080 muette FR + EN
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import creer_video as cv
from PIL import Image, ImageDraw

W = cv.W; H = cv.H; FPS = cv.FPS; TTRANS = cv.TTRANS
ENCRE = cv.ENCRE; OR = cv.OR; CREME = cv.CREME
font = cv.font; spaced = cv.spaced; spaced_w = cv.spaced_w; blank = cv.blank

def sc_hook(a, T):
    im, d = blank()
    t = 66
    f = font("serifbig", t)
    while t > 38 and max(spaced_w(d, L, f, 2) for L in T) > W - 160:
        t -= 3; f = font("serifbig", t)
    y = 420 - (len(T) - 2) * 55
    for L in T:
        spaced(d, W/2, y, L, f, ENCRE, 2)
        y += 118
    d.line((W/2-80, y+10, W/2+80, y+10), fill=OR, width=3)
    return im

def sc_feature(a, T):
    im, d = blank()
    d.text((W/2, 320), T[0], font=font("serifbig", 170), fill=(201,162,75,255), anchor="mm")
    t = 58
    f = font("serifbig", t)
    while t > 34 and spaced_w(d, T[1], f, 3) > W - 140:
        t -= 3; f = font("serifbig", t)
    spaced(d, W/2, 560, T[1], f, ENCRE, 3)
    spaced(d, W/2, 690, T[2], font("sans", 30), OR, 5)
    return im

def sc_zone(a, T):
    im, d = blank()
    t0 = 74
    f0 = font("serifbig", t0)
    while t0 > 40 and max(spaced_w(d, L, f0, 2) for L in T[:2]) > W - 150:
        t0 -= 3; f0 = font("serifbig", t0)
    d.text((W/2, 350), T[0], font=f0, fill=ENCRE, anchor="mm")
    d.text((W/2, 450), T[1], font=f0, fill=ENCRE, anchor="mm")
    d.line((W/2-220, 540, W/2+220, 540), fill=OR, width=3)
    t = 32
    f = font("sans", t)
    while t > 18 and spaced_w(d, T[2], f, 5) > W - 100:
        t -= 2; f = font("sans", t)
    spaced(d, W/2, 610, T[2], f, OR, 5)
    return im

TEXTS = {
 "fr": dict(
   hook=("L'ANIMATION QUI FAIT PARLER", "DE VOTRE ENTREPRISE"),
   photos=[("img_4792","UNE BORNE EN BOIS VÉRITABLE"),
           ("img_4793","VOTRE LOGO SUR CHAQUE TIRAGE"),
           ("img_4788","GALERIE PRIVÉE LIVRÉE LE LENDEMAIN")],
   autonome=("SANS ANIMATEUR,", "ELLE TOURNE TOUTE SEULE"),
   zone=("Toutes les Hauts-de-France,", "jusqu'à chez vous", "SAINT-OMER · CALAIS · BOULOGNE · DUNKERQUE · LILLE"),
   logos=("ELLES NOUS FONT CONFIANCE", "HÔTELLERIE · DISTRIBUTION · INDUSTRIE · AGRICULTURE"),
   cta=("NOUVEAU SITE — PAGE PROFESSIONNELS DÉDIÉE", "DEVIS GRATUIT SOUS 24 H · 06 72 51 52 68", "SUIVEZ NOTRE PAGE POUR NOS PROCHAINES ACTUS")),
 "en": dict(
   hook=("THE EVENT HIGHLIGHT THAT", "MAKES YOUR COMPANY MEMORABLE"),
   photos=[("img_4792","A REAL WOODEN PHOTO BOOTH"),
           ("img_4793","YOUR LOGO ON EVERY PRINT"),
           ("img_4788","PRIVATE GALLERY THE NEXT MORNING")],
   autonome=("NO HOST NEEDED,", "IT RUNS ITSELF"),
   zone=("All across northern France,", "at your venue", "SAINT-OMER · CALAIS · BOULOGNE · DUNKERQUE · LILLE"),
   logos=("THEY TRUST US", "HOSPITALITY · RETAIL · INDUSTRY · AGRICULTURE"),
   cta=("NEW WEBSITE — DEDICATED BUSINESS PAGE", "FREE QUOTE WITHIN 24 H · +33 6 72 51 52 68", "FOLLOW OUR PAGE FOR MORE")),
}

def build(lang, out):
    T = TEXTS[lang]
    scenes = []
    scenes.append((1.9, lambda a: cv.sc_intro(a)))
    scenes.append((2.0, lambda a: sc_hook(a, T["hook"])))
    for i, (nom, cap) in enumerate(T["photos"]):
        pan = 1 if i % 2 else -1
        scenes.append((1.7, (lambda n, c, p: (lambda a: cv.sc_photo(a, n, c, 1.0, 1.14, p)))(nom, cap, pan)))
    scenes.append((2.2, lambda a: cv.sc_logo_photo(a, "img_5064", T["autonome"][0], T["autonome"][1])))
    scenes.append((3.0, lambda a: cv.sc_logos(a, T["logos"])))
    scenes.append((2.0, lambda a: sc_zone(a, T["zone"])))
    scenes.append((2.6, lambda a: cv.sc_cta(a, T["cta"])))
    durs = [s[0] for s in scenes]
    total = sum(durs) - TTRANS * (len(scenes) - 1)
    nimg = int(total * FPS)
    import imageio_ffmpeg
    wr = imageio_ffmpeg.write_frames(out, (W, H), fps=FPS, codec="libx264", quality=8,
                                     output_params=["-pix_fmt","yuv420p","-movflags","+faststart"])
    wr.send(None)
    bnds = []; t0 = 0.0
    for du in durs:
        bnds.append((t0, t0 + du)); t0 += du - TTRANS
    done = 0
    for fr in range(nimg):
        tau = fr / FPS
        for si, (a0, a1) in enumerate(bnds):
            if tau < a1 - 1e-6:
                sc = scenes[si][1]
                a = min(1.0, max(0.0, (tau - a0) / (a1 - a0)))
                ae = a * a * (3 - 2 * a)
                frame = sc(ae)
                if si and tau - a0 < TTRANS:
                    frame = Image.blend(scenes[si-1][1](1.0), frame, (tau - a0) / TTRANS)
                break
        wr.send(frame.tobytes())
        done += 1
        if done % 48 == 0:
            print(f"  [{lang}] {done}/{nimg} images ({done*100//nimg} %)", flush=True)
    wr.close()
    print("TERMINE:", out, "|", round(os.path.getsize(out)/1e6, 1), "Mo", flush=True)

if __name__ == "__main__":
    HERE = os.path.dirname(os.path.abspath(__file__))
    for lang, nom in [("fr", "video-presentation.mp4"), ("en", "video-presentation-en.mp4")]:
        print("Video presentation", lang, "...", flush=True)
        build(lang, os.path.join(HERE, nom))
