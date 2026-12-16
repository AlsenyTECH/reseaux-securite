# -*- coding: utf-8 -*-
"""Vidéo « Le TP de l'étape 3 dans Packet Tracer » : les VLAN et le routeur sur un bâton, clic par clic.

L'écran est redessiné d'après Packet Tracer 8 (le même que la vidéo du TP de l'étape 1, dont on reprend les outils).
La voix est enregistrée à part : VOIX_DIR/01.mp3 … 12.mp3, avec NN.mots.json. Texte : tp3_texte.py.
"""
import sys, os, glob, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moteur import *
import tp1_packet_tracer as T
from tp1_packet_tracer import (ecran, fenetre, config_ip, invite, tape, bulle, curseur, deplace, ONGLETS_PC,
                               panneau_simulation, cat_xy, sous_xy, modele_xy, SIM_XY, AVANCE_XY, BLEU_SEL)
from tp3_texte import SCENES as TEXTE, PRONONCE

VOIX = os.environ.get('VOIX_DIR', os.path.join(ICI, 'voix-tp3'))
VC = {10: 'bleu', 20: 'violet'}

# ── la maquette : un switch, quatre PC, un routeur ───────────────────────────
SWP = (420, 200)
PCP = [(140, 430), (320, 430), (520, 430), (700, 430)]
VL = [10, 10, 20, 20]
RTP = (760, 200)

def pied_switch(k):
    return (SWP[0] - 60 + k * 40, SWP[1] + 22)

def triangle(P, x, y, ux, uy, etat, a=1.0):
    cx, cy = x + ux * 22, y + uy * 22
    if etat == 'orange':
        P.cercle(cx, cy, 6, fond='orange', a=a); return
    d = -1 if etat == 'vert' else 1
    P.d.polygon([((cx - 6) * S, (cy - 5 * d) * S), ((cx + 6) * S, (cy - 5 * d) * S), (cx * S, (cy + 6 * d) * S)],
                fill=P._c('vert' if etat == 'vert' else 'rouge', a))

def lien(P, p1, p2, e1='vert', e2='vert', coul='encre', a=1.0, prog=1.0):
    if a <= 0 or prog <= 0: return
    pe = (p1[0] + (p2[0] - p1[0]) * prog, p1[1] + (p2[1] - p1[1]) * prog)
    P.ligne([p1, pe], coul, 2.5, a=a)
    if prog < 1: return
    L = math.hypot(p2[0] - p1[0], p2[1] - p1[1]); ux, uy = (p2[0] - p1[0]) / L, (p2[1] - p1[1]) / L
    triangle(P, p1[0], p1[1], ux, uy, e1, a); triangle(P, p2[0], p2[1], -ux, -uy, e2, a)

def maquette(P, n_pc=4, cables=4, couleurs=False, routeur_=False, lien_r=None, etat_pc='vert', a=1.0, zones=False):
    if zones:
        for v, (x0, x1) in [(10, (70, 400)), (20, (450, 780))]:
            P.rect(x0, 350, x1 - x0, 165, bord=VC[v], r=14, ep=2.5, a=a)
            P.texte(x1 - 12, 505, 'VLAN %d' % v, 16, VC[v], 700, 'rb', a=a)
    for k in range(min(n_pc, cables)):
        x, y = PCP[k]
        lien(P, pied_switch(k), (x, y - 50), etat_pc, 'vert', VC[VL[k]] if couleurs else 'encre', a=a)
    switch(P, *SWP, '', a=a)
    P.texte(SWP[0] - 92, SWP[1] - 6, 'Switch0', 20, 'encre', 700, 'rm', a=a)
    P.texte(SWP[0] - 92, SWP[1] + 16, '2960', 16, 'gris', 400, 'rm', a=a)
    for k in range(n_pc):
        pc(P, *PCP[k], 'PC%d' % k, a=a)
    if routeur_:
        routeur(P, *RTP, 'Router0', '2911', a=a)
        if lien_r:
            lien(P, (SWP[0] + 80, SWP[1]), (RTP[0] - 38, RTP[1]), lien_r[0], lien_r[1], 'encre', a=a)

