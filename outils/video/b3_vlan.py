# -*- coding: utf-8 -*-
"""Vidéo de l'étape « Les VLAN » (partie Les bases).

La voix est enregistrée à part, un fichier par scène (VOIX_DIR/01.mp3 … 10.mp3, avec si possible NN.mots.json) ;
le texte est dans b3_texte.py. VOIX_REQUISE=1 interdit la voix de secours pour la vidéo finale.
"""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moteur import *
from b3_texte import SCENES as TEXTE, PRONONCE

VOIX = os.environ.get('VOIX_DIR', os.path.join(ICI, 'voix-b3'))
V = {10: 'bleu', 20: 'violet', 1: 'gris', 99: 'orange'}

# ── outils de dessin ─────────────────────────────────────────────────────────
def zone(P, x, y, w, h, coul, nom, a=1.0, droite=False):
    if a <= 0: return
    P.rect(x, y, w, h, bord=coul, r=16, ep=3, a=a)
    if droite: P.texte(x + w / 2, y + h - 12, nom, 18, coul, 700, 'mb', a=a)
    else: P.texte(x + 14, y + 10, nom, 18, coul, 700, 'la', a=a)

def cable(P, p1, p2, coul='gris', ep=3, a=1.0):
    P.ligne([p1, p2], coul, ep, a=a)

def trame(P, x, y, vlan=None, a=1.0, coul=None, double=None):
    """Une trame vue de côté : MAC dst | MAC src | [802.1Q VLAN n] | type | données."""
    if a <= 0: return
    champs = [('MAC dst', 84, None), ('MAC src', 84, None)]
    if double: champs.append(('802.1Q %d' % double, 104, V.get(double, 'orange')))
    if vlan: champs.append(('802.1Q %d' % vlan, 104, V.get(vlan, 'orange')))
    champs += [('type', 60, None), ('données', 96, None)]
    w = sum(c[1] for c in champs) + 4 * (len(champs) - 1)
    x0 = x - w / 2
    for t, l, col in champs:
        P.rect(x0, y - 16, l, 32, fond=col or 'blanc', bord=col or (coul or 'encre'), r=4, ep=2, a=a)
        P.texte(x0 + l / 2, y, t, 14, 'blanc' if col else 'encre', 700 if col else 600, 'mm', a=a)
        x0 += l + 4

def paquet(P, x, y, texte, coul, a=1.0):
    """Une petite enveloppe qui voyage, avec son étiquette."""
    if a <= 0: return
    w = P.largeur(texte, 14, 700) + 22
    P.rect(x - w / 2, y - 14, w, 28, fond='blanc', bord=coul, r=5, ep=2.5, a=a)
    P.rect(x - w / 2, y - 14, 6, 28, fond=coul, r=2, ep=0, a=a)
    P.texte(x + 3, y, texte, 14, coul, 700, 'mm', a=a)

def va(P, c, i, a0, d, pts, texte, coul, reste=False):
    q = c.lin(i, a0, d)
    if 0 < q < 1 or (q >= 1 and reste):
        x, y = sur_chemin(pts, min(q, 1))
        paquet(P, x, y - 26, texte, coul)
    return q

def pastille(P, x, y, vlan, a=1.0):
    if a <= 0: return
    col = V.get(vlan, 'gris')
    P.rect(x - 38, y - 12, 76, 24, fond=col, r=12, ep=0, a=a)
    P.texte(x, y, 'VLAN %d' % vlan, 14, 'blanc', 700, 'mm', a=a)

# ── un switch, quatre PC ──────────────────────────────────────────────────────
SW = (640, 330)
PC4 = {'A': ((250, 200), 10), 'B': ((250, 470), 20), 'C': ((1030, 200), 10), 'D': ((1030, 470), 20)}
def bout(k):
    (x, y), _ = PC4[k]
    return (x + 52 if x < SW[0] else x - 52, y)
def port(k):
    (x, y), _ = PC4[k]
    return (SW[0] + (-80 if x < SW[0] else 80), SW[1] + (-8 if y < SW[1] else 8))

