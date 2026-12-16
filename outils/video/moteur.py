# -*- coding: utf-8 -*-
"""Petit moteur de tutos vidéo animés (réseau) : voix Kokoro, images Pillow, assemblage ffmpeg.

Une vidéo = une suite de scènes. Chaque scène a des phrases (dites par la voix) et une fonction
de dessin qui reçoit un contexte : le temps, et le début et la fin de chaque phrase de la scène.
"""
import math, os, re, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

ICI = os.path.dirname(os.path.abspath(__file__))
W, H, S = 1280, 720, 2          # taille finale et facteur de suréchantillonnage (anticrénelage)
IPS = 20

COUL = dict(papier=(245, 248, 251), encre=(22, 33, 46), gris=(88, 103, 122), ligne=(196, 207, 220),
            rouge=(180, 50, 42), orange=(169, 99, 15), bleu=(21, 96, 158), violet=(109, 55, 145),
            vert=(11, 118, 89), blanc=(255, 255, 255), fond_bleu=(234, 242, 249), fond_vert=(233, 245, 238),
            fond_rouge=(251, 236, 234), terminal=(16, 24, 33), term_txt=(212, 224, 234), jaune=(224, 181, 68))

_POL, _CMAP = {}, {}
def police(poids=400, taille=24, mono=False, sym=False):
    cle = (poids, taille, mono, sym)
    if cle not in _POL:
        if mono:
            f = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
        elif sym:
            f = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if poids >= 600 else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
        else:
            f = os.path.join(ICI, 'fonts', 'ss3-%d.ttf' % poids)
        _POL[cle] = ImageFont.truetype(f, int(taille * S))
    return _POL[cle]

def _couvre(texte):
    if 'ss3' not in _CMAP:
        _CMAP['ss3'] = set(TTFont(os.path.join(ICI, 'fonts', 'ss3-400.ttf')).getBestCmap().keys())
    return all(ord(c) in _CMAP['ss3'] for c in texte)

def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)

def mix(c1, c2, a):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * a) for i in range(3))


class Pinceau:
    """Dessin en coordonnées 1280x720, rendu en 2x."""
    def __init__(self):
        self.im = Image.new('RGB', (W * S, H * S), COUL['papier'])
        self.d = ImageDraw.Draw(self.im)

    def _c(self, c, a=1.0):
        c = COUL.get(c, c) if isinstance(c, str) else c
        return mix(COUL['papier'], c, a) if a < 1 else c

    def texte(self, x, y, s, taille=24, coul='encre', poids=400, ancre='la', mono=False, a=1.0):
        if a <= 0: return
        sym = (not mono) and not _couvre(s)
        f = police(poids, taille, mono, sym)
        self.d.text((x * S, y * S), s, font=f, fill=self._c(coul, a), anchor=ancre)

    def largeur(self, s, taille=24, poids=400, mono=False):
        sym = (not mono) and not _couvre(s)
        return self.d.textlength(s, font=police(poids, taille, mono, sym)) / S

    def rect(self, x, y, w, h, fond=None, bord=None, r=8, ep=2, a=1.0):
        if a <= 0: return
        self.d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], radius=r * S,
                                 fill=self._c(fond, a) if fond else None,
                                 outline=self._c(bord, a) if bord else None, width=int(ep * S))

    def ligne(self, pts, coul='ligne', ep=3, a=1.0, pointille=None):
        if a <= 0: return
        c = self._c(coul, a)
        if not pointille:
            self.d.line([(x * S, y * S) for x, y in pts], fill=c, width=int(ep * S), joint='curve')
            return
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            L = math.hypot(x2 - x1, y2 - y1); n = int(L // (pointille * 2)) + 1
            for k in range(n):
                t1, t2 = k * 2 * pointille / L, min(1, (k * 2 + 1) * pointille / L)
                if t1 >= 1: break
                self.d.line([((x1 + (x2 - x1) * t1) * S, (y1 + (y2 - y1) * t1) * S),
                             ((x1 + (x2 - x1) * t2) * S, (y1 + (y2 - y1) * t2) * S)], fill=c, width=int(ep * S))

    def fleche(self, x1, y1, x2, y2, coul='rouge', ep=4, a=1.0, prog=1.0):
        if a <= 0 or prog <= 0: return
        x2, y2 = x1 + (x2 - x1) * prog, y1 + (y2 - y1) * prog
        self.ligne([(x1, y1), (x2, y2)], coul, ep, a)
        ang = math.atan2(y2 - y1, x2 - x1); L = 14
        p = [(x2, y2), (x2 - L * math.cos(ang - 0.45), y2 - L * math.sin(ang - 0.45)),
             (x2 - L * math.cos(ang + 0.45), y2 - L * math.sin(ang + 0.45))]
        self.d.polygon([(px * S, py * S) for px, py in p], fill=self._c(coul, a))

    def cercle(self, x, y, r, fond=None, bord=None, ep=2, a=1.0):
        if a <= 0: return
        self.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S],
                       fill=self._c(fond, a) if fond else None, outline=self._c(bord, a) if bord else None, width=int(ep * S))

    def image(self):
        return self.im.resize((W, H), Image.LANCZOS)


