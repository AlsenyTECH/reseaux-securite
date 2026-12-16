# -*- coding: utf-8 -*-
"""Texte de la vidéo « Le TP de l'étape 1 dans Packet Tracer » : (numéro-nom, titre, phrases) par scène.

Les phrases sont écrites comme elles s'affichent (sous-titres) ; dire_tp() donne la forme à faire lire par la voix."""
import re
from dire import REMPLACEMENTS, nombre

SCENES = [
("01-intro", "Le TP en vidéo", [
"Dans cette vidéo, on fait ensemble le TP de l'étape Couches 2 et 3, dans Cisco Packet Tracer, clic par clic.",
"D'abord deux PC et un switch, sur le même réseau. Ensuite un routeur, un deuxième switch et un serveur, sur un autre réseau.",
"L'écran que tu vois est redessiné, il ressemble à Packet Tracer sans en être une copie. Selon ta version, un libellé peut changer un peu.",
]),
("02-ecran", "L'écran de Packet Tracer", [
"Au centre, l'espace de travail : c'est là que tu poses les appareils.",
"En bas à gauche, la boîte des appareils. La rangée du haut donne les familles, la rangée du dessous les sous-familles, et la case de droite les modèles.",
"En bas à droite, deux onglets : Realtime, le temps réel, et Simulation, où l'on voit passer chaque trame.",
]),
("03-switch", "Poser le switch", [
"Commence par le switch. Dans la boîte des appareils, clique sur Network Devices, puis sur Switches.",
"Dans la case des modèles, prends le 2960, et pose-le dans l'espace de travail.",
"Packet Tracer lui donne un nom, comme Switch0. Le numéro dépend de ce que tu as déjà posé : chez toi, ce peut être Switch1.",
]),
("04-pc", "Poser les deux PC", [
"Maintenant les PC. Clique sur End Devices, puis encore sur End Devices dans la rangée du dessous.",
"Prends le PC, et pose-le à gauche du switch. Fais la même chose une deuxième fois.",
"Tu as PC0 et PC1. Pour l'instant, rien n'est branché.",
]),
("05-cables", "Brancher les câbles", [
"Pour les câbles, clique sur Connections, l'icône en forme d'éclair.",
"Choisis le câble droit, Copper Straight-Through, le trait noir plein.",
"Clique sur PC0 : une petite liste s'ouvre. Choisis FastEthernet0.",
"Puis clique sur le switch, et choisis FastEthernet0/1.",
"Fais pareil pour PC1, sur le port FastEthernet0/2 du switch.",
"Regarde les petits triangles sur le câble. Côté switch, ils sont d'abord orange : le switch vérifie le port. Après une trentaine de secondes, ils passent au vert.",
]),
("06-ip", "Donner les adresses IP", [
"Clique sur PC0. Une fenêtre s'ouvre : va dans l'onglet Desktop, puis IP Configuration.",
"Laisse Static coché. Dans le champ de l'adresse, tape 192.168.1.10.",
"Clique dans le champ du masque : 255.255.255.0 s'écrit tout seul. Ferme la fenêtre.",
"Fais la même chose sur PC1, avec l'adresse 192.168.1.20.",
]),
("07-simulation", "Passer en mode Simulation", [
"Avant d'envoyer quoi que ce soit, passe en mode Simulation, avec le bouton en bas à droite.",
"Le panneau de simulation s'ouvre à droite. Sous Event List Filters, clique sur Show All/None pour tout masquer.",
"Puis clique sur Edit Filters, et dans l'onglet IPv4, coche seulement ARP et ICMP. Tu ne verras que ces deux protocoles.",
]),
("08-ping", "Lancer le ping", [
"Clique sur PC0, onglet Desktop, puis Command Prompt.",
"Tape ping 192.168.1.20, et appuie sur Entrée.",
"Rien ne part encore : en mode Simulation, c'est toi qui fais avancer le temps.",
"Dans les Play Controls, clique sur le troisième bouton, la flèche contre une barre : il avance d'un pas. Une enveloppe apparaît sur PC0 : c'est la question ARP.",
]),
("09-arp", "Regarder la question ARP", [
"Clique encore sur ce bouton d'avance. L'enveloppe arrive au switch, qui la copie vers PC1.",
"Clique sur l'enveloppe pour l'ouvrir. La fenêtre PDU Information s'affiche.",
"Dès l'onglet OSI Model, la couche 2 montre la destination FFFF.FFFF.FFFF : c'est la diffusion. L'onglet Inbound PDU Details en donne le détail.",
"Continue avec le bouton d'avance. PC1 répond directement à PC0, puis le ping ICMP part, et revient.",
]),
("10-arp-a", "Vérifier la table ARP", [
"Repasse en mode Realtime, avec l'onglet en bas à droite.",
"Dans le Command Prompt de PC0, tape arp -a.",
"Tu dois voir l'adresse 192.168.1.20, avec une adresse MAC. Compare-la avec celle de PC1, dans son onglet Config, sur l'interface FastEthernet0 : c'est la même.",
"La partie A est finie. Passons à la partie B : un autre réseau.",
]),
("11-routeur", "Ajouter le routeur et le serveur", [
"Dans Network Devices, ouvre Routers, et pose un 2911 à droite du switch.",
"Pose un deuxième switch 2960 à droite du routeur, puis un serveur, dans End Devices, à droite de ce switch.",
"Avec le câble droit : le premier switch, port FastEthernet0/3, vers le routeur, port GigabitEthernet0/0.",
"Puis le routeur, port GigabitEthernet0/1, vers le deuxième switch, port FastEthernet0/1. Et le serveur, FastEthernet0, vers ce deuxième switch, port FastEthernet0/2.",
"Les triangles côté routeur restent rouges : sur un routeur Cisco, une interface est éteinte tant qu'on ne l'allume pas.",
]),
("12-cli", "Configurer le routeur", [
"Clique sur le routeur, onglet CLI. S'il te propose le dialogue de configuration initiale, tape no, puis Entrée.",
"Tape enable, puis configure terminal.",
"Tape interface GigabitEthernet0/0, puis ip address 192.168.1.1 255.255.255.0, puis no shutdown.",
"Recommence pour l'autre côté : interface GigabitEthernet0/1, ip address 192.168.2.1 255.255.255.0, no shutdown.",
"Les triangles passent au vert. Tape end pour sortir.",
]),
("13-passerelles", "Les passerelles", [
"Sur le serveur, onglet Desktop, IP Configuration : l'adresse 192.168.2.10, le masque 255.255.255.0, et la passerelle par défaut, Default Gateway, 192.168.2.1.",
"Sur PC0, ajoute la passerelle 192.168.1.1. Sans elle, PC0 ne sait pas où envoyer ce qui sort de son réseau.",
]),
("14-ping-serveur", "Le ping vers le serveur", [
"Repasse en mode Simulation, et depuis PC0, tape ping 192.168.2.10.",
"Avance pas à pas avec le bouton d'avance, et ouvre la question ARP : PC0 demande l'adresse 192.168.1.1, sa passerelle, et pas celle du serveur.",
"Ouvre ensuite le paquet ICMP avant le routeur, puis après. Les adresses MAC changent, les adresses IP restent les mêmes.",
"Le premier ping peut se perdre pendant que les tables ARP se remplissent. Ce n'est pas une panne : relance le ping.",
]),
("15-erreurs", "Les erreurs fréquentes", [
"Un triangle rouge côté routeur : l'interface est éteinte, il manque no shutdown.",
"Le ping vers PC1 marche, mais pas vers le serveur : vérifie la passerelle de PC0, puis celle du serveur.",
"Un câble refusé ou un port inattendu : supprime le câble avec l'outil Delete de la barre d'outils, et recommence avec le bon port.",
"Et si tu es perdu, refais le TP depuis un fichier vide : il ne prend qu'un quart d'heure.",
]),
]

