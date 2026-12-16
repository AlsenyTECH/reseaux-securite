# -*- coding: utf-8 -*-
"""Texte de la vidéo « Le TP de l'étape 3 dans Packet Tracer » (les VLAN) : (numéro-nom, titre, phrases) par scène.

Les phrases sont écrites comme elles s'affichent (sous-titres) ; dire_tp3() donne la forme à faire lire par la voix."""
import re
from dire import REMPLACEMENTS, nombre

SCENES = [
("01-intro", "Le TP en vidéo", [
"Dans cette vidéo, on fait ensemble le TP de l'étape sur les VLAN, dans Packet Tracer, clic par clic.",
"D'abord un switch, quatre PC et deux VLAN : on vérifie qu'ils sont bien séparés. Ensuite un routeur, pour les faire communiquer.",
"L'écran est redessiné d'après Packet Tracer 8 : il lui ressemble sans en être une capture.",
]),
("02-poser", "Poser le switch et les PC", [
"Pose un switch 2960, puis quatre PC en dessous.",
"Avec le câble droit, branche les PC sur les ports FastEthernet0/1, 0/2, 0/3 et 0/4 du switch, dans l'ordre.",
"Attends que les voyants passent au vert, ou avance le temps avec Fast Forward Time.",
]),
("03-adresses", "Les adresses", [
"Les deux premiers PC seront dans le VLAN 10 : 192.168.10.10 et 192.168.10.11.",
"Les deux autres dans le VLAN 20 : 192.168.20.10 et 192.168.20.11.",
"Le masque est toujours 255.255.255.0. Laisse la passerelle vide pour l'instant.",
]),
("04-vlans", "Créer les VLAN", [
"Clique sur le switch, onglet CLI, et réponds no au dialogue de configuration initiale s'il apparaît.",
"Tape enable, puis configure terminal.",
"Tape vlan 10, puis name COMPTA. Ensuite vlan 20, puis name ETUDIANTS. Termine par exit.",
]),
("05-ports", "Placer les ports", [
"Tape interface range FastEthernet0/1 - 2. La commande agit sur les deux ports à la fois.",
"Puis switchport mode access, et switchport access vlan 10.",
"Recommence avec interface range FastEthernet0/3 - 4, en accès, dans le VLAN 20.",
]),
("06-verifier", "Vérifier", [
"Tape end, puis show vlan brief.",
"Les ports Fa0/1 et Fa0/2 sont dans le VLAN 10, Fa0/3 et Fa0/4 dans le VLAN 20. Les autres sont restés dans le VLAN 1.",
]),
("07-tests", "Deux réseaux séparés", [
"Depuis le premier PC, ping 192.168.10.11 : ça répond, les deux PC sont dans le même VLAN.",
"Maintenant ping 192.168.20.10 : aucune réponse.",
"C'est voulu : autre VLAN, autre réseau, et il n'y a encore aucun routeur pour passer de l'un à l'autre.",
]),
("08-routeur", "Ajouter le routeur", [
"Pose un routeur 2911, et relie le port GigabitEthernet0/1 du switch au port GigabitEthernet0/0 du routeur.",
"Ce lien doit transporter les deux VLAN : sur le switch, tape interface GigabitEthernet0/1, puis switchport mode trunk.",
]),
("09-sous-interfaces", "Les sous-interfaces", [
"Sur le routeur, onglet CLI : enable, configure terminal, interface GigabitEthernet0/0, puis no shutdown.",
"Crée la sous-interface du VLAN 10 : interface GigabitEthernet0/0.10, encapsulation dot1Q 10, puis ip address 192.168.10.1 255.255.255.0.",
"Même chose pour le VLAN 20 : interface GigabitEthernet0/0.20, encapsulation dot1Q 20, ip address 192.168.20.1 255.255.255.0.",
]),
("10-passerelles", "Les passerelles", [
"Sur chaque PC, ajoute la passerelle de son VLAN : 192.168.10.1 pour les deux premiers, 192.168.20.1 pour les deux autres.",
]),
("11-ping", "Le ping traverse", [
"Depuis le premier PC, refais ping 192.168.20.10. Cette fois, ça répond.",
"Passe en mode Simulation, garde ICMP dans les filtres, et relance le ping.",
"Ouvre l'enveloppe sur le lien entre le switch et le routeur : la couche 2 montre l'étiquette 802.1Q, avec le VLAN 10.",
"Après le routeur, sur le même lien mais vers le PC du VLAN 20, la trame porte l'étiquette du VLAN 20.",
]),
("12-erreurs", "Les erreurs fréquentes", [
"Un ping qui ne passe pas d'un VLAN à l'autre : vérifie le trunk sur le switch, puis la passerelle du PC.",
"Une sous-interface sans réponse : vérifie le numéro après encapsulation dot1Q, il doit être celui du VLAN.",
"Et n'oublie pas no shutdown sur l'interface GigabitEthernet0/0 du routeur : les sous-interfaces en dépendent.",
]),
]

EXTRA = [
    (r'\b802\.1Q\b', 'huit zéro deux point un Q'), (r'\bdot1Q\b', 'dot un Q'),
    (r'\b[Vv][Ll][Aa][Nn]\b', 'vé lane'), (r'\bPC\b', 'P C'), (r'\bCLI\b', 'C L I'), (r'\bICMP\b', 'I C M P'),
    (r'\b2960\b', 'vingt-neuf soixante'), (r'\b2911\b', 'vingt-neuf onze'),
    (r'\bFa0/(\d)\b', lambda m: 'F A zéro slash ' + nombre(int(m.group(1)))),
    (r'Ethernet(\d)/(\d)\.(\d+)', lambda m: 'Ethernet %s slash %s point %s' % (nombre(int(m.group(1))), nombre(int(m.group(2))), nombre(int(m.group(3))))),
    (r'Ethernet(\d)/(\d) - (\d)', lambda m: 'Ethernet %s slash %s tiret %s' % (nombre(int(m.group(1))), nombre(int(m.group(2))), nombre(int(m.group(3))))),
    (r'Ethernet(\d)/(\d)', lambda m: 'Ethernet %s slash %s' % (nombre(int(m.group(1))), nombre(int(m.group(2))))),
    (r', (0)/(\d)', lambda m: ', zéro slash ' + nombre(int(m.group(2)))), (r' et (0)/(\d)', lambda m: ' et zéro slash ' + nombre(int(m.group(2)))),
    (r'\bCOMPTA\b', 'compta'), (r'\bETUDIANTS\b', 'étudiants'),
    (r'(\d+\.\d+\.\d+\.\d+) (255\.)', r'\1, \2'),
]

def dire_tp3(texte):
    for a, b in EXTRA:
        texte = re.sub(a, b, texte)
    for a, b in REMPLACEMENTS:
        texte = re.sub(a, b, texte)
    return re.sub(r'\s+', ' ', texte).strip()

PRONONCE = EXTRA + REMPLACEMENTS