# ── appareils ────────────────────────────────────────────────────────────────
def pc(P, x, y, nom, sous='', hl=None, a=1.0):
    b = hl or 'encre'
    P.rect(x - 52, y - 46, 104, 66, fond='blanc', bord=b, r=6, ep=3 if hl else 2, a=a)
    P.rect(x - 44, y - 39, 88, 52, fond='fond_bleu', a=a, r=3, ep=0)
    P.rect(x - 8, y + 20, 16, 12, fond=b, a=a, r=1, ep=0)
    P.rect(x - 32, y + 31, 64, 7, fond=b, a=a, r=3, ep=0)
    P.texte(x, y + 52, nom, 21, 'encre', 700, 'ma', a=a)
    if sous: P.texte(x, y + 76, sous, 17, 'gris', 400, 'ma', a=a)

def switch(P, x, y, nom='Switch', sous='', hl=None, a=1.0):
    b = hl or 'encre'
    P.rect(x - 80, y - 22, 160, 44, fond='blanc', bord=b, r=6, ep=3 if hl else 2, a=a)
    for k in range(8):
        P.rect(x - 68 + k * 17, y - 6, 11, 11, fond=b, r=2, ep=0, a=a)
    P.texte(x, y + 32, nom, 20, 'encre', 700, 'ma', a=a)
    if sous: P.texte(x, y + 55, sous, 17, 'gris', 400, 'ma', a=a)

def routeur(P, x, y, nom='Routeur', sous='', hl=None, a=1.0):
    b = hl or 'encre'
    P.cercle(x, y, 38, fond='blanc', bord=b, ep=3 if hl else 2, a=a)
    for ang in (0, 90, 180, 270):
        r = math.radians(ang)
        P.fleche(x + 8 * math.cos(r), y + 8 * math.sin(r), x + 27 * math.cos(r), y + 27 * math.sin(r), b, 3, a)
    P.texte(x, y + 48, nom, 20, 'encre', 700, 'ma', a=a)
    if sous: P.texte(x, y + 71, sous, 17, 'gris', 400, 'ma', a=a)

def serveur(P, x, y, nom='Serveur', sous='', hl=None, a=1.0):
    b = hl or 'encre'
    P.rect(x - 34, y - 52, 68, 100, fond='blanc', bord=b, r=6, ep=3 if hl else 2, a=a)
    for k in range(3):
        P.rect(x - 24, y - 40 + k * 22, 48, 12, fond='fond_bleu', bord=b, r=2, ep=1, a=a)
    P.cercle(x + 16, y + 34, 4, fond='vert', a=a)
    P.texte(x, y + 58, nom, 20, 'encre', 700, 'ma', a=a)
    if sous: P.texte(x, y + 81, sous, 17, 'gris', 400, 'ma', a=a)

