# -*- coding: utf-8 -*-
"""Texte de la vidéo de l'étape « Les VLAN » : (numéro-nom, titre, phrases) par scène.

Les phrases sont écrites comme elles s'affichent (sous-titres) ; dire_b3() donne la forme à faire lire par la voix."""
import re
from dire import REMPLACEMENTS, nombre

SCENES = [
("01-intro", "Introduction", [
"Bienvenue dans la troisième étape des bases : les VLAN.",
"À l'étape précédente, on a vu qu'un switch forme un seul domaine de diffusion : une diffusion entrée par un port ressort par tous les autres.",
"Aujourd'hui, on découpe ce switch en plusieurs réseaux séparés, sans acheter un switch de plus.",
]),
("02-probleme", "Un seul réseau pour tout le monde", [
"Prends le réseau d'un établissement : la comptabilité, les étudiants, les invités, tous branchés sur les mêmes switchs.",
"Chaque diffusion arrive chez tout le monde, et chaque machine peut parler directement à toutes les autres.",
"Le poste d'un invité est à un saut du serveur de la comptabilité.",
"On voudrait des réseaux séparés, sans tirer de nouveaux câbles.",
]),
("03-vlan", "Le VLAN", [
"Un VLAN, ou réseau local virtuel, c'est un groupe de ports qui forme son propre domaine de diffusion.",
"Le switch se comporte comme plusieurs switchs indépendants, un par VLAN.",
"Chaque VLAN porte un numéro, entre 1 et 4094, et on lui associe un réseau IP : VLAN 10 pour 192.168.10.0/24, VLAN 20 pour 192.168.20.0/24.",
"Une diffusion du VLAN 10 ne sort que sur les ports du VLAN 10.",
]),
("04-acces", "Le port d'accès", [
"Le port qui relie un PC au switch est un port d'accès.",
"Il appartient à un seul VLAN, et les trames y passent sans rien de plus : le PC ne sait même pas qu'il est dans un VLAN.",
"C'est le switch qui sait que ce port est dans le VLAN 10.",
]),
("05-trunk", "Le trunk et l'étiquette 802.1Q", [
"Maintenant, deux switchs, avec des machines du VLAN 10 et du VLAN 20 sur chacun.",
"Entre les deux, un seul câble doit transporter les deux VLAN : c'est un trunk.",
"Sur le trunk, le switch ajoute dans chaque trame une étiquette de quatre octets, la norme 802.1Q.",
"Elle contient le numéro du VLAN, sur douze bits : c'est ce qui permet d'aller jusqu'à 4094 VLAN.",
"Le switch d'en face lit l'étiquette, la retire, et envoie la trame seulement sur les ports de ce VLAN.",
]),
("06-routage", "D'un VLAN à l'autre", [
"Deux VLAN, ce sont deux réseaux IP. Pour passer de l'un à l'autre, il faut donc un routeur.",
"La solution la plus simple s'appelle le routeur sur un bâton : un seul câble en trunk entre le switch et le routeur.",
"Sur le routeur, on crée une sous-interface par VLAN, chacune avec l'adresse de la passerelle de son réseau.",
"La trame arrive étiquetée VLAN 10, le routeur la fait ressortir étiquetée VLAN 20.",
"Et c'est là qu'on placera plus tard les règles qui disent qui a le droit de parler à qui.",
]),
("07-natif", "Le VLAN natif", [
"Une exception à connaître : sur un trunk, les trames d'un VLAN passent sans étiquette. C'est le VLAN natif.",
"Par défaut, c'est le VLAN 1, qui est aussi le VLAN de tous les ports au départ.",
"Les deux bouts du trunk doivent avoir le même VLAN natif, sinon des trames changent de VLAN en route.",
]),
("08-securite", "Les attaques et les parades", [
"Les VLAN séparent, mais un attaquant cherche à sauter de l'un à l'autre : c'est le saut de VLAN.",
"Première méthode : se faire passer pour un switch, et négocier un trunk avec le protocole DTP de Cisco.",
"Deuxième méthode : le double étiquetage, qui profite du VLAN natif pour glisser une trame dans un autre VLAN.",
"Les parades : mettre les ports des machines en accès, couper la négociation, choisir un VLAN natif qui ne sert à rien, et éteindre les ports libres.",
]),
("09-nac", "Le lien avec le NAC", [
"Et voici pourquoi les VLAN comptent pour la suite du parcours.",
"Avec le 802.1X, c'est le serveur RADIUS qui décide dans quel VLAN placer le port, selon la personne ou la machine qui se connecte.",
"Un employé va dans son VLAN, une machine inconnue dans un VLAN de quarantaine.",
]),
("10-recap", "Ce qu'il faut retenir", [
"Un VLAN, c'est un domaine de diffusion, et donc un réseau IP.",
"Un port d'accès appartient à un VLAN ; un trunk en transporte plusieurs, avec l'étiquette 802.1Q.",
"Pour aller d'un VLAN à l'autre, il faut un routeur.",
"Maintenant, avance pas à pas dans la séquence, puis passe à la pratique dans Packet Tracer.",
]),
]

EXTRA = [
    (r'\b802\.1Q\b', 'huit zéro deux point un Q'), (r'\b802\.1X\b', 'huit zéro deux point un X'),
    (r'\bVLAN\b', 'vé lane'), (r'\bDTP\b', 'D T P'), (r'\bRADIUS\b', 'radius'), (r'\bPC\b', 'P C'),
    (r'\b4094\b', 'quatre mille quatre-vingt-quatorze'), (r'(\d)/(\d)', r'\1 /\2'),
]

def dire_b3(texte):
    for a, b in EXTRA:
        texte = re.sub(a, b, texte)
    for a, b in REMPLACEMENTS:
        texte = re.sub(a, b, texte)
    return re.sub(r'\s+', ' ', texte).strip()

PRONONCE = EXTRA + REMPLACEMENTS
