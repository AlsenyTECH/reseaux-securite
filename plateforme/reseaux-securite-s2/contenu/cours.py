"""Le texte de chaque étape, lu dans contenu/etapes/<clé>.html (recopié tel quel à la migration)."""
import os

ICI = os.path.join(os.path.dirname(__file__), "etapes")
CORPS = {}
for _nom in sorted(os.listdir(ICI)):
    if _nom.endswith(".html"):
        with open(os.path.join(ICI, _nom), encoding="utf-8") as _f:
            CORPS[_nom[:-5]] = _f.read().strip()