def cli(P, titre_, lignes, a=1.0, onglets=('Physical', 'Config', 'CLI', 'Attributes')):
    fenetre(P, 120, 96, 1040, 452, titre_, list(onglets), 'CLI', a=a)
    invite(P, 136, 166, 1008, 370, lignes, 'IOS Command Line Interface', a=a)

def saisie(c, i, debut, d, invite_, cmd):
    return invite_ + tape(cmd, c.lin(i, debut, d))

# ── scènes ───────────────────────────────────────────────────────────────────
def s_intro(P, c):
    titre(P, "Le TP de l'étape 3 dans Packet Tracer", "Les VLAN : clic par clic")
    a = c.p(0, 0.1, 0.8)
    off = (120, 80)
    def dec(p): return (p[0] + off[0], p[1] + off[1])
    for k in range(4):
        P.ligne([dec(pied_switch(k)), dec((PCP[k][0], PCP[k][1] - 50))], VC[VL[k]], 3, a=a)
    switch(P, *dec(SWP), '', a=a)
    P.texte(dec(SWP)[0] - 92, dec(SWP)[1], 'Switch', 20, 'encre', 700, 'rm', a=a)
    for k in range(4):
        pc(P, *dec(PCP[k]), 'PC%d' % k, a=a)
    if c.apres(1):
        for v, (x0, x1) in [(10, (70, 400)), (20, (450, 780))]:
            P.rect(x0 + off[0], 350 + off[1], x1 - x0, 150, bord=VC[v], r=14, ep=2.5, a=c.p(1, 0, 0.5))
            P.texte(x0 + off[0] + 12, 362 + off[1], 'VLAN %d' % v, 16, VC[v], 700, 'la', a=c.p(1, 0, 0.5))
        a1 = c.p(1, 0.5, 0.6)
        routeur(P, *dec(RTP), 'Routeur', a=a1)
        P.ligne([dec((SWP[0] + 80, SWP[1])), dec((RTP[0] - 38, RTP[1]))], 'encre', 6, a=a1)
    if c.apres(2):
        bandeau(P, "Écran redessiné d'après Packet Tracer 8", c.p(2, 0.1, 0.5), 'orange')

def s_poser(P, c):
    sous = 'Switches' if not c.apres(0, 0.55) else 'End Devices'
    cat = 'Network Devices' if sous == 'Switches' else 'End Devices'
    sim_cat = 'Connections' if c.apres(1) else cat
    ecran(P, cat=sim_cat, sous='Connections' if c.apres(1) else sous,
          modele='Copper Straight-Through' if c.apres(1) else ('2960' if sous == 'Switches' else 'PC'))
    n_pc = 0 if not c.apres(0, 0.6) else min(4, 1 + int(c.lin(0, 0.6, 1.2) * 4))
    cables = 0 if not c.apres(1) else min(4, int(c.lin(1, 0.15, 3.2) * 4) + (1 if c.apres(1, 0.15) else 0))
    etat = 'orange' if not c.apres(2, 0.45) else 'vert'
    maquette(P, n_pc=max(n_pc, 4 if c.apres(1) else n_pc), cables=cables, etat_pc='vert', a=1.0)
    for k in range(cables):
        x, y = pied_switch(k)
        P.texte(x, SWP[1] - 36, 'Fa0/%d' % (k + 1), 13, 'gris', 700, 'mm')
        if etat == 'orange':
            P.cercle(x, y + 10, 6, fond='orange')
    if not c.apres(0, 0.5): deplace(P, c, 0, 0.0, 0.8, (640, 300), modele_xy(0))
    if c.apres(2):
        bulle(P, "Orange puis vert : le switch ouvre ses ports" if etat == 'orange' else "Les quatre liens sont prêts", c.p(2, 0, 0.5),
              'orange' if etat == 'orange' else 'vert', y=505)