def quatre(P, couleurs=False, a=1.0, hl=None):
    for k, ((x, y), v) in PC4.items():
        col = V[v] if couleurs else 'gris'
        cable(P, bout(k), port(k), col, 3, a)
        pc(P, x, y, 'PC ' + k, hl=(hl or {}).get(k), a=a)
        if couleurs: pastille(P, x, y - 66, v, a)
    switch(P, *SW, 'Switch', a=a)

# ── scènes ───────────────────────────────────────────────────────────────────
def s_intro(P, c):
    titre(P, "Les VLAN", "Les bases, étape 3")
    col = c.apres(2, 0.2)
    quatre(P, couleurs=col, a=c.p(0, 0, 0.8))
    if c.apres(1) and not col:
        q = c.lin(1, 0.2, 1.4)
        if q < 1:
            x, y = sur_chemin([bout('A'), port('A')], q); paquet(P, x, y - 24, 'diffusion', 'rouge')
        else:
            q2 = c.lin(1, 0.2, 3.2)
            for k in 'BCD':
                x, y = sur_chemin([port(k), bout(k)], min(1, (q2 - 0.44) / 0.56)); paquet(P, x, y - 24, 'diffusion', 'rouge')
    if col:
        a = c.p(2, 0.2, 0.6)
        P.rect(150, 120, 980, 440, bord='ligne', r=20, ep=2, a=a)
        bandeau(P, "Plusieurs réseaux sur un même switch", c.p(2, 0.4, 0.6))

def s_probleme(P, c):
    titre(P, "Un seul réseau pour tout le monde")
    a = c.p(0, 0, 0.6)
    groupes = [('Comptabilité', 230, 'bleu'), ('Étudiants', 640, 'violet'), ('Invités', 1050, 'orange')]
    switch(P, 640, 440, 'Switch', a=a)
    for nom, x, col in groupes:
        P.ligne([(x, 290), (640 + (x - 640) * 0.2, 418)], 'gris', 3, a=a)
        pc(P, x, 230, nom, a=a)
    serveur(P, 230, 590, 'Serveur compta', a=a)
    P.ligne([(270, 590), (560, 452)], 'gris', 3, a=a)
    if c.apres(1) and not c.apres(2):
        q = c.lin(1, 0.15, 2.2)
        for nom, x, col in groupes[:2] + [('', 230, '')]:
            pass
        for k, (tx, ty) in enumerate([(230, 300), (1050, 300), (270, 560)]):
            x, y = sur_chemin([(640, 418), (tx, ty)], q); paquet(P, x, y, 'diffusion', 'rouge')
    if c.apres(2):
        a2 = c.p(2, 0.1, 0.5)
        P.ligne([(1050, 300), (640, 430), (270, 580)], 'rouge', 5, a=a2, pointille=10)
        P.texte(820, 540, "l'invité est à un saut du serveur", 22, 'rouge', 700, 'mm', a=a2)
    if c.apres(3):
        bandeau(P, "On veut des réseaux séparés, sans nouveaux câbles", c.p(3, 0.1, 0.6))

def s_vlan(P, c):
    titre(P, "Le VLAN : un domaine de diffusion")
    a = c.p(0, 0, 0.6)
    quatre(P, couleurs=True, a=a)
    if c.apres(1):
        a1 = c.p(1, 0.1, 0.6)
        zone(P, 150, 110, 980, 170, 'bleu', 'switch virtuel · VLAN 10', a1, droite=True)
        zone(P, 150, 396, 980, 168, 'violet', 'switch virtuel · VLAN 20', a1, droite=True)
    if c.apres(2):
        a2 = c.p(2, 0.3, 0.6)
        P.texte(640, 175, 'VLAN 10 = 192.168.10.0/24', 22, 'bleu', 700, 'mm', a=a2)
        P.texte(640, 432, 'VLAN 20 = 192.168.20.0/24', 22, 'violet', 700, 'mm', a=c.p(2, 0.55, 0.6))
    if c.apres(3):
        q = c.lin(3, 0.1, 1.2)
        if q < 1:
            x, y = sur_chemin([bout('A'), port('A')], q); paquet(P, x, y - 24, 'diffusion', 'bleu')
        else:
            q2 = c.lin(3, 0.1, 2.6)
            x, y = sur_chemin([port('C'), bout('C')], min(1, (q2 - 0.46) / 0.54)); paquet(P, x, y - 24, 'diffusion', 'bleu')
        if c.apres(3, 0.5):
            for k in 'BD':
                (x, y), _ = PC4[k]
                P.texte(x, y + 100, 'ne reçoit rien', 18, 'violet', 700, 'mm', a=c.p(3, 0.5, 0.5))

