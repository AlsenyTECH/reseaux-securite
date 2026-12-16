#!/usr/bin/env python3
"""Écrit le fragment de la plateforme d'une étape à partir de sa section dans index.html.

    python3 outils/fragment_depuis_site.py bases-vlan

Le fragment est le contenu de <div class="lbody"> : les boutons des QCM deviennent des
<span data-composant="bouton"> (un paquet ne contient aucun <button>), les vidéos et sous-titres
pointent vers le site avec crossorigin. Lancer ensuite node outils/sequences.mjs pour dessiner
les séquences pas à pas, puis moteur verifier."""
import re, sys, pathlib

RACINE = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://alsenytech.github.io/reseaux-securite/'

def fragment(cle):
    html = (RACINE / 'index.html').read_text(encoding='utf-8')
    m = re.search(r'<section class="lesson" id="%s".*?<div class="lbody">\n(.*?)</div></section>' % re.escape(cle), html, re.S)
    if not m:
        raise SystemExit('section %s introuvable' % cle)
    corps = m.group(1)
    corps = re.sub(r'<button class="opt">(.*?)</button>', r'<span role="button" data-composant="bouton" class="opt">\1</span>', corps)
    if '<button' in corps:
        raise SystemExit('un <button> reste dans la section %s' % cle)
    corps = corps.replace('<video controls', '<video crossorigin="anonymous" controls')
    corps = re.sub(r'src="(videos/[^"]+)"', lambda x: 'src="%s%s"' % (SITE, x.group(1)), corps)
    return corps.rstrip('\n')

if __name__ == '__main__':
    cle = sys.argv[1]
    sortie = RACINE / ('plateforme/reseaux-securite-s2/contenu/etapes/%s.html' % cle)
    sortie.write_text(fragment(cle), encoding='utf-8')
    print('écrit', sortie.relative_to(RACINE))