def s_adresses(P, c):
    ecran(P, cat='End Devices', sous='End Devices')
    maquette(P)
    k = 0 if not c.apres(1) else 2
    ip_ = '192.168.10.10' if k == 0 else '192.168.20.10'
    a = c.p(0, 0.1, 0.5) if k == 0 else 1.0
    fx, fy = 560, 80
    fenetre(P, fx, fy, 520, 440, 'PC%d' % k, ONGLETS_PC, 'Desktop', a=a)
    i = 0 if k == 0 else 1
    q = c.lin(i, 0.2, 1.6)
    config_ip(P, fx, fy, tape(ip_, q), '255.255.255.0' if q >= 1 else '', '', a=a, focus=(1 if c.apres(2) else (0 if q < 1 else None)))
    if c.apres(0, 0.5) and not c.apres(1):
        P.texte(fx + 260, fy + 400, 'PC1 : 192.168.10.11 · VLAN 10', 18, 'bleu', 700, 'mm', a=c.p(0, 0.5, 0.5))
    if c.apres(1, 0.5):
        P.texte(fx + 260, fy + 400, 'PC3 : 192.168.20.11 · VLAN 20', 18, 'violet', 700, 'mm', a=c.p(1, 0.5, 0.5))
    if c.apres(2):
        P.texte(fx + 440, fy + 230, '← passerelle vide', 16, 'orange', 700, 'lm', a=c.p(2, 0.3, 0.5))

def lignes_vlans(c, jusqua):
    l = ['Would you like to enter the initial configuration dialog? [yes/no]: ' + ('no' if c.apres(0, 0.6) else '')]
    if jusqua >= 1:
        l += [saisie(c, 1, 0.0, 0.7, 'Switch>', 'enable')]
        if c.apres(1, 0.45): l += [saisie(c, 1, 0.45, 1.2, 'Switch#', 'configure terminal')]
    if jusqua >= 2:
        l += [saisie(c, 2, 0.0, 0.6, 'Switch(config)#', 'vlan 10')]
        if c.apres(2, 0.18): l += [saisie(c, 2, 0.18, 0.8, 'Switch(config-vlan)#', 'name COMPTA')]
        if c.apres(2, 0.4): l += [saisie(c, 2, 0.4, 0.6, 'Switch(config-vlan)#', 'vlan 20')]
        if c.apres(2, 0.6): l += [saisie(c, 2, 0.6, 0.9, 'Switch(config-vlan)#', 'name ETUDIANTS')]
        if c.apres(2, 0.85): l += [saisie(c, 2, 0.85, 0.4, 'Switch(config-vlan)#', 'exit')]
    return l

def s_vlans(P, c):
    ecran(P, cat='Network Devices', sous='Switches')
    maquette(P)
    cli(P, 'Switch0', lignes_vlans(c, 2 if c.apres(2) else (1 if c.apres(1) else 0)), a=c.p(0, 0.0, 0.5))

def lignes_ports(c):
    l = ['Switch(config)#vlan 10', 'Switch(config-vlan)#name COMPTA', 'Switch(config-vlan)#vlan 20',
         'Switch(config-vlan)#name ETUDIANTS', 'Switch(config-vlan)#exit']
    l += [saisie(c, 0, 0.0, 1.6, 'Switch(config)#', 'interface range FastEthernet0/1 - 2')]
    if c.apres(1):
        l += [saisie(c, 1, 0.0, 1.0, 'Switch(config-if-range)#', 'switchport mode access')]
        if c.apres(1, 0.45): l += [saisie(c, 1, 0.45, 1.0, 'Switch(config-if-range)#', 'switchport access vlan 10')]
    if c.apres(2):
        l += [saisie(c, 2, 0.0, 1.4, 'Switch(config-if-range)#', 'interface range FastEthernet0/3 - 4')]
        if c.apres(2, 0.35): l += [saisie(c, 2, 0.35, 0.9, 'Switch(config-if-range)#', 'switchport mode access')]
        if c.apres(2, 0.65): l += [saisie(c, 2, 0.65, 0.9, 'Switch(config-if-range)#', 'switchport access vlan 20')]
    return l