def s_acces(P, c):
    titre(P, "Le port d'accès")
    a = c.p(0, 0, 0.6)
    pc(P, 260, 330, 'PC A', a=a)
    switch(P, 760, 330, 'Switch', a=a)
    P.ligne([(312, 330), (680, 330)], 'bleu', 4, a=a)
    P.rect(668, 316, 24, 28, fond='bleu', r=4, ep=0, a=a)
    P.texte(680, 285, 'port 1', 18, 'gris', 700, 'mm', a=a)
    if c.apres(0, 0.4):
        pastille(P, 520, 285, 10, c.p(0, 0.4, 0.5))
        P.texte(520, 375, 'accès', 20, 'bleu', 700, 'mm', a=c.p(0, 0.4, 0.5))
    if c.apres(1):
        a1 = c.p(1, 0.1, 0.6)
        trame(P, 640, 480, None, a1)
        P.texte(640, 525, 'la trame du PC : aucune étiquette', 20, 'encre', 600, 'mm', a=a1)
    if c.apres(2):
        a2 = c.p(2, 0.1, 0.6)
        P.rect(860, 140, 340, 90, fond='blanc', bord='bleu', r=12, ep=3, a=a2)
        P.texte(1030, 172, 'Le switch sait :', 18, 'gris', 600, 'mm', a=a2)
        P.texte(1030, 204, 'port 1 = VLAN 10', 24, 'bleu', 700, 'mm', a=a2)
        P.ligne([(1030, 230), (790, 305)], 'bleu', 2, a=a2, pointille=6)

S1, S2 = (420, 340), (860, 340)
PCT = {'A': ((170, 190), 10, S1), 'B': ((170, 500), 20, S1), 'C': ((1110, 190), 10, S2), 'D': ((1110, 500), 20, S2)}
def deux_switchs(P, a=1.0, trunk_a=1.0):
    for k, ((x, y), v, s) in PCT.items():
        sx = s[0] + (-80 if x < s[0] else 80)
        P.ligne([(x + (52 if x < s[0] else -52), y), (sx, s[1] + (-8 if y < s[1] else 8))], V[v], 3, a=a)
        pc(P, x, y, 'PC ' + k, a=a)
        pastille(P, x, y - 66, v, a)
    switch(P, *S1, 'Switch 1', a=a)
    switch(P, *S2, 'Switch 2', a=a)
    P.ligne([(S1[0] + 80, S1[1]), (S2[0] - 80, S2[1])], 'encre', 7, a=trunk_a)
    P.texte(640, 312, 'trunk', 20, 'encre', 700, 'mm', a=trunk_a)

