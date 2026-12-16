from moteur.registre import Etape as E, Partie

PARTIES = [
    Partie(1, 'Bienvenue', "", [
        E('accueil', 'Comment utiliser ce parcours', None, "", statut="publie", acces='public'),
    ], cle='introduction'),
    Partie(2, 'Les bases', "", [
        E('bases-couches', 'Couches 2 et 3 : trame, paquet, MAC, IP', 40, "", statut="publie", acces='inscrit'),
        E('bases-switch', 'Le switch et ses ports', 40, "", statut="publie", acces='inscrit'),
        E('bases-vlan', 'Les VLAN', 45, "", statut="publie", acces='inscrit'),
    ], cle='les-bases'),
    Partie(3, "Vue d'ensemble", "", [
        E('fil', 'Le fil conducteur', 12, "", statut="publie", acces='inscrit'),
        E('labo', 'Le laboratoire', None, "", statut="publie", acces='inscrit'),
    ], cle='vue-d-ensemble'),
    Partie(4, 'Accès réseau', "", [
        E('nac', 'NAC, PacketFence, 802.1X', 25, "", statut="publie", acces='inscrit'),
    ], cle='acces-reseau'),
    Partie(5, 'Réseau', "", [
        E('zerotrust', 'Micro-segmentation et Zero Trust', None, "", statut="publie", acces='inscrit'),
    ], cle='reseau'),
    Partie(6, 'Identité', "", [
        E('ad', 'Active Directory et Azure AD', None, "", statut="publie", acces='inscrit'),
        E('pki', 'PKI', None, "", statut="publie", acces='inscrit'),
        E('iam', 'IAM et PAM', None, "", statut="publie", acces='inscrit'),
        E('sso', 'SSO : SAML, OAuth, OpenID Connect', None, "", statut="publie", acces='inscrit'),
        E('tpad', 'TP Active Directory', None, "", statut="publie", acces='inscrit'),
    ], cle='identite'),
    Partie(7, 'Application', "", [
        E('waf', 'WAF et proxy', None, "", statut="publie", acces='inscrit'),
        E('cloud', 'Sécurité du cloud', None, "", statut="publie", acces='inscrit'),
    ], cle='application'),
    Partie(8, 'Surveillance et réponse', "", [
        E('idsips', 'IDS et IPS', None, "", statut="publie", acces='inscrit'),
        E('snort', 'Snort', None, "", statut="publie", acces='inscrit'),
        E('wazuh', 'Wazuh', None, "", statut="publie", acces='inscrit'),
        E('siem', 'SIEM, EDR, XDR', None, "", statut="publie", acces='inscrit'),
        E('cti', 'CTI et SOAR', None, "", statut="publie", acces='inscrit'),
    ], cle='surveillance-et-reponse'),
    Partie(9, 'Pour finir', "", [
        E('examen', "Ce que l'examen attend", 12, "", statut="publie", acces='inscrit'),
        E('eval1', 'Évaluation chronométrée', 12, "", statut="publie", acces='inscrit'),
        E('eval2', 'Évaluation finale', None, "", statut="publie", acces='inscrit'),
    ], cle='pour-finir'),
]
