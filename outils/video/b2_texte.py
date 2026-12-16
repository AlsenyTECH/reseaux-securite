# -*- coding: utf-8 -*-
"""Texte de la voix off de l'étape « Le switch et ses ports » : (numéro-nom, titre, phrases) par scène."""
SCENES = [
("01-intro", "Introduction", [
"Bienvenue dans la deuxième étape des bases.",
"Aujourd'hui, on ouvre la boîte qui relie toutes les machines d'un réseau local : le switch.",
"À la fin de cette vidéo, tu sauras comment il apprend où se trouve chaque machine, et ce qu'il fait de chaque trame.",
"Et tu verras pourquoi son port est le premier endroit où l'on contrôle qui entre sur le réseau."]),
("02-hub-switch", "Le hub et le switch", [
"Avant le switch, il y avait le hub.",
"Le hub est un simple répéteur : tout ce qui entre par un port ressort par tous les autres.",
"Chaque machine voit donc le trafic des autres.",
"Le switch, lui, lit l'adresse MAC de destination de chaque trame.",
"Il l'envoie seulement sur le port où se trouve cette machine.",
"C'est la différence entre crier dans une salle, et passer par un huissier qui sait où chacun est assis."]),
("03-table", "La table des adresses MAC", [
"Pour savoir où envoyer, le switch tient une table.",
"À chaque adresse MAC, il associe le port derrière lequel elle se trouve.",
"Au démarrage, cette table est vide.",
"Il la remplit avec une règle simple.",
"Il apprend avec la source.",
"Et il décide avec la destination."]),
("04-apprentissage", "Le switch apprend", [
"Regardons-le faire.",
"PC1 envoie une trame à PC3.",
"La trame entre par le port 1, avec l'adresse MAC source de PC1.",
"Le switch note : PC1 est derrière le port 1.",
"Il cherche ensuite PC3 dans sa table. Il ne le connaît pas encore.",
"Alors il envoie la trame sur tous les autres ports. C'est l'inondation."]),
("05-reponse", "La réponse", [
"PC2 et PC4 reçoivent la trame, voient qu'elle n'est pas pour eux, et l'ignorent.",
"PC3 la reçoit, et répond.",
"Sa réponse entre par le port 3. Le switch apprend : PC3 est derrière le port 3.",
"Cette fois, il connaît la destination : PC1.",
"Il envoie la réponse sur le port 1, et seulement sur lui.",
"À partir de maintenant, PC1 et PC3 se parlent directement."]),
("06-decisions", "Les quatre décisions", [
"Retiens les quatre décisions.",
"Destination connue : le switch transfère sur un seul port.",
"Destination inconnue : il inonde.",
"Adresse de diffusion, celle qui ne contient que des F : il inonde aussi.",
"Destination derrière le port d'arrivée : il jette la trame. C'est le filtrage.",
"Et une entrée qui ne sert plus s'efface toute seule, au bout de trois cents secondes sur un switch Cisco."]),
("07-domaines", "Collision et diffusion", [
"Deux mots du semestre un reviennent ici.",
"Le domaine de collision : chaque port du switch a le sien.",
"Le domaine de diffusion : tout le switch n'en forme qu'un.",
"Un switch de vingt-quatre ports, c'est donc vingt-quatre domaines de collision, mais un seul domaine de diffusion.",
"Pour couper la diffusion, il faut un routeur, ou des VLAN. C'est l'étape suivante."]),
("08-ports", "Port d'accès et port trunk", [
"Un port de switch a deux modes.",
"En mode accès, il est branché à une machine, et il appartient à un seul VLAN.",
"En mode trunk, il relie deux switchs, et il transporte plusieurs VLAN.",
"Chaque trame y porte alors une petite étiquette de quatre octets, la norme huit cent deux point un Q.",
"Cette étiquette dit à quel VLAN la trame appartient."]),
("09-attaque", "L'attaque par inondation de la table", [
"Maintenant, le côté sécurité.",
"La table du switch a une taille limitée.",
"Un attaquant branché sur un port peut envoyer des milliers de trames, avec de fausses adresses MAC sources.",
"La table se remplit. Le switch ne peut plus rien apprendre, alors il inonde tout.",
"Et l'attaquant reçoit le trafic des autres, comme sur un vieux hub."]),
("10-port-security", "La sécurité de port", [
"La parade s'appelle la sécurité de port.",
"On dit au switch : sur ce port, une seule adresse MAC est autorisée.",
"S'il en voit une autre, il réagit.",
"En mode protect, il jette les trames en trop.",
"En mode restrict, il les jette, et il le note dans son journal.",
"En mode shutdown, le réglage par défaut, il coupe le port."]),
("11-bilan", "Le bilan", [
"Résumons.",
"Le switch apprend avec la source, et décide avec la destination.",
"Il coupe les collisions, mais pas la diffusion.",
"Et son port est le premier endroit où l'on peut dire non.",
"La sécurité de port le fait avec une adresse MAC, qui se falsifie facilement.",
"Le NAC et le huit cent deux point un X, qu'on verra plus loin, le font avec une vraie authentification.",
"Dans l'étape suivante : les VLAN."]),
]
