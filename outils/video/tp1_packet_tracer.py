# -*- coding: utf-8 -*-
"""Vidéo « Le TP de l'étape 1 dans Packet Tracer » : le TP de « Couches 2 et 3 » fait clic par clic.

L'écran est redessiné (il ressemble à Packet Tracer sans en être une capture). La voix est enregistrée à part :
VOIX_DIR/01.mp3 … 15.mp3, avec si possible NN.mots.json (repères mot par mot). Texte : tp1_texte.py.
"""
import sys, os, glob, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moteur import *
from tp1_texte import SCENES as TEXTE, PRONONCE

# ── l'écran redessiné ────────────────────────────────────────────────────────
GRIS_UI, GRIS_BORD, BLEU_SEL = (232, 236, 241), (176, 186, 198), (204, 224, 245)
Y_BAS = 560          # haut de la zone du bas (boîte des appareils)

CATS = ['Network Devices', 'End Devices', 'Components', 'Connections', 'Misc', 'Multiuser']
SOUS = {'Network Devices': ['Routers', 'Switches', 'Hubs', 'Wireless', 'Security', 'WAN Emulation'],
        'End Devices': ['End Devices', 'Home', 'Smart City', 'Industrial', 'Power Grid'],
        'Connections': ['Connections']}
MODELES = {'Switches': ['2960', '3560', '3650', 'Switch-PT', 'Bridge-PT'],
           'Routers': ['1941', '2901', '2911', 'ISR4321', 'Router-PT'],
           'End Devices': ['PC', 'Laptop', 'Server', 'Printer', 'Phone'],
           'Connections': ['Auto', 'Console', 'Copper Straight-Through', 'Copper Cross-Over', 'Fiber']}

def cat_xy(k): return (34 + k * 62, Y_BAS + 58)
def sous_xy(k): return (34 + k * 62, Y_BAS + 116)
def modele_xy(k): return (470 + k * 92, Y_BAS + 76)

NUIT, NUIT2 = (22, 44, 82), (44, 92, 160)      # les barres bleu nuit de Packet Tracer 8
REALTIME_XY, SIM_XY = (1112, Y_BAS + 15), (1220, Y_BAS + 15)
PX0 = 900                                      # bord gauche du panneau Simulation
AVANCE_XY = (PX0 + 240, 414)                   # 3e bouton des Play Controls : avancer d'un pas
EDIT_XY, SHOWALL_XY = (PX0 + 96, 534), (PX0 + 282, 534)
TOUS = 'ACL Filter, ARP, BGP, Bluetooth, CAPWAP, CDP, DHCP, DHCPv6, DNS, DTP, EAPOL, EIGRP, FTP, H.323, HSRP, HTTP, HTTPS, ICMP, …'

def icone_cat(P, x, y, nom, a=1.0):
    """Petites icônes simples, une par famille."""
    if nom == 'Network Devices':
        P.cercle(x, y, 13, fond='blanc', bord='bleu', ep=2, a=a); P.fleche(x - 8, y, x + 8, y, 'bleu', 2, a)
    elif nom == 'End Devices':
        P.rect(x - 13, y - 10, 26, 18, fond='fond_bleu', bord='encre', r=2, ep=1.5, a=a); P.rect(x - 6, y + 9, 12, 3, fond='encre', r=1, ep=0, a=a)
    elif nom == 'Connections':
        P.d.polygon([((x + 3) * S, (y - 14) * S), ((x - 8) * S, (y + 2) * S), ((x - 1) * S, (y + 2) * S),
                     ((x - 4) * S, (y + 14) * S), ((x + 8) * S, (y - 3) * S), ((x + 1) * S, (y - 3) * S)], fill=P._c('orange', a))
    elif nom == 'Components':
        P.rect(x - 11, y - 11, 22, 22, fond='blanc', bord='vert', r=3, ep=2, a=a)
    else:
        P.cercle(x, y, 11, fond='blanc', bord='gris', ep=2, a=a)

def boutons_lecture(P, cx, cy, t=34, hl=None, a=1.0, fond=NUIT2):
    """Les trois boutons sans texte : revenir, lecture/pause, avancer d'un pas (le 3e)."""
    for k in range(3):
        x = cx + (k - 1) * (t + 8)
        on = hl == k
        P.rect(x - t / 2, cy - t / 2, t, t, fond=(255, 214, 102) if on else fond, bord='rouge' if on else 'blanc', r=4, ep=3 if on else 1, a=a)
        col = 'encre' if on else 'blanc'
        h = t * 0.28
        if k == 0:
            P.rect(x - h - 2, cy - h, 3, 2 * h, fond=col, r=0, ep=0, a=a)
            P.d.polygon([((x + h) * S, (cy - h) * S), ((x + h) * S, (cy + h) * S), ((x - h + 2) * S, cy * S)], fill=P._c(col, a))
        elif k == 1:
            P.rect(x - h, cy - h, 4, 2 * h, fond=col, r=0, ep=0, a=a); P.rect(x + h - 4, cy - h, 4, 2 * h, fond=col, r=0, ep=0, a=a)
        else:
            P.d.polygon([((x - h) * S, (cy - h) * S), ((x - h) * S, (cy + h) * S), ((x + h - 2) * S, cy * S)], fill=P._c(col, a))
            P.rect(x + h - 1, cy - h, 3, 2 * h, fond=col, r=0, ep=0, a=a)