def s_trunk(P, c):
    titre(P, "Le trunk et l'étiquette 802.1Q")
    deux_switchs(P, a=c.p(0, 0, 0.6), trunk_a=c.p(1, 0, 0.6) if c.apres(1) else 0.0)
    if c.apres(2) and not c.apres(3):
        q = c.lin(2, 0.1, 2.6)
        x, y = sur_chemin([(S1[0] + 80, S1[1]), (S2[0] - 80, S2[1])], q); paquet(P, x, y - 30, 'VLAN 10', 'bleu')
        trame(P, 640, 600, 10, c.p(2, 0.2, 0.6))
    if c.apres(3) and not c.apres(4):
        a3 = c.p(3, 0, 0.5)
        champs = [('TPID 0x8100', 16), ('PCP', 3), ('DEI', 1), ('VID : le VLAN', 12)]
        x = 250
        for t, bits in champs:
            w = 40 + bits * 22
            P.rect(x, 540, w, 56, fond='bleu' if bits == 12 else 'fond_bleu', bord='bleu', r=6, ep=2, a=a3)
            P.texte(x + w / 2, 558, t, 17, 'blanc' if bits == 12 else 'encre', 700, 'mm', a=a3)
            P.texte(x + w / 2, 582, '%d bits' % bits, 15, 'blanc' if bits == 12 else 'gris', 600, 'mm', a=a3)
            x += w + 6
        P.texte(640, 625, '4 octets · 12 bits de VID : VLAN 1 à 4094', 20, 'bleu', 700, 'mm', a=c.p(3, 0.3, 0.6))
    if c.apres(4):
        q = c.lin(4, 0.05, 1.8)
        pts = [(S2[0] + 80, S2[1] - 8), (1058, 190)]
        x, y = sur_chemin(pts, q); paquet(P, x, y - 26, 'sans étiquette', 'bleu')
        P.texte(1110, 590, 'D ne voit rien', 18, 'violet', 700, 'mm', a=c.p(4, 0.5, 0.5))
        trame(P, 640, 640, None, c.p(4, 0.1, 0.5))

R = (640, 150)
SWR = (640, 390)
def s_routage(P, c):
    titre(P, "D'un VLAN à l'autre")
    a = c.p(0, 0, 0.6)
    pa, pd = (330, 570), (950, 570)
    P.ligne([(pa[0] + 52, pa[1] - 20), (SWR[0] - 60, SWR[1] + 20)], 'bleu', 3, a=a)
    P.ligne([(pd[0] - 52, pd[1] - 20), (SWR[0] + 60, SWR[1] + 20)], 'violet', 3, a=a)
    pc(P, *pa, 'PC A · VLAN 10', a=a)
    pc(P, *pd, 'PC D · VLAN 20', a=a)
    switch(P, *SWR, 'Switch', a=a)
    if c.apres(1):
        a1 = c.p(1, 0, 0.6)
        routeur(P, *R, '', a=a1)
        P.texte(R[0] - 54, R[1], 'Routeur', 20, 'encre', 700, 'rm', a=a1)
        P.ligne([(R[0], R[1] + 40), (SWR[0], SWR[1] - 22)], 'encre', 7, a=a1)
        P.texte(700, 270, 'trunk', 20, 'encre', 700, 'lm', a=a1)
    if c.apres(2):
        a2 = c.p(2, 0, 0.5)
        P.rect(760, 92, 330, 40, fond='fond_bleu', bord='bleu', r=8, ep=2, a=a2)
        P.texte(925, 112, 'Gi0/0.10 · 192.168.10.1', 18, 'bleu', 700, 'mm', a=a2)
        a3 = c.p(2, 0.35, 0.5)
        P.rect(760, 142, 330, 40, fond='blanc', bord='violet', r=8, ep=2, a=a3)
        P.texte(925, 162, 'Gi0/0.20 · 192.168.20.1', 18, 'violet', 700, 'mm', a=a3)
    if c.apres(3) and not c.apres(4):
        q = c.lin(3, 0.05, 4.0)
        aller = [(pa[0] + 52, pa[1] - 20), (SWR[0] - 60, SWR[1] + 20), (SWR[0], SWR[1] - 22), (R[0], R[1] + 40)]
        retour = [(R[0], R[1] + 40), (SWR[0], SWR[1] - 22), (SWR[0] + 60, SWR[1] + 20), (pd[0] - 52, pd[1] - 20)]
        if q < 0.5:
            x, y = sur_chemin(aller, q * 2); paquet(P, x + 40, y, 'VLAN 10', 'bleu')
        else:
            x, y = sur_chemin(retour, (q - 0.5) * 2); paquet(P, x + 40, y, 'VLAN 20', 'violet')
    if c.apres(4):
        bandeau(P, "Entre les VLAN : la place des règles de filtrage", c.p(4, 0.1, 0.6))

