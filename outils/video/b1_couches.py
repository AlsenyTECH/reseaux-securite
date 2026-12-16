# -*- coding: utf-8 -*-
"""Vidéo de l'étape « Couches 2 et 3 : trame, paquet, MAC, IP » (partie Les bases)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moteur import *

PRONONCE = [
    (r'0x0800', 'zéro huit zéro zéro'), (r'0x0806', 'zéro huit zéro six'),
    (r'\bIP\b', 'I P'), (r'\bARP\b', 'A R P'), (r'\bDHCP\b', 'D H C P'), (r'\bMAC\b', 'mac'),
    (r'\bNAC\b', 'nac'), (r'/24', 'slash vingt-quatre'), (r'\bFF\b', 'F F'), (r'(?<=\d)\.(?=\d)', ' point '),
    (r'\bWi-Fi\b', 'wifi'), (r'\bping\b', 'pingue'),
]

def maison(P, x, y, nom, a=1.0):
    P.rect(x - 40, y - 10, 80, 60, fond='blanc', bord='encre', r=3, a=a)
    P.d.polygon([((x - 50) * S, (y - 8) * S), (x * S, (y - 48) * S), ((x + 50) * S, (y - 8) * S)], fill=P._c('bleu', a))
    P.rect(x - 10, y + 20, 20, 30, fond='bleu', r=2, ep=0, a=a)
    P.texte(x, y + 62, nom, 20, 'encre', 700, 'ma', a=a)

# ─────────────────────────────────────────────────────────────────────────────
def s_intro(P, c):
    titre(P, "Couches 2 et 3", "Comment un message trouve sa destination")
    pc(P, 260, 340, 'PC A'); switch(P, 640, 360); pc(P, 1020, 340, 'PC B')
    P.ligne([(312, 340), (560, 360)], 'gris', 3); P.ligne([(720, 360), (968, 340)], 'gris', 3)
    q = c.lin(0, 0.15, 2.6)
    if 0 < q < 1:
        x, y = sur_chemin([(312, 330), (640, 330), (968, 330)], q)
        enveloppe(P, x, y - 40, ['ping'], 'bleu')
    if c.apres(1):
        P.texte(640, 210, '?', 90, 'rouge', 700, 'mm', a=c.p(1, 0, 0.5))
    if c.apres(2):
        bandeau(P, "Deux adresses suffisent : la MAC et l'IP", c.p(2, 0.3, 0.5))

def s_lettre(P, c):
    titre(P, "Une lettre et des facteurs")
    xs = [200, 640, 1080]
    for x, n in zip(xs, ['Toi', 'Centre de tri', 'Ton ami']):
        maison(P, x, 300, n, a=c.p(0, 0, 0.6))
    P.ligne([(250, 320), (590, 320)], 'ligne', 3, a=c.p(0, 0, 0.6), pointille=8)
    P.ligne([(690, 320), (1030, 320)], 'ligne', 3, a=c.p(0, 0, 0.6), pointille=8)
    if c.apres(1):
        q = c.lin(2, 0.0, max(0.1, c.ph[2][1] - c.ph[2][0])) if c.apres(2) else 0
        x, y = sur_chemin([(200, 190), (640, 190), (1080, 190)], q)
        a = c.p(1, 0, 0.5)
        enveloppe(P, x, y, ['À : ton ami, quartier B'], 'bleu', a=a, larg=230)
        main = 'Remis à : ton facteur' if q < 0.5 else "Remis à : facteur du quartier B"
        if c.apres(2):
            P.texte(x, y + 30, main, 18, 'rouge', 600, 'ma', a=a)
    if c.apres(3):
        a = c.p(3, 0.1, 0.6)
        P.rect(150, 470, 450, 70, fond='fond_bleu', bord='bleu', r=10, a=a)
        P.texte(375, 505, "L'adresse sur l'enveloppe = adresse IP", 22, 'bleu', 700, 'mm', a=a)
        a2 = c.p(3, 0.5, 0.6)
        P.rect(680, 470, 450, 70, fond='fond_rouge', bord='rouge', r=10, a=a2)
        P.texte(905, 505, "La main qui la reçoit = adresse MAC", 22, 'rouge', 700, 'mm', a=a2)

def s_couches(P, c):
    titre(P, "Les couches et leurs adresses")
    rows = [('1 · Physique', 'des bits', '—', 'câble'), ('2 · Liaison', 'des trames', 'adresse MAC', 'switch'),
            ('3 · Réseau', 'des paquets', 'adresse IP', 'routeur'), ('4 · Transport', 'des segments', 'port', 'pare-feu')]
    x0, y0, ws = 60, 130, [190, 170, 170, 140]
    hdr = ['Couche', 'Transporte', 'Adresse', 'Lue par']
    a = c.p(0, 0, 0.6)
    xx = x0
    for h, w in zip(hdr, ws):
        P.texte(xx + 10, y0, h, 19, 'gris', 600, 'la', a=a); xx += w
    for k, r in enumerate(rows):
        y = y0 + 40 + k * 70
        ak = c.p(0, 0.15 * k, 0.5)
        hl = (k == 1 and c.apres(1)) or (k == 2 and c.apres(2))
        col = 'rouge' if k == 1 else 'bleu'
        P.rect(x0, y, sum(ws), 58, fond=('fond_rouge' if k == 1 else 'fond_bleu') if hl else 'blanc',
               bord=col if hl else 'ligne', r=8, ep=3 if hl else 1.5, a=ak)
        xx = x0
        for j, (v, w) in enumerate(zip(r, ws)):
            P.texte(xx + 10, y + 29, v, 21, (col if hl else 'encre'), 700 if j == 0 or hl else 400, 'lm', a=ak); xx += w
    if c.apres(3):
        cx, cy = 980, 330
        p1, p2 = c.p(3, 0.25, 0.9), c.p(3, 0.55, 0.9)
        P.rect(cx - 210, cy - 120, 420, 240, fond='fond_rouge', bord='rouge', r=10, a=p2 if p2 > 0 else 0)
        P.texte(cx - 195, cy - 108, 'Trame (MAC)', 20, 'rouge', 700, 'la', a=p2)
        P.rect(cx - 160, cy - 70, 320, 160, fond='fond_bleu', bord='bleu', r=10, a=max(p1, 0.01) if p1 > 0 else 0)
        P.texte(cx - 145, cy - 58, 'Paquet (IP)', 20, 'bleu', 700, 'la', a=p1)
        sy = cy + 20 - (1 - c.p(3, 0.0, 0.9)) * 0
        P.rect(cx - 100, sy - 30, 200, 60, fond='blanc', bord='vert', r=8, a=c.p(3, 0, 0.5))
        P.texte(cx, sy, 'Segment (TCP)', 20, 'vert', 700, 'mm', a=c.p(3, 0, 0.5))
        bandeau(P, "Chaque couche emballe celle du dessus : l'encapsulation", c.p(3, 0.7, 0.5))

def s_mac(P, c):
    titre(P, "L'adresse MAC")
    if not c.apres(2):
        pc(P, 330, 330, 'Un ordinateur', hl='bleu')
        P.rect(560, 230, 520, 70, fond='blanc', bord='bleu', r=8, a=c.p(0, 0.3, 0.6))
        P.texte(580, 265, 'Carte filaire', 21, 'bleu', 700, 'lm', a=c.p(0, 0.3, 0.6))
        P.texte(760, 265, '00:23:5E:BF:45:6A', 23, 'encre', 400, 'lm', mono=True, a=c.p(0, 0.3, 0.6))
        P.ligne([(385, 310), (560, 265)], 'bleu', 2, a=c.p(0, 0.3, 0.6))
        if c.apres(1):
            a = c.p(1, 0.2, 0.6)
            P.rect(560, 340, 520, 70, fond='blanc', bord='violet', r=8, a=a)
            P.texte(580, 375, 'Carte Wi-Fi', 21, 'violet', 700, 'lm', a=a)
            P.texte(760, 375, '3C:22:FB:10:7A:01', 23, 'encre', 400, 'lm', mono=True, a=a)
            P.ligne([(385, 330), (560, 375)], 'violet', 2, a=a)
            bandeau(P, "Une adresse MAC par carte réseau", c.p(1, 0.5, 0.5))
        else:
            bandeau(P, "L'adresse de la carte réseau, pas de l'ordinateur", c.p(0, 0.5, 0.5))
    elif not c.apres(3):
        a = c.p(2, 0, 0.6)
        P.texte(640, 260, '00:23:5E', 64, 'bleu', 700, 'rm', mono=True, a=a)
        P.texte(640, 260, ':BF:45:6A', 64, 'encre', 700, 'lm', mono=True, a=a)
        a2 = c.p(2, 0.5, 0.6)
        P.ligne([(250, 310), (250, 325), (630, 325), (630, 310)], 'bleu', 3, a=a2)
        P.texte(440, 345, 'le constructeur', 22, 'bleu', 600, 'ma', a=a2)
        P.ligne([(650, 310), (650, 325), (1030, 325), (1030, 310)], 'gris', 3, a=a2)
        P.texte(840, 345, 'la carte', 22, 'gris', 600, 'ma', a=a2)
        bandeau(P, "48 bits = 6 octets en hexadécimal", c.p(2, 0.2, 0.5))
    else:
        P.texte(640, 150, 'FF:FF:FF:FF:FF:FF', 44, 'rouge', 700, 'mm', mono=True, a=c.p(3, 0, 0.5))
        switch(P, 640, 330)
        pcs = [(220, 500), (500, 540), (780, 540), (1060, 500)]
        for k, (x, y) in enumerate(pcs):
            pc(P, x, y, 'PC %d' % (k + 1)); P.ligne([(x, y - 46), (640, 352)], 'ligne', 2)
        q = c.lin(3, 0.15, 1.2); q2 = c.lin(3, 0.45, 1.4)
        if 0 < q < 1:
            x, y = sur_chemin([(640, 210), (640, 310)], q); enveloppe(P, x, y, ['diffusion'], 'rouge')
        if q2 > 0:
            for (x, y) in pcs:
                px, py = sur_chemin([(640, 352), (x, y - 46)], q2)
                enveloppe(P, px, py, ['diffusion'], 'rouge', a=1 - max(0, q2 - 0.9) * 10)
        bandeau(P, "Diffusion : toutes les machines du réseau local", c.p(3, 0.5, 0.5), 'rouge')

def s_trame(P, c):
    titre(P, "La trame Ethernet")
    champs = [('MAC destination', '6 octets', 'rouge', 230), ('MAC source', '6 octets', 'rouge', 200),
              ('Type', '2 octets', 'violet', 150), ('Données', '46 à 1500 octets', 'bleu', 330), ('Contrôle', '4 octets', 'vert', 150)]
    quand = [(1, 0.0), (1, 0.5), (2, 0.0), (3, 0.0), (3, 0.5)]
    x = 640 - sum(w for *_, w in champs) / 2
    for (n, taille, col, w), (i, a0) in zip(champs, quand):
        a = c.p(i, a0, 0.5) if c.apres(i, a0) else 0
        P.rect(x, 240, w - 6, 100, fond='blanc', bord=col, r=6, ep=3, a=a)
        P.texte(x + (w - 6) / 2, 278, n, 21, col, 700, 'mm', a=a)
        P.texte(x + (w - 6) / 2, 312, taille, 18, 'gris', 400, 'mm', a=a)
        x += w
    if c.apres(2):
        a = c.p(2, 0.3, 0.6)
        P.rect(330, 380, 620, 110, fond='fond_bleu', bord='violet', r=10, a=a)
        P.texte(360, 412, '0x0800', 24, 'violet', 700, 'lm', mono=True, a=a); P.texte(500, 412, '→ un paquet IPv4', 22, 'encre', 400, 'lm', a=a)
        P.texte(360, 458, '0x0806', 24, 'violet', 700, 'lm', mono=True, a=c.p(2, 0.65, 0.5)); P.texte(500, 458, '→ un message ARP', 22, 'encre', 400, 'lm', a=c.p(2, 0.65, 0.5))
    if c.apres(3):
        bandeau(P, "Le contrôle détecte l'erreur : la trame abîmée est jetée", c.p(3, 0.5, 0.5), 'vert')

def s_ip(P, c):
    titre(P, "L'adresse IP et son masque")
    a = c.p(0, 0, 0.6)
    P.texte(640, 220, '192.168.1', 72, 'bleu', 700, 'rm', mono=True, a=a)
    P.texte(640, 220, '.10', 72, 'orange', 700, 'lm', mono=True, a=a)
    P.texte(790, 220, '/24', 48, 'gris', 700, 'lm', mono=True, a=c.p(1, 0, 0.5))
    if c.apres(1):
        a1 = c.p(1, 0.3, 0.6)
        P.texte(640, 310, '255.255.255', 40, 'bleu', 400, 'rm', mono=True, a=a1)
        P.texte(640, 310, '.0', 40, 'orange', 400, 'lm', mono=True, a=a1)
        P.texte(170, 310, 'masque', 22, 'gris', 600, 'lm', a=a1)
    if c.apres(2):
        a2 = c.p(2, 0, 0.6)
        P.rect(250, 380, 380, 90, fond='fond_bleu', bord='bleu', r=10, a=a2)
        P.texte(440, 412, 'le réseau', 24, 'bleu', 700, 'mm', a=a2); P.texte(440, 446, '192.168.1.0', 22, 'encre', 400, 'mm', mono=True, a=a2)
        a3 = c.p(2, 0.6, 0.6)
        P.rect(680, 380, 300, 90, fond='fond_rouge', bord='orange', r=10, a=a3)
        P.texte(830, 412, 'la machine', 24, 'orange', 700, 'mm', a=a3); P.texte(830, 446, 'n° 10', 22, 'encre', 400, 'mm', a=a3)

def s_regle(P, c):
    titre(P, "La règle d'or")
    a = c.p(0, 0.2, 0.6)
    P.rect(420, 130, 440, 80, fond='blanc', bord='encre', r=12, ep=3, a=a)
    P.texte(640, 170, 'La destination est-elle', 24, 'encre', 700, 'mm', a=a)
    P.texte(640, 196, 'sur mon réseau ?', 24, 'encre', 700, 'mm', a=a)
    if c.apres(1):
        a1 = c.p(1, 0, 0.6)
        P.fleche(520, 212, 330, 300, 'vert', 4, a=a1, prog=a1)
        P.texte(390, 245, 'oui', 22, 'vert', 700, 'mm', a=a1)
        P.rect(100, 310, 460, 110, fond='fond_vert', bord='vert', r=10, a=a1)
        P.texte(330, 350, 'La trame part vers', 22, 'encre', 400, 'mm', a=a1)
        P.texte(330, 385, 'la MAC de la destination', 24, 'vert', 700, 'mm', a=a1)
    if c.apres(2):
        a2 = c.p(2, 0, 0.6)
        P.fleche(760, 212, 950, 300, 'orange', 4, a=a2, prog=a2)
        P.texte(890, 245, 'non', 22, 'orange', 700, 'mm', a=a2)
        P.rect(720, 310, 460, 110, fond='fond_rouge', bord='orange', r=10, a=a2)
        P.texte(950, 350, 'La trame part vers', 22, 'encre', 400, 'mm', a=a2)
        P.texte(950, 385, 'la MAC de la passerelle', 24, 'orange', 700, 'mm', a=a2)
        a3 = c.p(2, 0.55, 0.6)
        P.rect(300, 470, 680, 70, fond='fond_bleu', bord='bleu', r=10, a=a3)
        P.texte(640, 505, "Dans les deux cas : IP de destination = la destination finale", 22, 'bleu', 700, 'mm', a=a3)

# ── topologie commune ─────────────────────────────────────────────────────────
A, B, S1, R, S2, SV = (150, 215), (150, 470), (390, 340), (650, 340), (890, 340), (1120, 340)
def reseau(P, hl=(), table=None, a_table=1.0):
    P.rect(40, 120, 640, 470, bord='bleu', r=14, ep=2, a=0.6)
    P.texte(56, 132, 'réseau 192.168.1.0/24', 18, 'bleu', 600, 'la')
    P.rect(620, 140, 620, 360, bord='violet', r=14, ep=2, a=0.6)
    P.texte(1225, 152, 'réseau 192.168.2.0/24', 18, 'violet', 600, 'ra')
    for p, q in [((A[0] + 52, A[1]), (S1[0] - 80, S1[1])), ((B[0] + 52, B[1]), (S1[0] - 80, S1[1])),
                 ((S1[0] + 80, S1[1]), (R[0] - 38, R[1])), ((R[0] + 38, R[1]), (S2[0] - 80, S2[1])), ((S2[0] + 80, S2[1]), (SV[0] - 34, SV[1]))]:
        P.ligne([p, q], 'gris', 3)
    pc(P, *A, 'PC A', '192.168.1.10', hl='rouge' if 'A' in hl else None)
    pc(P, *B, 'PC B', '192.168.1.20', hl='rouge' if 'B' in hl else None)
    switch(P, *S1, 'Switch')
    routeur(P, *R, 'Routeur', '.1.1 | .2.1', hl='rouge' if 'R' in hl else None)
    switch(P, *S2, 'Switch')
    serveur(P, *SV, 'Serveur', '192.168.2.10', hl='rouge' if 'SV' in hl else None)
    if table is not None:
        P.rect(330, 470, 360, 100, fond='terminal', r=8, ep=0, a=a_table)
        P.texte(346, 484, 'Table ARP de A', 17, 'jaune', 700, 'la', mono=True, a=a_table)
        for k, l in enumerate(table or ['(vide)']):
            P.texte(346, 514 + 24 * k, l, 16, 'term_txt', 400, 'la', mono=True, a=a_table)

def voyage(P, c, i, a0, chemin, lignes, coul, d=1.6, jusqu_a=None):
    """Une trame qui va du début à la fin du chemin, puis reste à l'arrivée jusqu'à la phrase jusqu_a."""
    q = c.lin(i, a0, d)
    garde = jusqu_a is not None and (jusqu_a >= len(c.ph) or not c.apres(jusqu_a))
    if 0 < q < 1 or (q >= 1 and garde):
        x, y = sur_chemin(chemin, min(q, 1))
        enveloppe(P, x, y - 34, lignes, coul)
    return q

def s_arp(P, c):
    titre(P, "ARP, sur un même réseau")
    tab = ['192.168.1.20 → MAC de B'] if c.apres(5) else []
    reseau(P, hl=('A', 'B') if c.apres(0) and not c.apres(2) else (), table=tab if c.apres(1) else None, a_table=c.p(1, 0.4, 0.5))
    if c.apres(1) and not c.apres(2):
        bandeau(P, "Même réseau : il faut la MAC de B", c.p(1, 0.2, 0.5))
    if c.apres(2):
        voyage(P, c, 2, 0.3, [A, S1], ['ARP : qui a .1.20 ?', 'MAC dst FF:FF:FF:FF:FF:FF'], 'rouge', 2.4, jusqu_a=3)
    if c.apres(3):
        for dest in (B, R):
            voyage(P, c, 3, 0.05, [S1, dest], ['ARP : qui a .1.20 ?'], 'rouge', 2.4, jusqu_a=4)
        if c.apres(3, 0.1) and not c.apres(4):
            bandeau(P, "Le switch copie la diffusion sur tous ses ports", c.p(3, 0.3, 0.5), 'rouge')
    if c.apres(4):
        voyage(P, c, 4, 0.25, [B, S1, A], ["ARP : .1.20, c'est moi", 'voici ma MAC'], 'vert', 3.0, jusqu_a=5)
        if not c.apres(5): bandeau(P, "Seul B répond, et directement à A", c.p(4, 0.2, 0.5), 'vert')
    if c.apres(5):
        voyage(P, c, 5, 0.4, [A, S1, B], ['ICMP (ping)', 'MAC A → MAC B'], 'bleu', 3.0, jusqu_a=99)

def s_routeur(P, c):
    titre(P, "Vers un autre réseau")
    if c.apres(4):
        a = c.p(4, 0, 0.6)
        P.texte(640, 150, 'La même trame, avant et après le routeur', 26, 'encre', 700, 'mm', a=a)
        for k, (x, m1) in enumerate([(330, 'MAC A → MAC routeur'), (950, 'MAC routeur → MAC serveur')]):
            P.rect(x - 250, 230, 500, 150, fond='blanc', bord='bleu', r=10, ep=3, a=a)
            P.texte(x - 220, 262, m1, 28, 'rouge', 700, 'la', a=a)
            P.texte(x - 220, 318, 'IP .1.10 → .2.10', 28, 'vert', 700, 'la', a=a)
        routeur(P, 640, 305, 'routeur', a=a)
        P.texte(330, 420, 'avant', 22, 'gris', 600, 'mm', a=a); P.texte(950, 420, 'après', 22, 'gris', 600, 'mm', a=a)
        P.texte(640, 500, 'MAC : changées', 30, 'rouge', 700, 'mm', a=c.p(4, 0.3, 0.5))
        P.texte(640, 550, 'IP : identiques', 30, 'vert', 700, 'mm', a=c.p(4, 0.45, 0.5))
        bandeau(P, "Les MAC changent à chaque saut, les IP ne bougent pas", c.p(4, 0.6, 0.5))
        return
    reseau(P, hl=('A', 'SV') if not c.apres(1) else (('R',) if not c.apres(3) else ()))
    if c.apres(1) and not c.apres(2):
        bandeau(P, "Autre réseau : on cherche la MAC de la passerelle", c.p(1, 0.3, 0.5), 'orange')
    if c.apres(2):
        voyage(P, c, 2, 0.0, [A, S1, R], ['ARP : qui a .1.1 ?'], 'rouge', 1.8)
        voyage(P, c, 2, 0.22, [R, S1, A], ["ARP : .1.1, c'est moi"], 'vert', 1.8)
        voyage(P, c, 2, 0.5, [A, S1, R], ['MAC A → MAC routeur', 'IP .1.10 → .2.10'], 'bleu', 3.0, jusqu_a=3)
    if c.apres(3):
        voyage(P, c, 3, 0.35, [R, S2, SV], ['MAC routeur → MAC serveur', 'IP .1.10 → .2.10'], 'bleu', 3.0, jusqu_a=4)

def s_secu(P, c):
    titre(P, "Le danger : ARP ne vérifie rien")
    AT = (390, 540)
    P.ligne([(A[0] + 52, A[1]), (S1[0] - 80, S1[1])], 'gris', 3)
    P.ligne([(S1[0] + 80, S1[1]), (R[0] - 38, R[1])], 'gris', 3)
    P.ligne([(S1[0], S1[1] + 22), (AT[0], AT[1] - 46)], 'gris', 3)
    pc(P, *A, 'PC A', '192.168.1.10'); switch(P, *S1, 'Switch'); routeur(P, *R, 'Passerelle', '192.168.1.1')
    pc(P, *AT, 'Attaquant', '192.168.1.66', hl='rouge')
    if c.apres(1):
        voyage(P, c, 1, 0.15, [AT, S1, A], ["ARP : .1.1, c'est moi", "(c'est faux)"], 'rouge', 3.0, jusqu_a=2)
    if c.apres(2):
        a = c.p(2, 0, 0.6)
        P.rect(860, 180, 360, 90, fond='terminal', r=8, ep=0, a=a)
        P.texte(876, 196, 'Table ARP de A', 17, 'jaune', 700, 'la', mono=True, a=a)
        P.texte(876, 228, '192.168.1.1 → MAC attaquant', 16, (240, 145, 134), 400, 'la', mono=True, a=a)
        q = c.lin(2, 0.2, 3.0) % 1 if c.apres(2, 0.2) else 0
        if q > 0:
            x, y = sur_chemin([A, S1, AT, S1, R], q)
            enveloppe(P, x, y - 30, ['ton trafic'], 'rouge')
        bandeau(P, "L'usurpation ARP : l'homme du milieu", c.p(2, 0.5, 0.5), 'rouge')
    if c.apres(3):
        a = c.p(3, 0, 0.6)
        P.rect(760, 330, 460, 150, fond='fond_rouge', bord='rouge', r=10, a=a)
        P.texte(990, 375, 'La couche 2 fait confiance', 24, 'rouge', 700, 'mm', a=a)
        P.texte(990, 408, 'à tout le monde.', 24, 'rouge', 700, 'mm', a=a)
        P.texte(990, 446, 'Le NAC vient le corriger.', 21, 'encre', 600, 'mm', a=a)

def s_bilan(P, c):
    titre(P, "À retenir")
    cartes = [(1, 'MAC', 'livre la trame au voisin', 'lue par le switch', 'rouge'),
              (2, 'IP', 'désigne le destinataire final', 'lue par le routeur, ne change pas', 'bleu'),
              (3, 'ARP', 'trouve la MAC à partir de l\'IP', 'question en diffusion', 'vert')]
    for k, (i, t1, t2, t3, col) in enumerate(cartes):
        a = c.p(i, 0, 0.6) if c.apres(i) else 0
        x = 80 + k * 380
        P.rect(x, 150, 350, 260, fond='blanc', bord=col, r=12, ep=3, a=a)
        P.texte(x + 175, 210, t1, 52, col, 700, 'mm', a=a)
        P.texte(x + 175, 290, t2, 22, 'encre', 600, 'mm', a=a)
        P.texte(x + 175, 330, t3, 19, 'gris', 400, 'mm', a=a)
    if c.apres(4):
        a = c.p(4, 0, 0.6)
        terminal(P, 300, 450, 680, [('À toi : Packet Tracer → mode Simulation', 'jaune'),
                                    ('filtres ARP et ICMP, puis ping 192.168.1.20', None)], a=a, taille=19)

SCENES = [
    dict(dessin=s_intro, phrases=[
        "Tu tapes ping, tu appuies sur Entrée, et une seconde plus tard la réponse revient.",
        "Mais comment ce message a-t-il trouvé la bonne machine, parmi toutes celles du réseau ?",
        "Dans cette vidéo, on suit un message trame par trame. Tu vas voir que deux adresses suffisent à tout expliquer."]),
    dict(dessin=s_lettre, phrases=[
        "Commençons par une image. Tu envoies une lettre à un ami qui habite dans un autre quartier.",
        "Son adresse est écrite sur l'enveloppe, et elle ne change jamais pendant tout le trajet.",
        "Pourtant, la lettre passe de main en main : ton facteur la remet au centre de tri, qui la confie au facteur de l'autre quartier.",
        "En réseau, l'adresse sur l'enveloppe, c'est l'adresse IP. Et la main à qui l'on remet la lettre maintenant, c'est l'adresse MAC."]),
    dict(dessin=s_couches, phrases=[
        "Le réseau est organisé en couches. Pour ce semestre, quatre suffisent.",
        "La couche deux, la liaison, transporte des trames, avec l'adresse MAC. C'est elle que lit le switch.",
        "La couche trois, le réseau, transporte des paquets, avec l'adresse IP. C'est elle que lit le routeur.",
        "Et chaque couche emballe celle du dessus : le segment entre dans le paquet, et le paquet entre dans la trame. C'est l'encapsulation."]),
    dict(dessin=s_mac, phrases=[
        "L'adresse MAC, c'est l'adresse de la carte réseau, pas de l'ordinateur.",
        "Un ordinateur avec une carte filaire et une carte Wi-Fi a donc deux adresses MAC.",
        "Elle fait quarante-huit bits, écrits en six octets hexadécimaux. Les trois premiers désignent le constructeur de la carte.",
        "Et une adresse est spéciale : FF partout. C'est la diffusion : la trame est reçue par toutes les machines du réseau local."]),
    dict(dessin=s_trame, phrases=[
        "Voici une trame Ethernet, champ par champ.",
        "D'abord l'adresse MAC de destination, puis celle de la source : six octets chacune.",
        "Ensuite le type, qui dit ce que transporte la trame : 0x0800 pour un paquet IP version quatre, 0x0806 pour un message ARP.",
        "Puis les données, et à la fin un contrôle qui permet de détecter une erreur. Une trame abîmée est simplement jetée."]),
    dict(dessin=s_ip, phrases=[
        "L'adresse IP, elle, est donnée par l'administrateur, ou par un serveur DHCP.",
        "Avec son masque, /24, elle dit deux choses : le réseau auquel appartient la machine, et qui elle est dans ce réseau.",
        "Ici, les trois premiers nombres forment le réseau, 192.168.1. Le dernier désigne la machine."]),
    dict(dessin=s_regle, phrases=[
        "Avant d'envoyer quoi que ce soit, une machine se pose toujours la même question : la destination est-elle sur mon réseau ?",
        "Si oui, la trame part directement vers l'adresse MAC de la destination.",
        "Si non, la trame part vers l'adresse MAC de la passerelle, c'est-à-dire du routeur. Mais l'adresse IP de destination, elle, reste celle de la destination finale."]),
    dict(dessin=s_arp, phrases=[
        "Passons à la pratique. A veut envoyer un ping à B. Les deux sont sur le réseau 192.168.1.0.",
        "A applique son masque : même réseau. Il lui faut donc l'adresse MAC de B. Il regarde sa table ARP : elle est vide.",
        "Alors A pose la question à tout le monde, en diffusion : qui a l'adresse 192.168.1.20 ? Répondez à 192.168.1.10.",
        "Le switch copie cette trame sur tous ses ports. Tout le monde la reçoit, le routeur aussi.",
        "Seul B répond, et directement à A : 192.168.1.20, c'est moi, et voici mon adresse MAC.",
        "A note la réponse dans sa table ARP. Maintenant, il peut fabriquer sa trame, et le ping part vers B."]),
    dict(dessin=s_routeur, phrases=[
        "Maintenant, A veut joindre le serveur, à l'adresse 192.168.2.10.",
        "Ce n'est pas son réseau. Donc A ne cherche pas la MAC du serveur : il cherche celle de sa passerelle, le routeur.",
        "Question ARP pour 192.168.1.1, réponse du routeur. A envoie alors sa trame à la MAC du routeur, avec, dans le paquet, l'IP du serveur.",
        "Le routeur ouvre la trame, lit l'IP de destination, et fabrique une nouvelle trame pour l'autre réseau : de sa MAC vers celle du serveur.",
        "Regarde bien : les adresses MAC ont changé. Les adresses IP, elles, n'ont pas bougé. C'est exactement la lettre et les facteurs."]),
    dict(dessin=s_secu, phrases=[
        "Un détail change tout pour la sécurité : ARP ne vérifie jamais qui répond.",
        "Un attaquant peut donc répondre à la place de la passerelle : 192.168.1.1, c'est moi.",
        "A le croit, et envoie désormais tout son trafic à l'attaquant, qui le lit avant de le faire suivre. C'est l'usurpation ARP, la base d'une attaque de l'homme du milieu.",
        "Retiens-le : la couche deux fait confiance à tout le monde. C'est précisément ce que le contrôle d'accès au réseau, le NAC, vient corriger."]),
    dict(dessin=s_bilan, fin=2.0, phrases=[
        "Résumons.",
        "L'adresse MAC livre la trame au voisin, sur le réseau local. Le switch la lit.",
        "L'adresse IP désigne le destinataire final. Le routeur la lit, et elle ne change pas en route.",
        "ARP fait le lien entre les deux, en posant sa question à tout le monde.",
        "À toi maintenant : ouvre Packet Tracer, passe en mode simulation, et regarde tout cela se produire sous tes yeux."]),
]

# Voix enregistrée à part (VOIX_DIR/01.mp3 … 11.mp3) : chaque piste lit le texte de dire.py, le même que celui des
# sous-titres avec les adresses et les sigles en toutes lettres. Sans VOIX_DIR, la voix de synthèse Kokoro lit les scènes.
if os.environ.get('VOIX_DIR'):
    import glob
    from dire import REMPLACEMENTS as PRONONCE
    for k, sc in enumerate(SCENES, 1):
        f = sorted(x for x in glob.glob(os.path.join(os.environ['VOIX_DIR'], '%02d.*' % k)) if not x.endswith('.json'))
        sc['audio'] = f[0] if f else os.path.join(os.environ['VOIX_DIR'], '%02d.mp3' % k)

if __name__ == '__main__':
    sortie = sys.argv[1]
    apercu = sys.argv[2] if len(sys.argv) > 2 else None
    t = produire(SCENES, sortie, os.environ.get('KOKORO_DIR', '/home/claude/kokoro'), PRONONCE, apercu=apercu)
    print('durée %d min %02d' % (int(t) // 60, int(t) % 60))