def ecran(P, sim=False, cat=None, sous=None, modele=None, sim_panel=False, titre_fichier='Cisco Packet Tracer (écran redessiné)'):
    # barre de menus et d'outils
    P.rect(0, 0, W, 30, fond=GRIS_UI, r=0, ep=0)
    P.texte(14, 15, 'File   Edit   Options   View   Tools   Extensions   Window   Help', 15, 'gris', 400, 'lm')
    P.texte(W - 14, 15, titre_fichier, 14, 'gris', 400, 'rm')
    P.rect(0, 30, W, 34, fond=(244, 246, 249), r=0, ep=0)
    outils = ['Select', 'Inspect', 'Delete', 'Note', 'PDU']
    for k, o in enumerate(outils):
        x = 30 + k * 44
        P.rect(x - 16, 35, 32, 24, fond='blanc', bord=GRIS_BORD, r=4, ep=1)
        if o == 'Delete':
            P.ligne([(x - 6, 41), (x + 6, 53)], 'rouge', 2.5); P.ligne([(x + 6, 41), (x - 6, 53)], 'rouge', 2.5)
        elif o == 'PDU':
            P.rect(x - 9, 41, 18, 12, fond='fond_bleu', bord='bleu', r=1, ep=1.5); P.ligne([(x - 9, 41), (x, 48), (x + 9, 41)], 'bleu', 1.5)
        elif o == 'Select':
            P.d.polygon([((x - 5) * S, 39 * S), ((x - 5) * S, 55 * S), ((x - 1) * S, 51 * S), ((x + 4) * S, 56 * S), ((x + 6) * S, 54 * S), ((x + 1) * S, 49 * S), ((x + 6) * S, 48 * S)], fill=P._c('encre'))
        elif o == 'Inspect':
            P.cercle(x - 2, 46, 6, bord='encre', ep=2); P.ligne([(x + 2, 50), (x + 7, 55)], 'encre', 2.5)
        else:
            P.rect(x - 8, 40, 16, 14, fond=(250, 240, 180), bord='orange', r=1, ep=1)
    # barre Logical / Physical
    P.rect(0, 64, W, 24, fond=NUIT, r=0, ep=0)
    P.rect(4, 66, 74, 20, fond=NUIT2, bord='blanc', r=4, ep=1); P.texte(41, 76, 'Logical', 13, 'blanc', 700, 'mm')
    P.rect(84, 66, 74, 20, fond=NUIT, bord=(120, 140, 170), r=4, ep=1); P.texte(121, 76, 'Physical', 13, (200, 210, 225), 400, 'mm')
    P.texte(W - 12, 76, 'Root', 12, (200, 210, 225), 400, 'rm')
    # espace de travail
    P.rect(0, 88, W, Y_BAS - 88, fond='blanc', r=0, ep=0)
    # barre du bas : le temps, puis Event List / Realtime / Simulation à droite
    P.rect(0, Y_BAS, W, 30, fond=NUIT, r=0, ep=0)
    P.texte(14, Y_BAS + 15, 'Time: 00:01:12', 13, 'blanc', 400, 'lm', mono=True)
    if sim:
        P.texte(160, Y_BAS + 15, 'PLAY CONTROLS:', 12, 'blanc', 600, 'lm')
        boutons_lecture(P, 300, Y_BAS + 15, t=22)
    else:
        P.texte(160, Y_BAS + 15, 'POWER CYCLE DEVICES', 11, (200, 210, 225), 600, 'lm')
        P.d.polygon([(318 * S, (Y_BAS + 8) * S), (318 * S, (Y_BAS + 22) * S), (326 * S, (Y_BAS + 15) * S)], fill=P._c('blanc'))
        P.d.polygon([(326 * S, (Y_BAS + 8) * S), (326 * S, (Y_BAS + 22) * S), (334 * S, (Y_BAS + 15) * S)], fill=P._c('blanc'))
        P.texte(342, Y_BAS + 15, 'FAST FORWARD TIME', 11, 'blanc', 600, 'lm')
    for (n, cx, w), actif in [(('Event List', 1010, 84), False), (('Realtime', REALTIME_XY[0], 100), not sim), (('Simulation', SIM_XY[0], 108), sim)]:
        P.rect(cx - w / 2, Y_BAS + 3, w, 24, fond=NUIT2 if actif else NUIT, bord='blanc', r=8, ep=1.5 if actif else 1)
        P.texte(cx, Y_BAS + 15, n, 14, 'blanc', 700 if actif else 400, 'mm')
    # boîte des appareils
    P.rect(0, Y_BAS + 30, W, H - Y_BAS - 30, fond=GRIS_UI, r=0, ep=0)
    for k, n in enumerate(CATS):
        x, y = cat_xy(k)
        if n == cat: P.rect(x - 25, y - 21, 50, 42, fond=BLEU_SEL, bord='bleu', r=6, ep=2)
        icone_cat(P, x, y, n)
    P.ligne([(8, Y_BAS + 86), (400, Y_BAS + 86)], GRIS_BORD, 1)
    for k, n in enumerate(SOUS.get(cat, [])):
        x, y = sous_xy(k)
        if n == sous: P.rect(x - 28, y - 26, 56, 46, fond=BLEU_SEL, bord='bleu', r=6, ep=2)
        P.rect(x - 12, y - 18, 24, 18, fond='blanc', bord='gris', r=3, ep=1.5)
        P.texte(x, y + 8, n if len(n) < 11 else n[:10] + '…', 11, 'encre', 600, 'mm')
    P.texte(205, H - 9, (cat or '') + ((' › ' + sous) if sous else ''), 12, 'gris', 600, 'mm')
    P.rect(420, Y_BAS + 38, 520, H - Y_BAS - 44, fond='blanc', bord=GRIS_BORD, r=6, ep=1)
    for k, m in enumerate(MODELES.get(sous, [])):
        x, y = modele_xy(k)
        if m == modele: P.rect(x - 44, y - 32, 88, 82, fond=BLEU_SEL, bord='bleu', r=6, ep=2)
        if sous == 'Connections':
            col = {'Console': 'bleu', 'Fiber': 'orange'}.get(m, 'encre')
            P.ligne([(x - 26, y + 6), (x + 26, y - 18)], col, 3, pointille=5 if m == 'Copper Cross-Over' else None)
        else:
            P.rect(x - 22, y - 26, 44, 30, fond='fond_bleu', bord='encre', r=4, ep=1.5)
        mots = m.split(' ')
        for j, l in enumerate(mots if len(m) > 12 else [m]):
            P.texte(x, y + 18 + j * 14, l, 12, 'encre', 600, 'mm')
    # à droite : les scénarios de PDU
    P.rect(960, Y_BAS + 38, 312, H - Y_BAS - 44, fond='blanc', bord=GRIS_BORD, r=6, ep=1)
    P.texte(972, Y_BAS + 56, 'Scenario 0', 12, 'encre', 400, 'lm')
    P.texte(1060, Y_BAS + 56, 'Fire   Last Status   Source   Destination   Type', 11, 'gris', 600, 'lm')
    if sim_panel:
        panneau_simulation(P, **(sim_panel if isinstance(sim_panel, dict) else {}))

def panneau_simulation(P, lignes=(), surligne=None, filtres='arp', cf=False, hl=None):
    """Le panneau Simulation de Packet Tracer 8. filtres : 'tous', 'aucun' ou 'arp' ; hl : 'avance', 'edit', 'showall'."""
    if filtres is True: filtres = 'arp'
    if filtres is False: filtres = 'tous'
    if cf: hl = hl or 'avance'
    x0 = PX0
    P.rect(x0, 88, W - x0, Y_BAS - 88, fond=(248, 250, 252), r=0, ep=0)
    P.ligne([(x0, 88), (x0, Y_BAS)], GRIS_BORD, 1.5)
    P.texte(x0 + 12, 102, 'Simulation Panel', 15, 'encre', 700, 'lm')
    P.texte(x0 + 12, 124, 'Event List', 13, 'encre', 600, 'lm')
    P.rect(x0 + 8, 134, W - x0 - 16, 196, fond='blanc', bord=GRIS_BORD, r=2, ep=1)
    cols = [('Vis.', 0), ('Time(sec)', 34), ('Last Device', 100), ('At Device', 188), ('Type', 270), ('Info', 330)]
    for n, dx in cols: P.texte(x0 + 14 + dx, 146, n, 11, 'gris', 700, 'lm')
    for k, l in enumerate(lignes[-8:]):
        y = 168 + k * 22
        if surligne == k: P.rect(x0 + 9, y - 10, W - x0 - 18, 20, fond=(52, 120, 200), r=0, ep=0)
        col = 'blanc' if surligne == k else 'encre'
        if surligne == k: P.texte(x0 + 14, y, 'Visible', 11, col, 600, 'lm')
        for (n, dx), v in zip(cols[1:], l):
            if n == 'Info': P.rect(x0 + 14 + dx, y - 6, 12, 12, fond='vert' if v == 'ARP' else 'violet', r=2, ep=0)
            else: P.texte(x0 + 14 + dx, y, v, 11, col, 600 if n == 'Type' else 400, 'lm')
    P.rect(x0 + 8, 340, 116, 24, fond=NUIT2, r=4, ep=0); P.texte(x0 + 66, 352, 'Reset Simulation', 11, 'blanc', 600, 'mm')
    P.rect(x0 + 134, 345, 13, 13, fond='blanc', bord='encre', r=2, ep=1.2); P.ligne([(x0 + 136, 351), (x0 + 140, 356), (x0 + 146, 346)], 'encre', 1.8)
    P.texte(x0 + 154, 352, 'Constant Delay', 12, 'encre', 400, 'lm')
    P.texte(x0 + 12, 384, 'Play Controls', 13, 'encre', 600, 'lm')
    boutons_lecture(P, x0 + 190, AVANCE_XY[1], t=34, hl=2 if hl == 'avance' else None)
    P.ligne([(x0 + 14, 444), (W - 14, 444)], (52, 120, 200), 3); P.cercle(x0 + 190, 444, 6, fond='blanc', bord='gris', ep=1)
    P.texte(x0 + 12, 464, 'Event List Filters - Visible Events', 12, 'encre', 600, 'lm')
    if filtres == 'arp':
        P.texte(x0 + 12, 486, 'ARP, ICMP', 13, 'encre', 700, 'lm')
    elif filtres == 'tous':
        P.texte(x0 + 12, 484, TOUS[:58], 10, 'encre', 400, 'lm'); P.texte(x0 + 12, 500, TOUS[58:], 10, 'encre', 400, 'lm')
    for (n, (cx, cy)), cle in [(('Edit Filters', EDIT_XY), 'edit'), (('Show All/None', SHOWALL_XY), 'showall')]:
        on = hl == cle
        P.rect(cx - 86, cy - 13, 172, 26, fond=(255, 214, 102) if on else NUIT2, bord='rouge' if on else NUIT2, r=4, ep=3 if on else 0)
        P.texte(cx, cy, n, 12, 'encre' if on else 'blanc', 700 if on else 600, 'mm')

