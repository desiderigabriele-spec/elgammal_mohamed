# Allarga la tela della casa (foto e disegno) e ci mette accanto la gru, nella stessa posizione in entrambe.
import sys, numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageChops
G='/tmp/claude-0/-home-user-elgammal-mohamed/e87ac356-148e-50f1-b009-5e8c3d75196a/scratchpad/gru/'
R='/home/user/elgammal_mohamed/src/assets/casa/'
PAD_T, PAD_R, ALT, MAST_X, BASE_Y = [float(x) for x in sys.argv[1:6]]
foto = Image.open(R + 'casa-spaccato-orig.png').convert('RGB'); dis = Image.open(R + 'casa-disegno-orig.png').convert('RGB')
W0, H0 = foto.size
W, H = int(W0 + PAD_R), int(H0 + PAD_T)
gru = Image.open(G + 'gru.png').convert('RGBA'); a = np.asarray(gru)[..., 3]
riga = a[1500]; xs = np.where(riga > 200)[0]; mx = (xs.min() + xs.max()) / 2
ys = np.where(a[:, int(mx)] > 200)[0]; base = ys.max(); cima = np.where(a > 200)[0].min()
s = ALT / (base - cima)
g = gru.resize((round(gru.width * s), round(gru.height * s)), Image.LANCZOS)
ox, oy = round(MAST_X - mx * s), round(BASE_Y + PAD_T - base * s)
# livello grande come la tela (la gru può uscire dai bordi: viene tagliata)
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.paste(g, (ox, oy)); g = lay; ox = oy = 0
def estendi(im, carta=False):
    # sfondo pulito: colore dei bordi dell'immagine (sfumato dall'alto in basso); per la carta si ripete un pezzo di carta vuota
    a = np.asarray(im).astype(float)
    top = np.median(a[:8].reshape(-1, 3), axis=0); bot = np.median(a[-8:].reshape(-1, 3), axis=0)
    if carta:
        tile = a[20:200, 1420:1530]                     # angolo in alto a destra: carta vuota
        tile = np.concatenate([tile, tile[::-1]], 0); tile = np.concatenate([tile, tile[:, ::-1]], 1)
        reps = (H // tile.shape[0] + 1, W // tile.shape[1] + 1, 1)
        bg = np.tile(tile, reps)[:H, :W]
    else:
        t = np.linspace(0, 1, H)[:, None, None]
        bg = np.broadcast_to(top * (1 - t) + bot * t, (H, W, 3)).copy()
        bg += np.random.default_rng(1).normal(0, 0.8, bg.shape)   # grana leggera come la foto
    bg = Image.fromarray(bg.clip(0, 255).astype('uint8'))
    mm = np.full(im.size[::-1], 255.0); fr = 60
    for i in range(fr):
        v = (i + 1) / fr * 255
        mm[i, :] = np.minimum(mm[i, :], v); mm[:, -1 - i] = np.minimum(mm[:, -1 - i], v)
    bg.paste(im, (0, int(PAD_T)), Image.fromarray(mm.astype('uint8')))
    return bg
F = estendi(foto).convert('RGBA'); F.alpha_composite(g, (ox, oy)); F = F.convert('RGB')
# gru a matita: tratto scuro dai bordi + chiaroscuro leggero, sulla carta del disegno
gg = Image.new('RGBA', g.size, (200, 197, 200, 255)); gg.alpha_composite(g); gray = np.asarray(gg.convert('L')).astype(float)
inv = 255 - gray; bl = np.asarray(Image.fromarray(inv.astype('uint8')).filter(ImageFilter.GaussianBlur(4))).astype(float)
dodge = np.clip(gray * 255 / (255 - bl + 1e-3), 0, 255)
e = np.asarray(Image.fromarray(gray.astype('uint8')).filter(ImageFilter.FIND_EDGES)).astype(float)
tono = 255 - (255 - gray) * 0.5                      # ombreggiatura leggera
d = np.minimum(np.minimum(dodge, tono), 255 - np.clip((e - 4) * 6, 0, 245))
alpha = np.asarray(g)[..., 3].astype(float) / 255
ink = np.array([45, 43, 42.])
D = estendi(dis, carta=True); Dn = np.asarray(D).astype(float)
sub = Dn[oy:oy + g.height, ox:ox + g.width]
h_, w_ = sub.shape[:2]
t = (d[:h_, :w_] / 255.)[..., None]; al = alpha[:h_, :w_, None]
segno = ink * (1 - t) + sub * t
Dn[oy:oy + h_, ox:ox + w_] = sub * (1 - al) + segno * al
D = Image.fromarray(Dn.clip(0, 255).astype('uint8'))
F.save(G + 'foto-gru.png'); D.save(G + 'disegno-gru.png')
print('tela', W, H, 'scala', round(s, 3), 'gru in', ox, oy)