def enveloppe(P, x, y, lignes, coul='bleu', a=1.0, larg=None):
    """Une trame qui voyage : un rectangle coloré avec ses en-têtes."""
    if a <= 0: return
    w = larg or max(P.largeur(l, 15, 700) for l in lignes) + 30
    h = 10 + 20 * len(lignes)
    P.rect(x - w / 2, y - h / 2, w, h, fond='blanc', bord=coul, r=6, ep=2.5, a=a)
    P.rect(x - w / 2, y - h / 2, 8, h, fond=coul, r=3, ep=0, a=a)
    for k, l in enumerate(lignes):
        P.texte(x - w / 2 + 16, y - h / 2 + 6 + 20 * k, l, 15, coul if k == 0 else 'encre', 700 if k == 0 else 600, 'la', a=a)

def sur_chemin(pts, p):
    p = max(0.0, min(1.0, p))
    L = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    tot = sum(L); d = p * tot
    for k, ((a, b), l) in enumerate(zip(zip(pts, pts[1:]), L)):
        if d <= l or k == len(L) - 1:
            t = d / l if l else 0
            return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        d -= l
    return pts[-1]

def titre(P, s, sous=None, a=1.0):
    P.rect(0, 0, W, 6, fond='bleu', r=0, ep=0)
    P.texte(48, 30, s, 34, 'encre', 700, 'la', a=a)
    if sous: P.texte(50, 74, sous, 20, 'gris', 400, 'la', a=a)

def bandeau(P, s, a=1.0, coul='bleu'):
    """La phrase clé, en bas de l'écran : la vidéo se suit aussi sans le son."""
    if a <= 0 or not s: return
    w = P.largeur(s, 24, 600) + 48
    P.rect((W - w) / 2, 646, w, 50, fond=coul, r=10, ep=0, a=a)
    P.texte(W / 2, 671, s, 24, 'blanc', 600, 'mm', a=a)

def terminal(P, x, y, w, lignes, a=1.0, taille=17):
    if a <= 0: return
    h = 18 + 28 * len(lignes)
    P.rect(x, y, w, h, fond='terminal', r=8, ep=0, a=a)
    for k, (l, c) in enumerate(lignes):
        P.texte(x + 16, y + 12 + 28 * k, l, taille, c or 'term_txt', mono=True, a=a)


# ── contexte de scène ────────────────────────────────────────────────────────
class Ctx:
    def __init__(self, t, phrases):
        self.t, self.ph = t, phrases   # phrases : [(début, fin)] en temps de la scène
    def debut(self, i, a=0.0):
        d, f = self.ph[i]
        return d + a * (f - d)
    def p(self, i, a=0.0, d=0.8):
        return ease((self.t - self.debut(i, a)) / d) if d > 0 else float(self.t >= self.debut(i, a))
    def apres(self, i, a=0.0):
        return self.t >= self.debut(i, a)
    def lin(self, i, a=0.0, d=1.0):
        return max(0.0, min(1.0, (self.t - self.debut(i, a)) / d))


# ── production ───────────────────────────────────────────────────────────────
def parle(texte, prononce):
    r = texte
    for a, b in prononce:
        r = re.sub(a, b, r)
    return re.sub(r'\s+', ' ', r).strip()