def s_ports(P, c):
    ecran(P, cat='Network Devices', sous='Switches')
    maquette(P)
    cli(P, 'Switch0', lignes_ports(c))

def s_verifier(P, c):
    ecran(P, cat='Network Devices', sous='Switches')
    maquette(P)
    l = ['Switch(config-if-range)#' + tape('end', c.lin(0, 0.0, 0.4))]
    if c.apres(0, 0.3):
        l += [saisie(c, 0, 0.3, 0.9, 'Switch#', 'show vlan brief')]
    if c.apres(0, 0.7):
        l += ['', 'VLAN Name                             Status    Ports',
              '---- -------------------------------- --------- -------------------------------',
              '1    default                          active    Fa0/5, Fa0/6, Fa0/7, Fa0/8 …',
              '                                                Gig0/1, Gig0/2',
              '10   COMPTA                           active    Fa0/1, Fa0/2',
              '20   ETUDIANTS                        active    Fa0/3, Fa0/4']
    cli(P, 'Switch0', l)
    if c.apres(1):
        for k, (col, y) in enumerate([('bleu', 166 + 38 + 22 * 7), ('violet', 166 + 38 + 22 * 8)]):
            # pas de fondu : sur le fond sombre du terminal, un cadre à moitié transparent paraîtrait blanc
            if c.apres(1, 0.1 + 0.25 * k): P.rect(140, y - 12, 1000, 24, bord=col, r=3, ep=2.5)

def s_tests(P, c):
    ecran(P, cat='End Devices', sous='End Devices')
    maquette(P, couleurs=True, zones=True)
    l = ['C:\\>' + tape('ping 192.168.10.11', c.lin(0, 0.05, 1.2))]
    if c.apres(0, 0.45):
        l += ['Reply from 192.168.10.11: bytes=32 time<1ms TTL=128'] * (1 + int(c.lin(0, 0.45, 1.0) * 2))
    if c.apres(1):
        l += ['C:\\>' + tape('ping 192.168.20.10', c.lin(1, 0.05, 1.2))]
        if c.apres(1, 0.5): l += ['Request timed out.'] * (1 + int(c.lin(1, 0.5, 1.2) * 2))
    invite(P, 800, 110, 470, 230, l, 'PC0 · Command Prompt', a=c.p(0, 0, 0.5))
    if c.apres(0, 0.6) and not c.apres(1):
        bulle(P, "Même VLAN : ça répond", c.p(0, 0.6, 0.4), 'vert', y=505)
    if c.apres(2):
        bulle(P, "Autre VLAN, autre réseau, pas de routeur : rien ne passe", c.p(2, 0, 0.5), 'violet', y=505)

def s_routeur(P, c):
    ecran(P, cat='Network Devices', sous='Routers', modele='2911' if c.apres(0, 0.2) else None)
    trunk = c.apres(1, 0.85)
    maquette(P, couleurs=True, routeur_=c.apres(0, 0.25), lien_r=('vert', 'rouge') if c.apres(0, 0.55) else None)
    if c.apres(0, 0.55) and not c.apres(1):
        bulle(P, "Switch0 Gig0/1  →  Router0 Gig0/0", c.p(0, 0.55, 0.4), 'encre', y=505)
    if c.apres(1):
        l = ['Switch#configure terminal', saisie(c, 1, 0.1, 1.4, 'Switch(config)#', 'interface GigabitEthernet0/1')]
        if c.apres(1, 0.45): l += [saisie(c, 1, 0.45, 1.0, 'Switch(config-if)#', 'switchport mode trunk')]
        invite(P, 120, 300, 640, 150, l, 'Switch0 · CLI', a=c.p(1, 0, 0.4))
    if trunk:
        P.texte(590, 178, 'trunk', 18, 'encre', 700, 'mm', a=c.p(1, 0.85, 0.4))