def curseur(P, x, y, clic=0.0, a=1.0):
    if a <= 0: return
    if 0 < clic < 1:
        P.cercle(x, y, 8 + 22 * clic, bord='bleu', ep=3, a=a * (1 - clic))
    pts = [(0, 0), (0, 22), (6, 17), (10, 26), (14, 24), (10, 16), (17, 16)]
    P.d.polygon([((x + px) * S, (y + py) * S) for px, py in pts], fill=P._c('encre', a), outline=P._c('blanc', a))

def deplace(P, c, i, a0, d, depart, arrivee, clic=True):
    """Le pointeur va de depart à arrivee pendant d secondes à partir du point a0 de la phrase i, puis clique."""
    q = ease(c.lin(i, a0, d))
    x = depart[0] + (arrivee[0] - depart[0]) * q; y = depart[1] + (arrivee[1] - depart[1]) * q
    k = c.lin(i, a0, d + 0.5) * (d + 0.5) - d
    curseur(P, x, y, max(0.0, min(1.0, k / 0.5)) if clic and k > 0 else 0.0)

def fenetre(P, x, y, w, h, titre, onglets=(), actif=None, a=1.0, lo=98):
    if a <= 0: return
    P.rect(x + 6, y + 8, w, h, fond=(200, 206, 214), r=8, ep=0, a=0.5 * a)
    P.rect(x, y, w, h, fond='blanc', bord='gris', r=8, ep=1.5, a=a)
    P.rect(x, y, w, 30, fond=GRIS_UI, r=8, ep=0, a=a)
    P.texte(x + 14, y + 15, titre, 15, 'encre', 700, 'lm', a=a)
    P.texte(x + w - 18, y + 15, '×', 18, 'gris', 700, 'mm', a=a)
    for k, o in enumerate(onglets):
        ox = x + 12 + k * (lo + 6)
        on = o == actif
        P.rect(ox, y + 38, lo, 28, fond=BLEU_SEL if on else 'blanc', bord='bleu' if on else GRIS_BORD, r=4, ep=2 if on else 1, a=a)
        P.texte(ox + lo / 2, y + 52, o, 13, 'bleu' if on else 'encre', 700 if on else 400, 'mm', a=a)

ONGLETS_PC = ['Physical', 'Config', 'Desktop', 'Programming', 'Attributes']