def horodatage(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return '%02d:%02d:%06.3f' % (h, m, s)

def produire(scenes, sortie, kokoro_dir, prononce=(), apercu=None):
    import numpy as np, soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(kokoro_dir, 'kokoro-v1.0.onnx'), os.path.join(kokoro_dir, 'voices-v1.0.bin'))
    hz, t, sons, plan, cues = 24000, 0.0, [], [], []
    for sc in scenes:
        debut_sc, ph = t, []
        sons.append(np.zeros(int(0.5 * hz), dtype=np.float32)); t += 0.5
        if sc.get('audio') and os.path.exists(sc['audio']):
            mots = os.path.splitext(sc['audio'])[0] + '.mots.json'
            morceaux = (phrases_par_mots(sc['audio'], mots, sc['phrases'], hz) if os.path.exists(mots)
                        else phrases_enregistrees(sc['audio'], sc['phrases'], hz, prononce))
            for texte, son in zip(sc['phrases'], morceaux):
                son = fondu(son, hz)
                d = len(son) / hz
                ph.append((t - debut_sc, t - debut_sc + d)); cues.append((t, d, texte))
                sons.append(son); t += d
                sons.append(np.zeros(int(0.45 * hz), dtype=np.float32)); t += 0.45
            fin = sc.get('fin', 1.2)
            sons.append(np.zeros(int(fin * hz), dtype=np.float32)); t += fin
            plan.append((debut_sc, t, ph, sc['dessin'])); continue
        if os.environ.get('VOIX_REQUISE'):
            raise SystemExit('enregistrement manquant : %s' % sc.get('audio'))
        for texte in sc['phrases']:
            import hashlib
            dit = parle(texte, prononce)
            cache = os.path.join(ICI, 'cache', hashlib.sha1(dit.encode()).hexdigest() + '.npy')
            if os.path.exists(cache):
                son = np.load(cache); hz = 24000
            else:
                son, hz = k.create(dit, voice='ff_siwis', speed=1.0, lang='fr-fr')
                son = son.astype(np.float32); os.makedirs(os.path.dirname(cache), exist_ok=True); np.save(cache, son)
            d = len(son) / hz
            ph.append((t - debut_sc, t - debut_sc + d)); cues.append((t, d, texte))
            sons.append(son); t += d
            pause = 0.45
            sons.append(np.zeros(int(pause * hz), dtype=np.float32)); t += pause
        fin = sc.get('fin', 1.2)
        sons.append(np.zeros(int(fin * hz), dtype=np.float32)); t += fin
        plan.append((debut_sc, t, ph, sc['dessin']))
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, 'voix.wav'); sf.write(wav, np.concatenate(sons), hz)
    total = t
    if os.environ.get('VTT_SEUL'):
        ecrire_vtt(sortie[:-4] + '.vtt', cues, prononce=prononce); return total
    if apercu:   # quelques images de contrôle, sans vidéo
        os.makedirs(apercu, exist_ok=True)
        qs = [float(x) for x in os.environ.get('APERCU_Q', '0.35,0.99').split(',')]
        seules = os.environ.get('APERCU_SCENES')
        for j, (d0, d1, ph, dessin) in enumerate(plan):
            if seules and str(j) not in seules.split(','): continue
            for q in qs:
                tt = d0 + (d1 - d0) * q
                img = rendre(plan, tt); img.save(os.path.join(apercu, 's%02d-%02d.png' % (j, int(q * 100))))
        return total
    muet = os.path.join(tmp, 'muet.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H),
                           '-r', str(IPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-tune', 'stillimage',
                           '-pix_fmt', 'yuv420p', muet], stdin=subprocess.PIPE)
    n = int(math.ceil(total * IPS))
    for f in range(n):
        ff.stdin.write(rendre(plan, f / IPS).tobytes())
        if f % 600 == 0: print('  image', f, '/', n, flush=True)
    ff.stdin.close(); ff.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', muet, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '64k', '-ac', '1',
                    '-shortest', '-movflags', '+faststart', sortie], check=True)
    ecrire_vtt(sortie[:-4] + '.vtt', cues, prononce=prononce)
    return total

def rendre(plan, t):
    for d0, d1, ph, dessin in plan:
        if d0 <= t < d1 or (d1 == plan[-1][1] and t >= d0):
            P = Pinceau(); dessin(P, Ctx(t - d0, ph)); return P.image()
    P = Pinceau(); return P.image()

