# -*- coding: utf-8 -*-
"""Vidéo de l'étape « Le switch et ses ports » (partie Les bases).

La voix est enregistrée à part, un fichier par scène (VOIX_DIR/01.mp3 … 11.mp3, toute extension) ; le texte de chaque
scène est dans b2_texte.py, le même que le document « Étape 2 · texte de la voix off ». Une scène sans enregistrement est lue par la voix de synthèse
(aperçu seulement) ; VOIX_REQUISE=1 l'interdit pour la vidéo finale.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moteur import *

VOIX = os.environ.get('VOIX_DIR', os.path.join(ICI, 'voix-b2'))

# ── la maquette commune : un switch, quatre PC ────────────────────────────────
SW = (640, 300)
PCS = {1: (230, 190), 2: (230, 430), 3: (1050, 190), 4: (1050, 430)}
PORTS = {1: (SW[0] - 80, SW[1] - 8), 2: (SW[0] - 80, SW[1] + 8), 3: (SW[0] + 80, SW[1] - 8), 4: (SW[0] + 80, SW[1] + 8)}

def bout(k):
    """Où le câble du PC k touche le PC."""
    x, y = PCS[k]
    return (x + 52 if x < SW[0] else x - 52, y)

def chemin(k1, k2):
    return [bout(k1), PORTS[k1], PORTS[k2], bout(k2)] if k2 else [bout(k1), PORTS[k1]]

def maquette(P, hl=None, noms=None, barre=(), a=1.0):
    hl = hl or {}
    noms = noms or {}
    for k, (x, y) in PCS.items():
        coul = 'gris' if k in barre else 'gris'
        P.ligne([bout(k), PORTS[k]], coul, 3, a=a)
        px, py = PORTS[k]
        bx, by = bout(k)
        P.cercle(px + (bx - px) * 0.18, py + (by - py) * 0.18, 13, fond='blanc', bord='encre', ep=2, a=a)
        P.texte(px + (bx - px) * 0.18, py + (by - py) * 0.18, str(k), 16, 'encre', 700, 'mm', a=a)
        pc(P, x, y, noms.get(k, 'PC%d' % k), hl=hl.get(k), a=a)
        if k in barre:
            P.ligne([(x - 30, y - 30), (x + 30, y + 10)], 'rouge', 5, a=a)
            P.ligne([(x + 30, y - 30), (x - 30, y + 10)], 'rouge', 5, a=a)
    switch(P, *SW, 'Switch', a=a)

def table_mac(P, lignes, x=440, y=470, w=400, a=1.0, plein=None):
    if a <= 0: return
    h = 46 + 30 * max(1, len(lignes))
    P.rect(x, y, w, h, fond='terminal', r=8, ep=0, a=a)
    P.texte(x + 16, y + 12, 'Table MAC du switch', 17, 'jaune', 700, 'la', mono=True, a=a)
    if plein is not None:
        P.rect(x + w - 150, y + 14, 130, 14, bord='term_txt', r=3, ep=1, a=a)
        P.rect(x + w - 150, y + 14, 130 * plein, 14, fond='rouge' if plein > 0.9 else 'jaune', r=3, ep=0, a=a)
    if not lignes:
        P.texte(x + 16, y + 44, '(vide)', 17, 'term_txt', mono=True, a=a)
    for k, (l, al) in enumerate(lignes):
        P.texte(x + 16, y + 44 + 30 * k, l, 17, 'term_txt', mono=True, a=a * al)

def voyage(P, c, i, a0, pts, lignes, coul, d=1.6, jusqu_a=None):
    q = c.lin(i, a0, d)
    garde = jusqu_a is not None and (jusqu_a >= len(c.ph) or not c.apres(jusqu_a))
    if 0 < q < 1 or (q >= 1 and garde):
        x, y = sur_chemin(pts, min(q, 1))
        enveloppe(P, x, y - 34, lignes, coul)
    return q

def carte(P, x, y, w, h, t1, t2, coul, a=1.0, t3=None):
    if a <= 0: return
    P.rect(x, y, w, h, fond='blanc', bord=coul, r=12, ep=3, a=a)
    P.texte(x + w / 2, y + 40, t1, 26, coul, 700, 'mm', a=a)
    P.texte(x + w / 2, y + 84, t2, 20, 'encre', 600, 'mm', a=a)
    if t3: P.texte(x + w / 2, y + 116, t3, 18, 'gris', 400, 'mm', a=a)

# ── scènes ───────────────────────────────────────────────────────────────────
def s_intro(P, c):
    titre(P, "Le switch et ses ports", "Les bases, étape 2")
    maquette(P, a=c.p(0, 0, 0.8))
    if c.apres(1):
        voyage(P, c, 1, 0.45, chemin(1, 3), ['trame', 'PC1 → PC3'], 'bleu', 2.6)
    if c.apres(2):
        a = c.p(2, 0.3, 0.6)
        table_mac(P, [('PC1 → port 1', 1.0), ('PC3 → port 3', 1.0)], a=a)
    if c.apres(3):
        a = c.p(3, 0.35, 0.6)
        x, y = PORTS[1]
        P.cercle(x - 12, y - 8, 30, bord='rouge', ep=4, a=a)
        bandeau(P, "Le port : le premier point de contrôle", a, 'rouge')

def petite_scene(P, cx, nom, a, hl_tout=False):
    pts = {'A': (cx - 170, 250), 'B': (cx + 170, 250), 'C': (cx, 470)}
    centre = (cx, 330)
    for k, (x, y) in pts.items():
        P.ligne([(x, y), centre], 'gris', 3, a=a)
    for k, (x, y) in pts.items():
        pc(P, x, y, 'PC ' + k, a=a)
    if nom == 'Hub':
        P.rect(cx - 60, 310, 120, 40, fond='blanc', bord='encre', r=6, ep=2, a=a)
        P.texte(cx, 330, 'HUB', 20, 'encre', 700, 'mm', a=a)
    else:
        switch(P, cx, 330, 'Switch', a=a)
    return pts, centre

def s_hub(P, c):
    titre(P, "Le hub et le switch")
    a = c.p(0, 0, 0.6)
    pts, ctr = petite_scene(P, 320, 'Hub', a)
    if c.apres(1):
        q = c.lin(1, 0.2, 1.4)
        if q < 1:
            x, y = sur_chemin([pts['A'], ctr], q); enveloppe(P, x, y - 30, ['A → B'], 'rouge')
        else:
            q2 = c.lin(1, 0.2, 3.0)
            for d in ('B', 'C'):
                x, y = sur_chemin([ctr, pts[d]], min(1, (q2 - 0.47) / 0.53))
                if not c.apres(3): enveloppe(P, x, y - 30, ['A → B'], 'rouge')
    if c.apres(2):
        P.texte(320, 600, 'tout le monde voit tout', 22, 'rouge', 700, 'mm', a=c.p(2, 0, 0.6))
    if c.apres(3):
        a2 = c.p(3, 0, 0.6)
        pts2, ctr2 = petite_scene(P, 960, 'Switch', a2)
        if c.apres(4):
            voyage(P, c, 4, 0.1, [pts2['A'], ctr2, pts2['B']], ['A → B'], 'vert', 2.4, jusqu_a=5)
        if c.apres(4, 0.6):
            P.texte(960, 600, 'seulement le destinataire', 22, 'vert', 700, 'mm', a=c.p(4, 0.6, 0.6))
    P.ligne([(640, 130), (640, 610)], 'ligne', 2, a=a, pointille=8)
    if c.apres(5):
        bandeau(P, "Le hub crie dans la salle, le switch fait l'huissier", c.p(5, 0.2, 0.6))

def s_table(P, c):
    titre(P, "La table des adresses MAC")
    a = c.p(0, 0, 0.6)
    switch(P, 640, 190, 'Switch', a=a)
    x, y, w = 340, 260, 600
    P.rect(x, y, w, 210, fond='blanc', bord='encre', r=10, ep=2, a=a)
    P.texte(x + 150, y + 26, 'Adresse MAC', 20, 'gris', 700, 'mm', a=a)
    P.texte(x + 450, y + 26, 'Port', 20, 'gris', 700, 'mm', a=a)
    P.ligne([(x + 20, y + 48), (x + w - 20, y + 48)], 'ligne', 2, a=a)
    if c.apres(1) and not c.apres(2):
        a1 = c.p(1, 0.2, 0.5)
        P.texte(x + 150, y + 85, 'aa:bb:cc:00:00:01', 20, 'encre', 400, 'mm', mono=True, a=a1)
        P.texte(x + 450, y + 85, '1', 22, 'encre', 700, 'mm', a=a1)
    if c.apres(2):
        P.texte(x + w / 2, y + 120, '(vide au démarrage)', 22, 'gris', 400, 'mm', a=c.p(2, 0, 0.5))
    if c.apres(4):
        carte(P, 120, 490, 480, 130, 'Il apprend', 'avec la MAC source', 'vert', c.p(4, 0, 0.6), "de chaque trame qui entre")
    if c.apres(5):
        carte(P, 680, 490, 480, 130, 'Il décide', 'avec la MAC destination', 'bleu', c.p(5, 0, 0.6), "en lisant sa table")

def s_apprend(P, c):
    titre(P, "Le switch apprend")
    hl = {1: 'bleu', 3: 'bleu'} if c.apres(1) else {}
    maquette(P, hl=hl)
    lignes = []
    if c.apres(3): lignes.append(('PC1 → port 1', c.p(3, 0.2, 0.5)))
    table_mac(P, lignes)
    if c.apres(2):
        voyage(P, c, 2, 0.0, chemin(1, None), ['dest : PC3', 'source : PC1'], 'bleu', 2.0, jusqu_a=5)
    if c.apres(4) and not c.apres(5):
        P.texte(640, 410, 'PC3 ?  inconnu', 24, 'rouge', 700, 'mm', a=c.p(4, 0.4, 0.5))
    if c.apres(5):
        for k in (2, 3, 4):
            voyage(P, c, 5, 0.0, [PORTS[1], PORTS[k], bout(k)], ['dest : PC3'], 'rouge', 2.0, jusqu_a=99)
        bandeau(P, "Destination inconnue : il inonde", c.p(5, 0.3, 0.6), 'rouge')

def s_reponse(P, c):
    titre(P, "La réponse")
    maquette(P, hl={3: 'vert', 1: 'vert'} if c.apres(1) else {}, barre=(2, 4) if c.apres(0, 0.3) and not c.apres(1) else ())
    lignes = [('PC1 → port 1', 1.0)]
    if c.apres(2): lignes.append(('PC3 → port 3', c.p(2, 0.4, 0.5)))
    table_mac(P, lignes)
    if c.apres(1):
        voyage(P, c, 1, 0.3, chemin(3, None), ['dest : PC1', 'source : PC3'], 'vert', 1.8, jusqu_a=4)
    if c.apres(3) and not c.apres(4):
        P.texte(640, 410, 'PC1 ?  port 1', 24, 'vert', 700, 'mm', a=c.p(3, 0.2, 0.5))
    if c.apres(4):
        voyage(P, c, 4, 0.1, [PORTS[3], PORTS[1], bout(1)], ['dest : PC1'], 'vert', 2.0, jusqu_a=5)
    if c.apres(5):
        q = c.lin(5, 0.0, 6.0)
        for off in (0.0, 0.5):
            qq = (q * 2 + off) % 1.0
            x, y = sur_chemin(chemin(1, 3), qq); enveloppe(P, x, y - 34, ['PC1 → PC3'], 'bleu')
        bandeau(P, "Ensuite, plus d'inondation entre PC1 et PC3", c.p(5, 0.2, 0.6), 'vert')

def s_decisions(P, c):
    titre(P, "Les quatre décisions")
    cartes = [(1, 'Connue', 'un seul port', 'le transfert', 'vert'),
              (2, 'Inconnue', 'tous les autres ports', "l'inondation", 'rouge'),
              (3, 'Diffusion', 'tous les autres ports', 'FF:FF:FF:FF:FF:FF', 'orange'),
              (4, "Port d'arrivée", 'la trame est jetée', 'le filtrage', 'violet')]
    P.texte(640, 120, 'Où est la destination ?', 24, 'gris', 600, 'mm', a=c.p(0, 0, 0.6))
    for k, (i, t1, t2, t3, col) in enumerate(cartes):
        if c.apres(i):
            carte(P, 70 + k * 290, 170, 270, 150, t1, t2, col, c.p(i, 0, 0.5), t3)
    if c.apres(5):
        a = c.p(5, 0.1, 0.6)
        P.rect(390, 400, 500, 120, fond='fond_bleu', bord='bleu', r=12, ep=2, a=a)
        P.texte(640, 440, '300 s', 44, 'bleu', 700, 'mm', a=a)
        P.texte(640, 492, "sans trafic, l'entrée s'efface (Cisco)", 20, 'encre', 400, 'mm', a=a)

def s_domaines(P, c):
    titre(P, "Collision et diffusion")
    maquette(P, a=1.0)
    if c.apres(1):
        a = c.p(1, 0, 0.6)
        for k in PCS:
            (x1, y1), (x2, y2) = bout(k), PORTS[k]
            mx, my = (PCS[k][0] + x2) / 2, (PCS[k][1] + y2) / 2
            P.d.ellipse([(mx - 175) * S, (my - 62) * S, (mx + 175) * S, (my + 62) * S], outline=P._c('orange', a), width=3 * S)
        P.texte(640, 120, 'un domaine de collision par port', 22, 'orange', 700, 'mm', a=a)
    if c.apres(2):
        a = c.p(2, 0, 0.6)
        P.d.rounded_rectangle([90 * S, 140 * S, 1190 * S, 540 * S], radius=30 * S, outline=P._c('violet', a), width=4 * S)
        P.texte(640, 560, 'un seul domaine de diffusion', 22, 'violet', 700, 'mm', a=a)
    if c.apres(3):
        a = c.p(3, 0, 0.6)
        P.rect(390, 580, 500, 50, fond='blanc', bord='encre', r=10, ep=2, a=a)
        P.texte(640, 605, '24 ports = 24 collisions, 1 diffusion', 22, 'encre', 700, 'mm', a=a)
    if c.apres(4):
        bandeau(P, "Pour couper la diffusion : un routeur ou des VLAN", c.p(4, 0.1, 0.6), 'violet')

def s_ports(P, c):
    titre(P, "Port d'accès et port trunk")
    a = c.p(0, 0, 0.6)
    S1, S2 = (430, 300), (850, 300)
    pcs = [((170, 180), 'vert', 'VLAN 10', S1), ((170, 430), 'orange', 'VLAN 20', S1),
           ((1110, 180), 'vert', 'VLAN 10', S2), ((1110, 430), 'orange', 'VLAN 20', S2)]
    for (x, y), col, v, s in pcs:
        sx = s[0] - 80 if x < s[0] else s[0] + 80
        hl = c.apres(1) and not c.apres(2)
        P.ligne([(x + (52 if x < s[0] else -52), y), (sx, s[1])], col, 5 if hl else 3, a=a)
        pc(P, x, y, v, hl=col, a=a)
    ep = 12 if c.apres(2) else 4
    P.ligne([(S1[0] + 80, S1[1]), (S2[0] - 80, S2[1])], 'bleu', ep, a=a)
    switch(P, *S1, 'Switch A', a=a); switch(P, *S2, 'Switch B', a=a)
    if c.apres(1):
        P.texte(300, 560, 'accès : un seul VLAN', 22, 'vert', 700, 'mm', a=c.p(1, 0, 0.5))
    if c.apres(2):
        P.texte(640, 380, 'trunk : plusieurs VLAN', 22, 'bleu', 700, 'mm', a=c.p(2, 0, 0.5))
    if c.apres(3):
        q = c.lin(3, 0.1, 3.0)
        x, y = sur_chemin([(S1[0] + 80, S1[1]), (S2[0] - 80, S2[1])], (q * 1.5) % 1.0)
        enveloppe(P, x, y - 46, ['802.1Q : VLAN 10', '4 octets ajoutés'], 'vert')
    if c.apres(4):
        bandeau(P, "L'étiquette 802.1Q dit à quel VLAN appartient la trame", c.p(4, 0, 0.6))

def s_attaque(P, c):
    titre(P, "L'inondation de la table MAC")
    maquette(P, hl={4: 'rouge'}, noms={4: 'Attaquant'})
    plein = 0.25 if not c.apres(2) else min(1.0, 0.25 + 0.75 * c.lin(2, 0.2, 4.0))
    lignes = [('PC1 → port 1', 1.0), ('PC3 → port 3', 1.0)]
    if c.apres(2):
        lignes = [('?? 3e:91:… → port 4', 1.0), ('?? a7:02:… → port 4', 1.0), ('?? 5c:e8:… → port 4', 1.0)]
    table_mac(P, lignes, a=c.p(1, 0, 0.5) if c.apres(1) else 0.0, plein=plein)
    if c.apres(2) and not c.apres(4):
        q = c.lin(2, 0.0, 9.0)
        for off in (0.0, 0.25, 0.5, 0.75):
            qq = (q * 6 + off) % 1.0
            x, y = sur_chemin(chemin(4, None), qq); enveloppe(P, x, y - 30, ['fausse MAC'], 'rouge')
    if c.apres(3):
        bandeau(P, "Table pleine : le switch inonde tout", c.p(3, 0.3, 0.6), 'rouge')
    if c.apres(4):
        voyage(P, c, 4, 0.1, chemin(1, 3), ['PC1 → PC3'], 'bleu', 2.6, jusqu_a=99)
        voyage(P, c, 4, 0.1, chemin(1, 4), ['copie pour l\'attaquant'], 'rouge', 2.6, jusqu_a=99)

def s_port_security(P, c):
    titre(P, "La sécurité de port")
    lignes = [('interface FastEthernet0/1', 'jaune'), (' switchport mode access', None), (' switchport port-security', None)]
    if c.apres(1): lignes.append((' switchport port-security maximum 1', 'jaune'))
    if c.apres(3): lignes.append((' switchport port-security violation …', None))
    terminal(P, 60, 130, 600, lignes, a=c.p(0, 0, 0.6), taille=18)
    if c.apres(2):
        a = c.p(2, 0, 0.5)
        pc(P, 900, 200, 'PC autorisé', hl='vert', a=a)
        pc(P, 1130, 200, 'Intrus', hl='rouge', a=c.p(2, 0.4, 0.5))
    modes = [(3, 'protect', 'jette les trames en trop', 'orange'),
             (4, 'restrict', 'jette et note dans le journal', 'violet'),
             (5, 'shutdown', 'coupe le port (par défaut)', 'rouge')]
    for k, (i, t1, t2, col) in enumerate(modes):
        if c.apres(i):
            actif = not c.apres(i + 1) if i < 5 else True
            P.rect(60 + k * 400, 430, 370, 120, fond='fond_rouge' if (actif and col == 'rouge') else 'blanc',
                   bord=col, r=12, ep=4 if actif else 2, a=c.p(i, 0, 0.5))
            P.texte(245 + k * 400, 470, t1, 28, col, 700, 'mm', mono=True, a=c.p(i, 0, 0.5))
            P.texte(245 + k * 400, 515, t2, 19, 'encre', 600, 'mm', a=c.p(i, 0, 0.5))

def s_bilan(P, c):
    titre(P, "À retenir")
    points = [(1, 'Il apprend avec la source, décide avec la destination', 'bleu'),
              (2, 'Il coupe les collisions, pas la diffusion', 'violet'),
              (3, "Le port : le premier endroit où l'on peut dire non", 'rouge'),
              (4, 'Sécurité de port : une adresse MAC, falsifiable', 'orange'),
              (5, 'NAC et 802.1X : une vraie authentification', 'vert')]
    for k, (i, s, col) in enumerate(points):
        if c.apres(i):
            a = c.p(i, 0, 0.5)
            P.cercle(120, 160 + k * 80, 12, fond=col, a=a)
            P.texte(150, 160 + k * 80, s, 26, 'encre', 600, 'lm', a=a)
    if c.apres(6):
        bandeau(P, "Prochaine étape : les VLAN", c.p(6, 0, 0.6))

# ── texte : celui du document de voix off ────────────────────────────────────
from b2_texte import SCENES as TEXTE

DESSINS = [s_intro, s_hub, s_table, s_apprend, s_reponse, s_decisions, s_domaines, s_ports, s_attaque,
           s_port_security, s_bilan]
import glob
def trouver(num):
    f = sorted(x for x in glob.glob(os.path.join(VOIX, num + '.*')) if not x.endswith('.json'))
    return f[0] if f else os.path.join(VOIX, num + '.mp3')

SCENES = [dict(dessin=d, phrases=ph, audio=trouver(cle[:2]), **({'fin': 2.0} if d is s_bilan else {}))
          for d, (cle, _, ph) in zip(DESSINS, TEXTE)]

PRONONCE = [(r'\bMAC\b', 'mac'), (r'\bNAC\b', 'nac'), (r'\bVLAN\b', 'vé lane'), (r'\bPC(\d)', r'pé cé \1'),
            (r'\b1\b', 'un'), (r'\b2\b', 'deux'), (r'\b3\b', 'trois'), (r'\b4\b', 'quatre'), (r'\bF\b', 'èf')]

if __name__ == '__main__':
    sortie = sys.argv[1]
    apercu = sys.argv[2] if len(sys.argv) > 2 else None
    t = produire(SCENES, sortie, os.environ.get('KOKORO_DIR', '/home/claude/kokoro'), PRONONCE, apercu=apercu)
    print('durée %d min %02d' % (int(t) // 60, int(t) % 60))
