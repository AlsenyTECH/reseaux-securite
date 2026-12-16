# -*- coding: utf-8 -*-
"""Texte tel qu'une voix de synthèse doit le lire : adresses IP, masques, types et sigles écrits en toutes lettres."""
import re

_U = ['zéro', 'un', 'deux', 'trois', 'quatre', 'cinq', 'six', 'sept', 'huit', 'neuf', 'dix', 'onze', 'douze', 'treize',
      'quatorze', 'quinze', 'seize', 'dix-sept', 'dix-huit', 'dix-neuf']
_D = {2: 'vingt', 3: 'trente', 4: 'quarante', 5: 'cinquante', 6: 'soixante'}

def nombre(n):
    """Un entier de 0 à 999 en toutes lettres (orthographe de 1990, avec traits d'union)."""
    if n < 20: return _U[n]
    if n < 100:
        d, u = divmod(n, 10)
        if d in (7, 9): return ('soixante' if d == 7 else 'quatre-vingt') + ('-et-onze' if n == 71 else '-' + _U[10 + u])
        if d == 8: return 'quatre-vingts' if u == 0 else 'quatre-vingt-' + _U[u]
        return _D[d] + ('' if u == 0 else '-et-un' if u == 1 else '-' + _U[u])
    c, r = divmod(n, 100)
    tete = 'cent' if c == 1 else _U[c] + '-cent' + ('s' if r == 0 else '')
    return tete if r == 0 else tete + '-' + nombre(r)

REMPLACEMENTS = [
    (r'0x0800', 'zéro x zéro huit zéro zéro'), (r'0x0806', 'zéro x zéro huit zéro six'),
    (r'/(\d+)', lambda m: 'slash ' + nombre(int(m.group(1)))),
    (r'\b\d+(?:\.\d+)+', lambda m: ' point '.join(nombre(int(x)) for x in m.group(0).split('.'))),
    (r'\bDHCP\b', 'D H C P'), (r'\bARP\b', 'A R P'), (r'\bIP\b', 'I P'), (r'\bFF\b', 'F F'),
    (r'\bMAC\b', 'mac'), (r'\bNAC\b', 'nac'), (r'\bWi-Fi\b', 'wifi'),
]

def dire(texte):
    for a, b in REMPLACEMENTS:
        texte = re.sub(a, b, texte)
    return re.sub(r'\s+', ' ', texte).strip()