def decouper(texte, maxi=84):
    """Sous-titres lisibles : coupe aux fins de phrase, puis aux virgules, puis entre les mots ; recolle les bouts trop courts."""
    phrases = re.split(r"(?<=[.!?;:])\s+", texte) or [texte]
    res = []
    for ph in (p.strip() for p in phrases):
        if not ph: continue
        while len(ph) > maxi:
            k = ph.rfind(", ", 0, maxi)
            if k < maxi // 3: k = ph.rfind(" ", 0, maxi)
            res.append(ph[:k + 1].strip()); ph = ph[k + 1:].strip()
        res.append(ph)
    fus = []
    for r in res:
        if fus and (len(r) < 22 or len(fus[-1]) < 22) and len(fus[-1]) + len(r) + 1 <= maxi + 20:
            fus[-1] += " " + r
        else:
            fus.append(r)
    return fus

def ecrire_vtt(chemin, cues, maxi=84, prononce=()):
    """Chaque morceau de sous-titre dure en proportion de ce qu'on en dit (192.168.1.20 se dit plus long qu'il ne s'écrit)."""
    out, n = ['WEBVTT', ''], 1
    for debut, duree, texte in cues:
        parts = decouper(texte, maxi)
        poids = [len(parle(p, prononce)) for p in parts]
        tot = sum(poids); x = debut
        for p, w in zip(parts, poids):
            dd = duree * w / tot
            out += [str(n), '%s --> %s' % (horodatage(x), horodatage(x + dd)), p, '']; x += dd; n += 1
    open(chemin, 'w', encoding='utf-8').write('\n'.join(out))