def s_natif(P, c):
    titre(P, "Le VLAN natif")
    a = c.p(0, 0, 0.6)
    switch(P, 300, 300, 'Switch 1', a=a)
    switch(P, 980, 300, 'Switch 2', a=a)
    P.ligne([(380, 300), (900, 300)], 'encre', 7, a=a)
    P.texte(640, 272, 'trunk', 20, 'encre', 700, 'mm', a=a)
    if not c.apres(2):
        q = c.lin(0, 0.2, 3.0) if not c.apres(1) else 1.0
        for k, (v, y) in enumerate([(10, 400), (20, 460), (1, 520)]):
            trame(P, 640, y, v if v != 1 else None, a=c.p(0, 0.2 + 0.15 * k, 0.5))
            P.texte(1010, y, ('VLAN %d' % v) if v != 1 else 'VLAN 1, natif : sans étiquette', 18, V[v], 700, 'lm', a=c.p(0, 0.2 + 0.15 * k, 0.5))
        if c.apres(1):
            P.rect(250, 495, 760, 50, bord='orange', r=10, ep=3, a=c.p(1, 0.2, 0.5))
    else:
        a2 = c.p(2, 0, 0.5)
        P.texte(300, 370, 'natif : VLAN 1', 20, 'gris', 700, 'mm', a=a2)
        P.texte(980, 370, 'natif : VLAN 99', 20, 'orange', 700, 'mm', a=a2)
        q = c.lin(2, 0.25, 2.2)
        x, y = sur_chemin([(380, 300), (900, 300)], q)
        paquet(P, x, y - 30, 'sans étiquette', 'gris' if q < 0.98 else 'orange')
        if q >= 1:
            P.texte(640, 470, 'la trame change de VLAN en route', 24, 'rouge', 700, 'mm', a=c.p(2, 0.7, 0.4))