def lignes_routeur(c):
    l = ['Router>enable', 'Router#configure terminal']
    l += [saisie(c, 0, 0.3, 1.4, 'Router(config)#', 'interface GigabitEthernet0/0')]
    if c.apres(0, 0.7): l += [saisie(c, 0, 0.7, 0.7, 'Router(config-if)#', 'no shutdown')]
    if c.apres(1):
        l += [saisie(c, 1, 0.0, 1.4, 'Router(config-if)#', 'interface GigabitEthernet0/0.10')]
        if c.apres(1, 0.3): l += [saisie(c, 1, 0.3, 1.1, 'Router(config-subif)#', 'encapsulation dot1Q 10')]
        if c.apres(1, 0.6): l += [saisie(c, 1, 0.6, 1.6, 'Router(config-subif)#', 'ip address 192.168.10.1 255.255.255.0')]
    if c.apres(2):
        l += [saisie(c, 2, 0.0, 1.4, 'Router(config-subif)#', 'interface GigabitEthernet0/0.20')]
        if c.apres(2, 0.3): l += [saisie(c, 2, 0.3, 1.1, 'Router(config-subif)#', 'encapsulation dot1Q 20')]
        if c.apres(2, 0.6): l += [saisie(c, 2, 0.6, 1.6, 'Router(config-subif)#', 'ip address 192.168.20.1 255.255.255.0')]
    return l

def s_sous_interfaces(P, c):
    ecran(P, cat='Network Devices', sous='Routers')
    maquette(P, couleurs=True, routeur_=True, lien_r=('vert', 'vert' if c.apres(0, 0.8) else 'rouge'))
    cli(P, 'Router0', lignes_routeur(c), a=c.p(0, 0, 0.4))

def s_passerelles(P, c):
    ecran(P, cat='End Devices', sous='End Devices')
    maquette(P, couleurs=True, zones=True, routeur_=True, lien_r=('vert', 'vert'))
    fx, fy = 820, 80
    fenetre(P, fx - 260, fy, 520, 440, 'PC0', ONGLETS_PC, 'Desktop', a=c.p(0, 0, 0.4))
    config_ip(P, fx - 260, fy, '192.168.10.10', '255.255.255.0', tape('192.168.10.1', c.lin(0, 0.15, 1.4)), a=c.p(0, 0, 0.4), focus=2)
    if c.apres(0, 0.55):
        for k in range(4):
            x, y = PCP[k]
            P.texte(x, y + 88, 'passerelle .%d.1' % VL[k], 14, VC[VL[k]], 700, 'mm', a=c.p(0, 0.55 + 0.08 * k, 0.4))