def bureau_pc(P, x, y, sel=None, a=1.0):
    for k, n in enumerate(['IP Configuration', 'Dial-up', 'Terminal', 'Command Prompt', 'Web Browser', 'PC Wireless']):
        ix, iy = x + 30 + (k % 3) * 150, y + 90 + (k // 3) * 110
        on = n == sel
        P.rect(ix, iy, 120, 90, fond=BLEU_SEL if on else 'blanc', bord='bleu' if on else GRIS_BORD, r=6, ep=2 if on else 1, a=a)
        P.rect(ix + 40, iy + 14, 40, 32, fond='terminal' if n == 'Command Prompt' else 'fond_bleu', bord='encre', r=3, ep=1, a=a)
        P.texte(ix + 60, iy + 66, n, 12, 'encre', 600, 'mm', a=a)

def config_ip(P, x, y, ip='', masque='', passerelle='', a=1.0, focus=None):
    P.texte(x + 20, y + 84, 'IP Configuration', 17, 'encre', 700, 'lm', a=a)
    P.cercle(x + 30, y + 116, 7, bord='encre', ep=1.5, a=a); P.texte(x + 44, y + 116, 'DHCP', 14, 'encre', 400, 'lm', a=a)
    P.cercle(x + 120, y + 116, 7, bord='encre', ep=1.5, a=a); P.cercle(x + 120, y + 116, 3.5, fond='bleu', a=a)
    P.texte(x + 134, y + 116, 'Static', 14, 'encre', 600, 'lm', a=a)
    for k, (lab, v) in enumerate([('IPv4 Address', ip), ('Subnet Mask', masque), ('Default Gateway', passerelle), ('DNS Server', '')]):
        yy = y + 150 + k * 40
        P.texte(x + 30, yy, lab, 14, 'encre', 600, 'lm', a=a)
        on = focus == k
        P.rect(x + 190, yy - 14, 230, 28, fond='blanc', bord='bleu' if on else GRIS_BORD, r=3, ep=2 if on else 1, a=a)
        P.texte(x + 200, yy, v, 15, 'encre', 400, 'lm', mono=True, a=a)

def invite(P, x, y, w, h, lignes, titre='Command Prompt', a=1.0):
    P.rect(x, y, w, h, fond='terminal', r=4, ep=0, a=a)
    P.texte(x + 12, y + 14, titre, 13, 'jaune', 700, 'lm', mono=True, a=a)
    for k, l in enumerate(lignes[-int((h - 34) // 22):]):
        P.texte(x + 12, y + 38 + k * 22, l, 14, 'term_txt', 400, 'lm', mono=True, a=a)

def tape(texte, q):
    """Le texte tapé à la fraction q (0 à 1)."""
    n = int(round(len(texte) * max(0.0, min(1.0, q))))
    return texte[:n] + ('_' if q < 1 else '')

# ── la maquette sur l'espace de travail ──────────────────────────────────────
A_POS = {'PC0': (200, 220), 'PC1': (200, 420), 'Switch0': (470, 320)}
B_POS = {'PC0': (110, 220), 'PC1': (110, 420), 'Switch0': (300, 320), 'Router0': (510, 320), 'Switch1': (710, 320), 'Server0': (880, 320)}

def bord(pos, nom, vers):
    """Point d'attache d'un câble sur un appareil, du côté de l'autre."""
    x, y = pos[nom]; x2, y2 = pos[vers]
    if nom.startswith('Switch'): return (x + (80 if x2 > x else -80), y + (0 if abs(y2 - y) < 30 else (-8 if y2 < y else 8)))
    if nom.startswith('Router'): return (x + (38 if x2 > x else -38), y)
    if nom.startswith('Server'): return (x - 34 if x2 < x else x + 34, y)
    return (x + 52 if x2 > x else x - 52, y)

def cable(P, pos, n1, n2, etat1='vert', etat2='vert', prog=1.0, a=1.0):
    p1, p2 = bord(pos, n1, n2), bord(pos, n2, n1)
    if prog <= 0 or a <= 0: return
    pe = (p1[0] + (p2[0] - p1[0]) * prog, p1[1] + (p2[1] - p1[1]) * prog)
    P.ligne([p1, pe], 'encre', 2.5, a=a)
    if prog < 1: return
    for (x, y), (xo, yo), etat in [(p1, p2, etat1), (p2, p1, etat2)]:
        L = math.hypot(xo - x, yo - y); ux, uy = (xo - x) / L, (yo - y) / L
        cx, cy = x + ux * 22, y + uy * 22
        if etat == 'orange':
            P.cercle(cx, cy, 6, fond='orange', a=a)
        else:
            dirn = -1 if etat == 'vert' else 1
            P.d.polygon([((cx - 6) * S, (cy - 5 * dirn) * S), ((cx + 6) * S, (cy - 5 * dirn) * S), (cx * S, (cy + 6 * dirn) * S)],
                        fill=P._c('vert' if etat == 'vert' else 'rouge', a))

def appareils(P, pos, noms, a=1.0):
    for n in noms:
        x, y = pos[n]
        if n.startswith('PC'): pc(P, x, y, n, a=a)
        elif n.startswith('Switch'): switch(P, x, y, n, '2960', a=a)
        elif n.startswith('Router'): routeur(P, x, y, n, '2911', a=a)
        elif n.startswith('Server'): serveur(P, x, y, n, a=a)

def bulle(P, s, a=1.0, coul='bleu', y=90):
    if a <= 0: return
    w = P.largeur(s, 18, 600) + 36
    P.rect((W - w) / 2 if y < 200 else 40, y, w, 38, fond=coul, r=8, ep=0, a=a)
    P.texte(((W - w) / 2 if y < 200 else 40) + w / 2, y + 19, s, 18, 'blanc', 600, 'mm', a=a)

def env(P, pts, q, coul):
    x, y = sur_chemin(pts, q)
    P.rect(x - 14, y - 26, 28, 20, fond='blanc', bord=coul, r=2, ep=2.5)
    P.ligne([(x - 14, y - 26), (x, y - 16), (x + 14, y - 26)], coul, 2)

# ── scènes ───────────────────────────────────────────────────────────────────
def s_intro(P, c):
    titre(P, "Le TP de l'étape 1 dans Packet Tracer", "Couches 2 et 3 : clic par clic")
    pos = B_POS
    a = c.p(0, 0.2, 0.8)
    off = (60, 40)
    pp = {k: (v[0] + off[0] + 40, v[1] + off[1]) for k, v in pos.items()}
    a1 = c.p(1, 0.3, 0.6) if c.apres(1) else 0.0
    for n1, n2 in [('PC0', 'Switch0'), ('PC1', 'Switch0'), ('Switch0', 'Router0'), ('Router0', 'Switch1'), ('Switch1', 'Server0')]:
        cable(P, pp, n1, n2, a=a if n2 == 'Switch0' and n1.startswith('PC') else a1)
    appareils(P, pp, ['PC0', 'PC1', 'Switch0'], a=a)
    if c.apres(1):
        appareils(P, pp, ['Router0', 'Switch1', 'Server0'], a=a1)
        P.rect(120, 150, 330, 400, bord='bleu', r=14, ep=2, a=c.p(1, 0, 0.5)); P.texte(136, 166, 'Partie A', 18, 'bleu', 700, 'la', a=c.p(1, 0, 0.5))
        P.rect(470, 150, 560, 400, bord='violet', r=14, ep=2, a=a1); P.texte(1014, 166, 'Partie B', 18, 'violet', 700, 'ra', a=a1)
    if c.apres(2):
        bandeau(P, "Écran redessiné : un libellé peut varier selon ta version", c.p(2, 0.1, 0.5), 'orange')

def s_ecran(P, c):
    ecran(P, cat='Network Devices', sous='Switches')
    zones = [(0, (6, 92, W - 12, Y_BAS - 98), "Espace de travail"), (1, (4, Y_BAS + 32, 940, H - Y_BAS - 36), "Boîte des appareils"),
             (2, (1056, Y_BAS - 2, 222, 34), "Realtime / Simulation")]
    for i, (x, y, w, h), s in zones:
        if c.apres(i):
            actif = not c.apres(i + 1) if i < 2 else True
            P.rect(x, y, w, h, bord='rouge', r=10, ep=4 if actif else 2, a=c.p(i, 0, 0.5) * (1 if actif else 0.35))
    if c.apres(0) and not c.apres(1): bulle(P, "L'espace de travail : on y pose les appareils", c.p(0, 0.2, 0.5))
    if c.apres(1) and not c.apres(2):
        a = c.p(1, 0.2, 0.5)
        bulle(P, "Familles en haut, sous-familles en dessous, modèles à droite", a)
        P.fleche(500, 160, 200, Y_BAS + 40, 'rouge', 3, a=a); P.fleche(640, 160, 200, Y_BAS + 96, 'rouge', 3, a=c.p(1, 0.45, 0.5))
        P.fleche(780, 160, 640, Y_BAS + 46, 'rouge', 3, a=c.p(1, 0.7, 0.5))
    if c.apres(2): bulle(P, "Realtime : le temps réel ; Simulation : trame par trame", c.p(2, 0.2, 0.5), y=440)

def s_switch(P, c):
    cat = 'Network Devices' if c.apres(0, 0.35) else None
    sous = 'Switches' if c.apres(0, 0.75) else None
    mod = '2960' if c.apres(1, 0.15) else None
    ecran(P, cat=cat, sous=sous, modele=mod)
    if not c.apres(1):
        if not c.apres(0, 0.5): deplace(P, c, 0, 0.0, 1.2, (640, 300), cat_xy(0))
        else: deplace(P, c, 0, 0.5, 0.9, cat_xy(0), sous_xy(1))
    if c.apres(1):
        q = c.lin(1, 0.45, 1.4)
        x, y = modele_xy(0)
        cx, cy = x + (A_POS['Switch0'][0] - x) * ease(q), y + (A_POS['Switch0'][1] - y) * ease(q)
        if q < 1:
            deplace(P, c, 1, 0.0, 0.7, sous_xy(1), (x, y), clic=True) if not c.apres(1, 0.45) else None
            if c.apres(1, 0.45): switch(P, cx, cy, '', a=0.6); curseur(P, cx + 20, cy + 10)
        else:
            switch(P, *A_POS['Switch0'], 'Switch0' if c.apres(2) else '', '2960' if c.apres(2) else '')
    if c.apres(2): bulle(P, "Switch0, ou Switch1 chez toi : le numéro dépend de l'ordre de pose", c.p(2, 0.3, 0.5), y=440)

def s_pc(P, c):
    cat = 'End Devices' if c.apres(0, 0.3) else 'Network Devices'
    sous = 'End Devices' if c.apres(0, 0.7) else (None if c.apres(0, 0.3) else 'Switches')
    mod = 'PC' if c.apres(1, 0.05) else None
    ecran(P, cat=cat, sous=sous, modele=mod)
    switch(P, *A_POS['Switch0'], 'Switch0', '2960')
    if not c.apres(1):
        if not c.apres(0, 0.5): deplace(P, c, 0, 0.0, 1.0, (640, 300), cat_xy(1))
        else: deplace(P, c, 0, 0.5, 0.9, cat_xy(1), sous_xy(0))
    if c.apres(1):
        q1, q2 = c.lin(1, 0.1, 1.2), c.lin(1, 0.55, 1.2)
        x, y = modele_xy(0)
        for q, n in [(q1, 'PC0'), (q2, 'PC1')]:
            if q <= 0: continue
            tx, ty = A_POS[n]
            if q < 1:
                cx, cy = x + (tx - x) * ease(q), y + (ty - y) * ease(q)
                pc(P, cx, cy, '', a=0.6); curseur(P, cx + 20, cy + 10)
            else:
                pc(P, tx, ty, n if c.apres(2) else '')
    if c.apres(2): bulle(P, "PC0 et PC1 : rien n'est encore branché", c.p(2, 0.2, 0.5))

def menu_ports(P, x, y, ports, sel, a=1.0):
    if a <= 0: return
    w = 190
    P.rect(x, y, w, 10 + 26 * len(ports), fond='blanc', bord='gris', r=4, ep=1.5, a=a)
    for k, n in enumerate(ports):
        if n == sel: P.rect(x + 3, y + 5 + 26 * k, w - 6, 24, fond=BLEU_SEL, r=3, ep=0, a=a)
        P.texte(x + 12, y + 17 + 26 * k, n, 14, 'encre', 700 if n == sel else 400, 'lm', a=a)

def s_cables(P, c):
    ecran(P, cat='Connections', sous='Connections', modele='Copper Straight-Through' if c.apres(1, 0.2) else None)
    appareils(P, A_POS, ['PC0', 'PC1', 'Switch0'])
    vert = c.apres(5, 0.55)
    if c.apres(3, 0.5): cable(P, A_POS, 'PC0', 'Switch0', 'vert', 'vert' if vert else 'orange')
    elif c.apres(2, 0.6):
        x0, y0 = bord(A_POS, 'PC0', 'Switch0'); q = c.lin(2, 0.6, 99)
        P.ligne([(x0, y0), (x0 + 60, y0 + 30)], 'encre', 2.5)
    if c.apres(4, 0.6): cable(P, A_POS, 'PC1', 'Switch0', 'vert', 'vert' if vert else 'orange')
    if not c.apres(1): deplace(P, c, 0, 0.1, 1.0, (640, 300), cat_xy(3))
    elif not c.apres(2): deplace(P, c, 1, 0.0, 0.9, cat_xy(3), modele_xy(2))
    elif not c.apres(3):
        deplace(P, c, 2, 0.0, 0.8, modele_xy(2), A_POS['PC0'])
        if c.apres(2, 0.3): menu_ports(P, 230, 120, ['RS 232', 'FastEthernet0', 'USB0'], 'FastEthernet0' if c.apres(2, 0.6) else None)
    elif not c.apres(4):
        deplace(P, c, 3, 0.0, 0.8, A_POS['PC0'], A_POS['Switch0'])
        if c.apres(3, 0.25): menu_ports(P, 500, 120, ['FastEthernet0/1', 'FastEthernet0/2', 'FastEthernet0/3', '…', 'GigabitEthernet0/1'],
                                         'FastEthernet0/1' if c.apres(3, 0.5) else None)
    elif not c.apres(5):
        if c.apres(4, 0.2): menu_ports(P, 500, 300, ['FastEthernet0/2', 'FastEthernet0/3', '…'], 'FastEthernet0/2' if c.apres(4, 0.5) else None)
    if c.apres(5):
        a = c.p(5, 0, 0.5)
        x, y = A_POS['Switch0']
        P.cercle(x - 58, y, 40, bord='rouge', ep=3, a=a)
        bulle(P, "Orange : le switch vérifie le port… puis vert" if not vert else "Vert : le lien est prêt", a, 'orange' if not vert else 'vert')

def s_ip(P, c):
    ecran(P, cat='End Devices', sous='End Devices')
    appareils(P, A_POS, ['PC0', 'PC1', 'Switch0'])
    cable(P, A_POS, 'PC0', 'Switch0'); cable(P, A_POS, 'PC1', 'Switch0')
    nom = 'PC1' if c.apres(3) else 'PC0'
    ip_ = '192.168.1.20' if c.apres(3) else '192.168.1.10'
    i0 = 3 if c.apres(3) else 0
    a = c.p(0, 0.15, 0.5) if i0 == 0 else 1.0     # PC1 prend la place de PC0 sans que la fenêtre disparaisse
    fx, fy = 560, 80
    fenetre(P, fx, fy, 520, 440, nom, ONGLETS_PC, 'Desktop', a=a)
    if not c.apres(i0, 0.55) and i0 == 0:
        bureau_pc(P, fx, fy, 'IP Configuration' if c.apres(0, 0.45) else None, a=a)
        deplace(P, c, 0, 0.2, 0.7, (500, 400), (fx + 90, fy + 135))
    else:
        if i0 == 3:
            q = c.lin(3, 0.4, 1.6); config_ip(P, fx, fy, tape(ip_, q), '255.255.255.0' if q >= 1 else '', a=a, focus=0 if q < 1 else 1)
        else:
            q = c.lin(1, 0.35, 1.8)
            masque = '255.255.255.0' if c.apres(2, 0.3) else ''
            config_ip(P, fx, fy, tape(ip_, q) if c.apres(1) else '', masque, a=a, focus=(1 if c.apres(2) else 0) if c.apres(1) else None)
            if c.apres(2, 0.3) and not c.apres(3):
                P.texte(fx + 190, fy + 214, '↑ rempli tout seul', 15, 'vert', 700, 'lm', a=c.p(2, 0.3, 0.4))

def lignes_events(n):
    base = [('0.000', '--', 'PC0', 'ARP', 'ARP'), ('0.001', 'PC0', 'Switch0', 'ARP', 'ARP'), ('0.002', 'Switch0', 'PC1', 'ARP', 'ARP'),
            ('0.003', 'PC1', 'Switch0', 'ARP', 'ARP'), ('0.004', 'Switch0', 'PC0', 'ARP', 'ARP'), ('0.004', '--', 'PC0', 'ICMP', 'ICMP'),
            ('0.005', 'PC0', 'Switch0', 'ICMP', 'ICMP'), ('0.006', 'Switch0', 'PC1', 'ICMP', 'ICMP')]
    return base[:n]

def s_simulation(P, c):
    sim = c.apres(0, 0.6)
    filtres = 'arp' if c.apres(2, 0.55) else ('aucun' if c.apres(1, 0.5) else 'tous')
    hl = 'showall' if c.apres(1, 0.35) and not c.apres(2, 0.1) else ('edit' if c.apres(2, 0.1) and not c.apres(2, 0.3) else None)
    ecran(P, sim=sim, sim_panel={'filtres': filtres, 'hl': hl} if sim else False)
    appareils(P, A_POS, ['PC0', 'PC1', 'Switch0'])
    cable(P, A_POS, 'PC0', 'Switch0'); cable(P, A_POS, 'PC1', 'Switch0')
    if not c.apres(1): deplace(P, c, 0, 0.2, 0.9, (640, 300), SIM_XY)
    elif not c.apres(2):
        deplace(P, c, 1, 0.1, 0.8, SIM_XY, SHOWALL_XY)
        if c.apres(1, 0.5): bulle(P, "Show All/None : plus aucun événement visible", c.p(1, 0.5, 0.4), y=440)
    else:
        deplace(P, c, 2, 0.0, 0.5, SHOWALL_XY, EDIT_XY)
    if c.apres(2, 0.3):
        a = c.p(2, 0.3, 0.4)
        fenetre(P, 260, 110, 600, 380, 'Edit Filters', ['IPv4', 'IPv6', 'Misc'], 'IPv4', a=a)
        protos = ['ACL Filter', 'ARP', 'BGP', 'CDP', 'DHCP', 'DNS', 'EIGRP', 'HTTP', 'ICMP', 'NTP', 'OSPF', 'RIP', 'STP', 'TCP', 'UDP']
        for k, n in enumerate(protos):
            x, y = 300 + (k // 5) * 190, 210 + (k % 5) * 50
            on = n in ('ARP', 'ICMP') and c.apres(2, 0.55)
            P.rect(x, y - 10, 20, 20, fond='bleu' if on else 'blanc', bord='encre', r=3, ep=1.5, a=a)
            if on: P.ligne([(x + 4, y), (x + 9, y + 6), (x + 17, y - 6)], 'blanc', 2.5, a=a)
            P.texte(x + 30, y, n, 15, 'rouge' if on else 'encre', 700 if on else 400, 'lm', a=a)

def s_ping(P, c):
    cf = c.apres(3, 0.3)
    ecran(P, sim=True, sim_panel={'filtres': True, 'cf': cf, 'lignes': lignes_events(1) if cf else [], 'surligne': 0 if cf else None})
    appareils(P, A_POS, ['PC0', 'PC1', 'Switch0'])
    cable(P, A_POS, 'PC0', 'Switch0'); cable(P, A_POS, 'PC1', 'Switch0')
    if not c.apres(3):
        a = c.p(0, 0.2, 0.5)
        fenetre(P, 330, 90, 540, 430, 'PC0', ONGLETS_PC, 'Desktop', a=a)
        if not c.apres(1):
            bureau_pc(P, 330, 90, 'Command Prompt' if c.apres(0, 0.6) else None, a=a)
        else:
            l = ['Cisco Packet Tracer PC Command Line 1.0', 'C:\\>' + tape('ping 192.168.1.20', c.lin(1, 0.1, 1.8))]
            if c.apres(1, 0.85): l.append('Pinging 192.168.1.20 with 32 bytes of data:')
            invite(P, 345, 170, 510, 330, l, a=a)
            if c.apres(2): P.texte(600, 470, 'en attente : le temps est à l’arrêt', 15, 'jaune', 700, 'mm', a=c.p(2, 0, 0.5))
    else:
        x, y = A_POS['PC0']
        env(P, [(x, y - 30), (x, y - 30)], 0, 'vert')
        bulle(P, "3e bouton des Play Controls : un pas à chaque clic", c.p(3, 0.1, 0.5), y=440)
        deplace(P, c, 3, 0.0, 0.6, (700, 300), AVANCE_XY)

def s_arp(P, c):
    n = 3 if not c.apres(3) else 8
    ecran(P, sim=True, sim_panel={'filtres': True, 'cf': True, 'lignes': lignes_events(2 if not c.apres(0, 0.5) else n), 'surligne': None})
    appareils(P, A_POS, ['PC0', 'PC1', 'Switch0'])
    cable(P, A_POS, 'PC0', 'Switch0'); cable(P, A_POS, 'PC1', 'Switch0')
    s0 = A_POS['Switch0']
    if not c.apres(3):
        q = c.lin(0, 0.1, 2.2)
        pts = [A_POS['PC0'], s0, A_POS['PC1']]
        env(P, [(x, y - 10) for x, y in pts], min(q, 1.0), 'vert')
        if c.apres(1):
            ex, ey = sur_chemin([(x, y - 10) for x, y in pts], 1.0)
            deplace(P, c, 1, 0.0, 0.6, (700, 300), (ex, ey - 16))
            a = c.p(1, 0.3, 0.5)
            fenetre(P, 300, 90, 580, 440, 'PDU Information at Device: PC1', ['OSI Model', 'Inbound PDU Details', 'Outbound PDU Details'],
                    'Inbound PDU Details' if c.apres(2, 0.62) else 'OSI Model', a=a, lo=170)
            if c.apres(2, 0.62):
                lig = [('Ethernet II', None), ('PREAMBLE: 101010…1011', None), ('DEST ADDR: FFFF.FFFF.FFFF', 'rouge'),
                       ('SRC ADDR: 0001.6420.0A01', None), ('TYPE: 0x0806', None), ('ARP', None),
                       ('TARGET IP: 192.168.1.20', None), ('SOURCE IP: 192.168.1.10', None)]
                for k, (l, col) in enumerate(lig):
                    P.texte(330, 196 + k * 34, l, 17, col or 'encre', 700 if col or k in (0, 5) else 400, 'lm', mono=k not in (0, 5), a=a)
                P.rect(320, 196 + 2 * 34 - 16, 400, 32, bord='rouge', r=4, ep=2.5, a=c.p(2, 0.5, 0.4))
            else:
                vue_osi(P, a, c.p(2, 0.1, 0.4) if c.apres(2) else 0.0)
    else:
        q = c.lin(3, 0.05, 4.5)
        segs = [([A_POS['PC1'], s0, A_POS['PC0']], 'vert'), ([A_POS['PC0'], s0, A_POS['PC1']], 'violet'), ([A_POS['PC1'], s0, A_POS['PC0']], 'violet')]
        k = min(2, int(q * 3)); qq = q * 3 - k if q < 1 else 1.0
        pts, col = segs[k]
        env(P, [(x, y - 10) for x, y in pts], qq, col)
        bulle(P, ["Réponse ARP : directe, vers PC0", "Le ping ICMP part…", "… et revient"][k], 1.0, 'vert' if k == 0 else 'violet')

def vue_osi(P, a, hl):
    """L'onglet OSI Model : couches entrantes à gauche, sortantes à droite."""
    P.rect(312, 164, 556, 52, bord=GRIS_BORD, r=2, ep=1, a=a)
    for k, l in enumerate(['At Device: PC1', 'Source: PC0', 'Destination: Broadcast']):
        P.texte(320, 176 + k * 15, l, 12, 'encre', 400, 'lm', a=a)
    for x, titre_, l2 in [(312, 'In Layers', ['Layer 2: Ethernet II Header', '0001.6420.0A01 >> FFFF.FFFF.FFFF', 'ARP Packet Src. IP: 192.168.1.10,', 'Dest. IP: 192.168.1.20']),
                          (600, 'Out Layers', ['Layer 2: Ethernet II Header', '0060.70A1.1B02 >> 0001.6420.0A01', 'ARP Packet Src. IP: 192.168.1.20,', 'Dest. IP: 192.168.1.10'])]:
        P.texte(x, 230, titre_, 13, 'encre', 700, 'lm', a=a)
        for k in range(5):
            P.rect(x, 242 + k * 20, 268, 18, fond=(236, 238, 241), bord=GRIS_BORD, r=0, ep=1, a=a)
            P.texte(x + 6, 251 + k * 20, 'Layer%d' % (7 - k), 11, (170, 176, 184), 400, 'lm', a=a)
        P.rect(x, 342, 268, 76, fond='blanc', bord=GRIS_BORD, r=0, ep=1, a=a)
        for k, l in enumerate(l2):
            P.texte(x + 6, 353 + k * 17, l, 12, 'encre', 400, 'lm', a=a)
        P.rect(x, 420, 268, 22, fond=(255, 250, 200) if x == 312 else (236, 238, 241), bord=GRIS_BORD, r=0, ep=1, a=a)
        P.texte(x + 6, 431, 'Layer 1: Port FastEthernet0', 12, 'encre', 400, 'lm', a=a)
    if hl > 0:
        P.rect(310, 361, 272, 18, bord='rouge', r=3, ep=2.5, a=hl * a)
        P.texte(590, 488, 'FFFF.FFFF.FFFF : la diffusion', 17, 'rouge', 700, 'mm', a=hl * a)

def s_arp_a(P, c):
    ecran(P, sim=not c.apres(0, 0.3), cat='End Devices', sous='End Devices')
    appareils(P, A_POS, ['PC0', 'PC1', 'Switch0'])
    cable(P, A_POS, 'PC0', 'Switch0'); cable(P, A_POS, 'PC1', 'Switch0')
    if not c.apres(1): deplace(P, c, 0, 0.0, 0.8, (640, 300), REALTIME_XY)
    if c.apres(1) and not c.apres(3):
        a = c.p(1, 0, 0.5)
        l = ['C:\\>' + tape('arp -a', c.lin(1, 0.2, 1.0))]
        if c.apres(1, 0.7):
            l += ['  Internet Address     Physical Address    Type', '  192.168.1.20         0060.70a1.1b02      dynamic']
        invite(P, 330, 90, 560, 200, l, 'PC0 · Command Prompt', a=a)
        if c.apres(2):
            a2 = c.p(2, 0.4, 0.5)
            fenetre(P, 330, 310, 560, 220, 'PC1', ONGLETS_PC, 'Config', a=a2)
            P.texte(350, 400, 'FastEthernet0', 16, 'encre', 700, 'lm', a=a2)
            P.texte(350, 440, 'MAC Address', 15, 'encre', 600, 'lm', a=a2)
            P.rect(500, 426, 220, 28, bord='rouge', r=3, ep=2, a=a2)
            P.texte(510, 440, '0060.70A1.1B02', 15, 'encre', 400, 'lm', mono=True, a=a2)
            P.rect(340, 161, 520, 24, bord='rouge', r=3, ep=2, a=a2)
    if c.apres(3):
        bulle(P, "Partie A terminée ✓ — partie B : un autre réseau", c.p(3, 0, 0.5), 'vert', y=90)

def s_routeur(P, c):
    sous = 'Routers' if not c.apres(1) else ('Switches' if not c.apres(1, 0.5) else 'End Devices')
    cat = 'End Devices' if sous == 'End Devices' and c.apres(1, 0.5) else 'Network Devices'
    ecran(P, cat=cat, sous=sous, modele={'Routers': '2911', 'Switches': '2960', 'End Devices': 'Server'}[sous] if c.apres(0, 0.4) else None)
    noms = ['PC0', 'PC1', 'Switch0'] + (['Router0'] if c.apres(0, 0.6) else []) + (['Switch1'] if c.apres(1, 0.35) else []) + (['Server0'] if c.apres(1, 0.8) else [])
    appareils(P, B_POS, noms)
    cable(P, B_POS, 'PC0', 'Switch0'); cable(P, B_POS, 'PC1', 'Switch0')
    rouge = 'rouge'
    if c.apres(2, 0.4): cable(P, B_POS, 'Switch0', 'Router0', 'vert', rouge)
    if c.apres(3, 0.3): cable(P, B_POS, 'Router0', 'Switch1', rouge, 'vert')
    if c.apres(3, 0.75): cable(P, B_POS, 'Server0', 'Switch1', 'vert', 'vert')
    if c.apres(2) and not c.apres(4):
        txt = ('1er switch Fa0/3  →  routeur Gig0/0' if not c.apres(3) else 'Routeur Gig0/1 → 2e switch Fa0/1 · serveur Fa0 → 2e switch Fa0/2')
        bulle(P, txt, c.p(2, 0, 0.5), 'encre', y=470)
    if c.apres(4):
        a = c.p(4, 0, 0.5)
        x, y = B_POS['Router0']
        P.cercle(x, y, 70, bord='rouge', ep=3, a=a)
        bulle(P, "Rouge : interface éteinte (il faudra no shutdown)", a, 'rouge')

def s_cli(P, c):
    ecran(P, cat='Network Devices', sous='Routers')
    appareils(P, B_POS, ['PC0', 'PC1', 'Switch0', 'Router0', 'Switch1', 'Server0'])
    allume = c.apres(4)
    cable(P, B_POS, 'PC0', 'Switch0'); cable(P, B_POS, 'PC1', 'Switch0')
    cable(P, B_POS, 'Switch0', 'Router0', 'vert', 'vert' if allume else 'rouge')
    cable(P, B_POS, 'Router0', 'Switch1', 'vert' if allume else 'rouge', 'vert')
    cable(P, B_POS, 'Server0', 'Switch1')
    if allume: return bulle(P, "Interfaces allumées : vert des deux côtés", c.p(4, 0, 0.5), 'vert', y=470)
    l = ['Would you like to enter the initial configuration dialog? [yes/no]: ' + ('no' if c.apres(0, 0.6) else '')]
    if c.apres(1):
        l += ['Router>' + tape('enable', c.lin(1, 0.05, 0.8))]
        if c.apres(1, 0.5): l += ['Router#' + tape('configure terminal', c.lin(1, 0.5, 1.2))]
    if c.apres(2):
        l += ['Router(config)#' + tape('interface GigabitEthernet0/0', c.lin(2, 0.0, 1.5))]
        if c.apres(2, 0.35): l += ['Router(config-if)#' + tape('ip address 192.168.1.1 255.255.255.0', c.lin(2, 0.35, 2.0))]
        if c.apres(2, 0.8): l += ['Router(config-if)#' + tape('no shutdown', c.lin(2, 0.8, 0.8))]
    if c.apres(3):
        l += ['%LINK-5-CHANGED: Interface GigabitEthernet0/0, changed state to up',
              'Router(config-if)#' + tape('interface GigabitEthernet0/1', c.lin(3, 0.1, 1.5))]
        if c.apres(3, 0.45): l += ['Router(config-if)#' + tape('ip address 192.168.2.1 255.255.255.0', c.lin(3, 0.45, 1.8))]
        if c.apres(3, 0.85): l += ['Router(config-if)#' + tape('no shutdown', c.lin(3, 0.85, 0.8))]
    a = c.p(0, 0.0, 0.5)
    fenetre(P, 120, 80, 1040, 470, 'Router0', ['Physical', 'Config', 'CLI', 'Attributes'], 'CLI', a=a)
    invite(P, 136, 150, 1008, 384, l, 'IOS Command Line Interface', a=a)

def s_passerelles(P, c):
    ecran(P, cat='End Devices', sous='End Devices')
    appareils(P, B_POS, ['PC0', 'PC1', 'Switch0', 'Router0', 'Switch1', 'Server0'])
    for n1, n2 in [('PC0', 'Switch0'), ('PC1', 'Switch0'), ('Switch0', 'Router0'), ('Router0', 'Switch1'), ('Server0', 'Switch1')]:
        cable(P, B_POS, n1, n2)
    if not c.apres(1):
        a = c.p(0, 0.05, 0.5)
        fenetre(P, 560, 70, 520, 440, 'Server0', ['Physical', 'Config', 'Services', 'Desktop', 'Programming'], 'Desktop', a=a)
        q = c.lin(0, 0.15, 3.0)
        config_ip(P, 560, 70, '192.168.2.10', '255.255.255.0', tape('192.168.2.1', (q - 0.6) / 0.4) if q > 0.6 else '', a=a, focus=2 if q > 0.6 else 0)
    else:
        a = 1.0                                        # la fenêtre de PC0 remplace celle du serveur, sans trou
        fenetre(P, 560, 70, 520, 440, 'PC0', ONGLETS_PC, 'Desktop', a=a)
        config_ip(P, 560, 70, '192.168.1.10', '255.255.255.0', tape('192.168.1.1', c.lin(1, 0.15, 1.2)), a=a, focus=2)
        P.rect(740, 290, 240, 34, bord='rouge', r=4, ep=2.5, a=c.p(1, 0.4, 0.5))

def s_ping_serveur(P, c):
    sim = True
    lig = [('0.000', '--', 'PC0', 'ARP', 'ARP'), ('0.001', 'PC0', 'Switch0', 'ARP', 'ARP'), ('0.002', 'Switch0', 'Router0', 'ARP', 'ARP')]
    if c.apres(2): lig += [('0.010', 'Switch0', 'Router0', 'ICMP', 'ICMP'), ('0.011', 'Router0', 'Switch1', 'ICMP', 'ICMP')]
    pos = {k: (v[0] - 20, v[1]) for k, v in B_POS.items()}
    ecran(P, sim=sim, sim_panel={'filtres': True, 'cf': True, 'lignes': lig if c.apres(1) else []})
    appareils(P, pos, ['PC0', 'PC1', 'Switch0', 'Router0', 'Switch1', 'Server0'])
    for n1, n2 in [('PC0', 'Switch0'), ('PC1', 'Switch0'), ('Switch0', 'Router0'), ('Router0', 'Switch1'), ('Server0', 'Switch1')]:
        cable(P, pos, n1, n2)
    if not c.apres(1):
        a = c.p(0, 0.2, 0.5)
        invite(P, 150, 420, 620, 110, ['C:\\>' + tape('ping 192.168.2.10', c.lin(0, 0.3, 1.6))], 'PC0 · Command Prompt', a=a)
    elif not c.apres(2):
        q = c.lin(1, 0.05, 2.0)
        env(P, [(x, y - 10) for x, y in [pos['PC0'], pos['Switch0'], pos['Router0']]], min(1, q), 'vert')
        bulle(P, "ARP : qui a 192.168.1.1 ? (la passerelle)", c.p(1, 0.3, 0.5), 'vert', y=90)
    elif not c.apres(3):
        a = c.p(2, 0.1, 0.5)
        for k, (titre_, mac, ipl) in enumerate([('Avant le routeur', 'MAC : PC0 → Router0 Gig0/0', 'IP : 192.168.1.10 → 192.168.2.10'),
                                                 ('Après le routeur', 'MAC : Router0 Gig0/1 → Server0', 'IP : 192.168.1.10 → 192.168.2.10')]):
            ak = a if k == 0 else c.p(2, 0.45, 0.5)
            x, y = 190 + k * 360, 76
            P.rect(x, y, 340, 112, fond='blanc', bord='bleu', r=10, ep=2.5, a=ak)
            P.texte(x + 16, y + 22, titre_, 17, 'bleu', 700, 'lm', a=ak)
            P.texte(x + 16, y + 56, mac, 14, 'rouge', 700, 'lm', a=ak)
            P.texte(x + 16, y + 88, ipl, 14, 'vert', 700, 'lm', a=ak)
    else:
        a = c.p(3, 0.0, 0.5)
        invite(P, 150, 380, 620, 160, ['C:\\>ping 192.168.2.10', 'Request timed out.',
                                       'Reply from 192.168.2.10: bytes=32 time<1ms TTL=127',
                                       'Reply from 192.168.2.10: bytes=32 time<1ms TTL=127'][:2 + int(2 * c.lin(3, 0.4, 1.5))], 'PC0 · Command Prompt', a=a)

def s_erreurs(P, c):
    titre(P, "Les erreurs fréquentes")
    cartes = [(0, 'Triangle rouge côté routeur', 'il manque no shutdown', 'rouge'),
              (1, 'PC1 répond, pas le serveur', 'vérifie les passerelles', 'orange'),
              (2, 'Mauvais câble ou mauvais port', "outil Delete, puis recommence", 'violet'),
              (3, 'Tu es perdu ?', 'repars d’un fichier vide : 15 min', 'vert')]
    for k, (i, t1, t2, col) in enumerate(cartes):
        if c.apres(i):
            a = c.p(i, 0, 0.5)
            x, y = 90 + (k % 2) * 560, 150 + (k // 2) * 220
            P.rect(x, y, 520, 180, fond='blanc', bord=col, r=12, ep=3, a=a)
            P.texte(x + 260, y + 66, t1, 26, col, 700, 'mm', a=a)
            P.texte(x + 260, y + 118, t2, 22, 'encre', 600, 'mm', a=a)

DESSINS = [s_intro, s_ecran, s_switch, s_pc, s_cables, s_ip, s_simulation, s_ping, s_arp, s_arp_a, s_routeur, s_cli,
           s_passerelles, s_ping_serveur, s_erreurs]
assert len(DESSINS) == len(TEXTE)

VOIX = os.environ.get('VOIX_DIR', os.path.join(ICI, 'voix-tp1'))
def trouver(num):
    f = sorted(x for x in glob.glob(os.path.join(VOIX, num + '.*')) if not x.endswith('.json'))
    return f[0] if f else os.path.join(VOIX, num + '.mp3')

SCENES = [dict(dessin=d, phrases=ph, audio=trouver(cle[:2]), **({'fin': 2.0} if d is s_erreurs else {}))
          for d, (cle, _, ph) in zip(DESSINS, TEXTE)]

if __name__ == '__main__':
    sortie = sys.argv[1]
    apercu = sys.argv[2] if len(sys.argv) > 2 else None
    t = produire(SCENES, sortie, os.environ.get('KOKORO_DIR', '/home/claude/kokoro'), PRONONCE, apercu=apercu)
    print('durée %d min %02d' % (int(t) // 60, int(t) % 60))