def s_securite(P, c):
    titre(P, "Le saut de VLAN")
    a = c.p(0, 0, 0.6)
    switch(P, 640, 300, 'Switch', a=a)
    P.ligne([(270, 300), (560, 300)], 'rouge', 3, a=a)
    pc(P, 220, 300, 'Attaquant', hl='rouge', a=a)
    pastille(P, 220, 234, 10, a)
    zone(P, 860, 200, 330, 200, 'violet', 'VLAN 20', a)
    serveur(P, 1025, 300, 'Cible', a=a)
    if c.apres(0, 0.4) and not c.apres(1):
        P.fleche(300, 200, 860, 220, 'rouge', 4, c.p(0, 0.4, 0.5))
    if c.apres(1) and not c.apres(2):
        a1 = c.p(1, 0, 0.5)
        P.rect(150, 420, 420, 70, fond='fond_rouge', bord='rouge', r=10, ep=2, a=a1)
        P.texte(360, 455, '« Je suis un switch » (DTP)', 22, 'rouge', 700, 'mm', a=a1)
        P.ligne([(270, 300), (560, 300)], 'rouge', 9, a=c.p(1, 0.5, 0.5))
        P.texte(415, 270, 'trunk : tous les VLAN', 18, 'rouge', 700, 'mm', a=c.p(1, 0.5, 0.5))
    if c.apres(2) and not c.apres(3):
        a2 = c.p(2, 0, 0.5)
        trame(P, 640, 470, 20, a2, double=1)
        P.texte(640, 520, "1re étiquette = VLAN natif, retirée par le premier switch", 19, 'rouge', 700, 'mm', a=c.p(2, 0.3, 0.5))
        P.texte(640, 552, "la 2e envoie la trame dans le VLAN 20", 19, 'violet', 700, 'mm', a=c.p(2, 0.55, 0.5))
    if c.apres(3):
        a3 = c.p(3, 0, 0.5)
        parades = ['switchport mode access', 'switchport nonegotiate', 'VLAN natif inutilisé', 'ports libres éteints']
        P.rect(150, 410, 980, 200, fond='blanc', bord='vert', r=12, ep=3, a=a3)
        for k, t in enumerate(parades):
            ak = c.p(3, 0.1 + 0.15 * k, 0.5)
            x, y = 200 + (k % 2) * 480, 470 + (k // 2) * 80
            P.cercle(x, y, 14, fond='vert', a=ak)
            P.texte(x + 28, y, t, 22, 'encre', 700, 'lm', mono=k < 2, a=ak)

def s_nac(P, c):
    titre(P, "Le lien avec le NAC")
    a = c.p(0, 0, 0.6)
    switch(P, 640, 330, 'Switch', a=a)
    serveur(P, 1080, 320, 'RADIUS', a=a)
    P.ligne([(720, 330), (1046, 330)], 'gris', 3, a=a)
    if c.apres(1):
        a1 = c.p(1, 0, 0.5)
        pc(P, 230, 220, 'Employé', a=a1)
        P.ligne([(282, 220), (560, 322)], 'bleu', 3, a=a1)
        q = c.lin(1, 0.3, 1.6)
        x, y = sur_chemin([(1046, 300), (720, 300)], q)
        if q > 0: paquet(P, x, y - 26, 'VLAN 10', 'bleu')
        if q >= 1: pastille(P, 230, 154, 10, c.p(1, 0.6, 0.4))
    if c.apres(2):
        a2 = c.p(2, 0, 0.5)
        pc(P, 230, 470, 'Inconnu', hl='orange', a=a2)
        P.ligne([(282, 470), (560, 338)], 'orange', 3, a=a2)
        q = c.lin(2, 0.3, 1.6)
        x, y = sur_chemin([(1046, 300), (720, 300)], q)
        if q > 0: paquet(P, x, y - 26, 'quarantaine', 'orange')
        if q >= 1:
            P.rect(162, 580, 136, 26, fond='orange', r=13, ep=0, a=c.p(2, 0.6, 0.4))
            P.texte(230, 593, 'quarantaine', 15, 'blanc', 700, 'mm', a=c.p(2, 0.6, 0.4))

def s_recap(P, c):
    titre(P, "Ce qu'il faut retenir")
    points = [(0, "Un VLAN = un domaine de diffusion = un réseau IP", 'bleu'),
              (1, "Accès : un VLAN · Trunk : plusieurs, étiquette 802.1Q", 'violet'),
              (2, "D'un VLAN à l'autre : un routeur", 'vert')]
    for k, (i, s, col) in enumerate(points):
        if c.apres(i):
            a = c.p(i, 0, 0.5)
            P.cercle(120, 180 + k * 100, 14, fond=col, a=a)
            P.texte(152, 180 + k * 100, s, 30, 'encre', 600, 'lm', a=a)
    if c.apres(3):
        bandeau(P, "À toi : la séquence pas à pas, puis Packet Tracer", c.p(3, 0, 0.6))

DESSINS = [s_intro, s_probleme, s_vlan, s_acces, s_trunk, s_routage, s_natif, s_securite, s_nac, s_recap]

def trouver(num):
    f = sorted(x for x in glob.glob(os.path.join(VOIX, num + '.*')) if not x.endswith('.json'))
    return f[0] if f else os.path.join(VOIX, num + '.mp3')

SCENES = [dict(dessin=d, phrases=ph, audio=trouver(cle[:2]), **({'fin': 2.0} if d is s_recap else {}))
          for d, (cle, _, ph) in zip(DESSINS, TEXTE)]

if __name__ == '__main__':
    sortie = sys.argv[1]
    apercu = sys.argv[2] if len(sys.argv) > 2 else None
    t = produire(SCENES, sortie, os.environ.get('KOKORO_DIR', '/home/claude/kokoro'), PRONONCE, apercu=apercu)
    print('durée %d min %02d' % (int(t) // 60, int(t) % 60))