# ── voix enregistrée (un fichier par scène) ─────────────────────────────────
def charger_audio(chemin, hz):
    """Décode n'importe quel fichier audio en mono float32 à hz, volume ramené à -16 LUFS."""
    import numpy as np
    brut = subprocess.run(['ffmpeg', '-v', 'error', '-i', chemin, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
                           '-ac', '1', '-ar', str(hz), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(brut, dtype=np.float32).copy()

def silences(son, hz, seuil_db=-38.0, mini=0.22, pas=0.01):
    """Les pauses (début, fin) en secondes : énergie sous le seuil pendant au moins `mini`."""
    import numpy as np
    n = int(pas * hz); k = len(son) // n
    e = 20 * np.log10(np.sqrt((son[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-9)
    calme = e < seuil_db
    res, i = [], 0
    while i < k:
        if calme[i]:
            j = i
            while j < k and calme[j]: j += 1
            if (j - i) * pas >= mini: res.append((i * pas, j * pas))
            i = j
        else:
            i += 1
    return res

def phrases_enregistrees(chemin, phrases, hz, prononce=()):
    """Coupe l'enregistrement d'une scène en autant de morceaux que de phrases.

    Les coupures se font dans des pauses : on garde celles qui tombent au plus près du rythme attendu
    (temps de parole proportionnel au nombre de lettres), en préférant les pauses longues (fin de phrase)."""
    import numpy as np
    son = charger_audio(chemin, hz)
    pauses = silences(son, hz)
    tot = len(son) / hz
    d0 = pauses[0][1] if pauses and pauses[0][0] <= 0.01 else 0.0           # silence de tête
    d1 = pauses[-1][0] if pauses and pauses[-1][1] >= tot - 0.02 else tot   # silence de queue
    internes = [(a, b) for a, b in pauses if a > d0 + 0.05 and b < d1 - 0.05]
    n = len(phrases)
    if n == 1 or not internes:
        return [son[int(d0 * hz):int(d1 * hz)]] if n == 1 else np.array_split(son[int(d0 * hz):int(d1 * hz)], n)
    lettres = np.cumsum([len(parle(p, prononce)) for p in phrases]); lettres = lettres / lettres[-1]
    parole = d1 - d0
    attendu = [d0 + parole * lettres[i] for i in range(n - 1)]
    m = len(internes)
    if m < n - 1:
        raise SystemExit('%s : %d pauses pour %d phrases' % (chemin, m, n))
    INF = float('inf')
    cout = [[INF] * m for _ in range(n - 1)]; prec = [[-1] * m for _ in range(n - 1)]
    def c(i, j):
        a, b = internes[j]; mil = (a + b) / 2
        return 60 * ((mil - attendu[i]) / parole) ** 2 - 0.5 * min(b - a, 0.7)
    for j in range(m): cout[0][j] = c(0, j)
    for i in range(1, n - 1):
        for j in range(i, m):
            best = min(range(i - 1, j), key=lambda q: cout[i - 1][q])
            cout[i][j] = cout[i - 1][best] + c(i, j); prec[i][j] = best
    j = min(range(n - 2, m), key=lambda q: cout[n - 2][q]); choix = []
    for i in range(n - 2, -1, -1):
        choix.append(internes[j]); j = prec[i][j]
    choix.reverse()
    # chaque coupe glisse dans la pause jusqu'au calme, pour ne couper ni une attaque ni une fin de mot
    bornes = [bord_calme(son, hz, d0, -1, max(0.0, d0 - 0.15))]
    for a, b in choix:
        m = (a + b) / 2
        bornes += [bord_calme(son, hz, a, +1, m), bord_calme(son, hz, b, -1, m)]
    bornes.append(bord_calme(son, hz, d1, +1, min(tot, d1 + 0.35)))
    return [son[int(bornes[2 * i] * hz):int(bornes[2 * i + 1] * hz)] for i in range(n)]

def fondu(son, hz, entree=0.025, sortie=0.045):
    """Entrée et sortie en douceur (demi-cosinus) : un morceau ne commence ni ne finit sur un son coupé net."""
    import numpy as np
    son = son.copy(); a, b = int(entree * hz), int(sortie * hz)
    if len(son) > a + b:
        son[:a] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, a))
        son[-b:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, b))
    return son

def bord_calme(son, hz, t, sens, limite, seuil_db=-50.0, pas=0.01):
    """À partir de t, avance (sens=+1) ou recule (sens=-1) jusqu'au premier endroit calme, sans passer limite."""
    import numpy as np
    n = int(pas * hz)
    while (t < limite if sens > 0 else t > limite):
        i = int(t * hz); bloc = son[max(0, i - n // 2):i + n // 2]
        if len(bloc) == 0 or 20 * np.log10(np.sqrt((bloc ** 2).mean()) + 1e-9) < seuil_db: return t
        t += sens * pas
    return limite

def phrases_par_mots(chemin, fichier_mots, phrases, hz):
    """Coupe la piste d'une scène avec les repères mot par mot de la synthèse (JSON : texte, mots[{text, start, end}]).

    Le texte y est écrit un paragraphe par phrase du script, dans le même ordre que `phrases`."""
    import json
    son = charger_audio(chemin, hz)
    d = json.load(open(fichier_mots, encoding='utf-8'))
    paras = [p for p in d['texte'].split('\n\n') if p.strip()]
    mots = [m for m in d['mots'] if m.get('type', 'word') == 'word']
    if len(paras) != len(phrases) or sum(len(p.split()) for p in paras) != len(mots):
        raise SystemExit('%s : repères et texte ne correspondent pas' % fichier_mots)
    res, i, tot = [], 0, len(son) / hz
    for p in paras:
        n = len(p.split())
        avant = mots[i - 1]['end'] if i > 0 else 0.0
        apres = mots[i + n]['start'] if i + n < len(mots) else tot
        # le morceau s'arrête dans le calme : ni attaque ni fin de mot coupée net
        debut, fin = mots[i]['start'], mots[i + n - 1]['end']
        lim_a = max((avant + debut) / 2, debut - 0.15, 0.0)
        lim_b = min((fin + apres) / 2, fin + 0.35, tot)
        a = bord_calme(son, hz, max(lim_a, debut - 0.02), -1, lim_a)
        b = bord_calme(son, hz, min(lim_b, fin + 0.04), +1, lim_b)
        res.append(son[int(a * hz):int(b * hz)]); i += n
    return res