def s_ping(P, c):
    sim = c.apres(1, 0.3)
    lig = [('0.000', '--', 'PC0', 'ICMP', 'ICMP'), ('0.001', 'PC0', 'Switch0', 'ICMP', 'ICMP'), ('0.002', 'Switch0', 'Router0', 'ICMP', 'ICMP'),
           ('0.003', 'Router0', 'Switch0', 'ICMP', 'ICMP'), ('0.004', 'Switch0', 'PC2', 'ICMP', 'ICMP')]
    n = 0 if not c.apres(2) else (3 if not c.apres(3) else 4)
    ecran(P, sim=sim, sim_panel={'filtres': 'arp', 'cf': c.apres(2), 'lignes': lig[:n], 'surligne': n - 1 if n else None} if sim else False)
    maquette(P, couleurs=True, routeur_=True, lien_r=('vert', 'vert'))
    if not c.apres(1):
        l = ['C:\\>' + tape('ping 192.168.20.10', c.lin(0, 0.05, 1.2))]
        if c.apres(0, 0.5): l += ['Reply from 192.168.20.10: bytes=32 time<1ms TTL=127'] * (1 + int(c.lin(0, 0.5, 1.0) * 2))
        invite(P, 60, 520 - 200, 620, 150, l, 'PC0 · Command Prompt', a=c.p(0, 0, 0.4))
        if c.apres(0, 0.6): bulle(P, "Cette fois, ça répond", c.p(0, 0.6, 0.4), 'vert', y=90)
    elif not c.apres(2):
        deplace(P, c, 1, 0.0, 0.5, (600, 300), SIM_XY)
    else:
        v = 10 if not c.apres(3) else 20
        x1, x2 = SWP[0] + 80, RTP[0] - 38
        q = c.lin(2 if v == 10 else 3, 0.05, 1.4)
        x = x1 + (x2 - x1) * (q if v == 10 else 1 - q)
        P.rect(x - 14, 160, 28, 20, fond='blanc', bord=VC[v], r=2, ep=2.5)
        P.ligne([(x - 14, 160), (x, 170), (x + 14, 160)], VC[v], 2)
        a = c.p(2 if v == 10 else 3, 0.35, 0.4)
        fenetre(P, 60, 250, 780, 290, 'PDU Information at Device: %s' % ('Router0' if v == 10 else 'Switch0'),
                ['OSI Model', 'Inbound PDU Details', 'Outbound PDU Details'], 'OSI Model', a=a, lo=170)
        P.texte(80, 340, 'In Layers', 15, 'encre', 700, 'lm', a=a)
        P.rect(80, 356, 740, 32, fond='blanc', bord='ligne', r=2, ep=1.5, a=a)
        P.texte(92, 372, 'Layer 3: IP Header Src. IP: 192.168.10.10, Dest. IP: 192.168.20.10  ICMP Message Type: 8', 14, 'encre', 400, 'lm', a=a)
        P.rect(80, 394, 740, 32, fond='blanc', bord=VC[v], r=2, ep=2.5, a=a)
        P.texte(92, 410, 'Layer 2: en-tête 802.1Q (Dot1q)   ·   VLAN %d' % v, 15, VC[v], 700, 'lm', a=a)
        P.rect(80, 432, 740, 28, fond=(255, 250, 200), bord='ligne', r=2, ep=1.5, a=a)
        P.texte(92, 446, 'Layer 1: Port %s' % ('GigabitEthernet0/0' if v == 10 else 'GigabitEthernet0/1'), 14, 'encre', 400, 'lm', a=a)
        bulle(P, "Vers le routeur : VLAN 10" if v == 10 else "Après le routeur, même câble : VLAN 20", c.p(2 if v == 10 else 3, 0.6, 0.4), VC[v], y=500)

def s_erreurs(P, c):
    titre(P, "Les erreurs fréquentes")
    cartes = [(0, 'Rien ne passe entre VLAN', 'vérifie le trunk, puis la passerelle', 'violet'),
              (1, 'Un seul VLAN passe', 'le numéro après encapsulation dot1Q', 'orange'),
              (2, 'Sous-interfaces muettes', 'no shutdown sur Gig0/0', 'rouge')]
    for k, (i, t1, t2, col) in enumerate(cartes):
        if c.apres(i):
            a = c.p(i, 0, 0.5)
            x, y = 90 + (k % 2) * 560, 150 + (k // 2) * 220
            P.rect(x, y, 520, 180, fond='blanc', bord=col, r=12, ep=3, a=a)
            P.texte(x + 260, y + 66, t1, 26, col, 700, 'mm', a=a)
            P.texte(x + 260, y + 118, t2, 22, 'encre', 600, 'mm', a=a)

DESSINS = [s_intro, s_poser, s_adresses, s_vlans, s_ports, s_verifier, s_tests, s_routeur, s_sous_interfaces,
           s_passerelles, s_ping, s_erreurs]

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