EXTRA = [
    (r'\b2960\b', 'vingt-neuf soixante'), (r'\b2911\b', 'vingt-neuf onze'),
    (r'\bSwitch0\b', 'Switch zéro'), (r'\bSwitch1\b', 'Switch un'), (r'\bPC0\b', 'P C zéro'), (r'\bPC1\b', 'P C un'),
    (r'\bFFFF\.FFFF\.FFFF\b', 'F F F F, F F F F, F F F F'),
    (r'\barp -a\b', 'arp tiret a'), (r'\bARP\b', 'A R P'), (r'\bICMP\b', 'I C M P'), (r'\bIPv4\b', 'I P v quatre'),
    (r'\bCLI\b', 'C L I'), (r'\bPDU\b', 'P D U'), (r'\bVLAN\b', 'vé lane'),
    (r'Show All/None', 'Show All None'), (r'couche 2', 'couche deux'), (r'\bOSI\b', 'O S I'),
    (r'Ethernet(\d)/(\d)', lambda m: 'Ethernet %s slash %s' % (nombre(int(m.group(1))), nombre(int(m.group(2))))),
    (r'Ethernet(\d)\b', lambda m: 'Ethernet ' + nombre(int(m.group(1)))),
    (r'(\d+\.\d+\.\d+\.\d+) (255\.)', r'\1, \2'),
]

def dire_tp(texte):
    for a, b in EXTRA:
        texte = re.sub(a, b, texte)
    for a, b in REMPLACEMENTS:
        texte = re.sub(a, b, texte)
    return re.sub(r'\s+', ' ', texte).strip()

PRONONCE = EXTRA + REMPLACEMENTS
