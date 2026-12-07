# Le parcours pour la plateforme MathNexus

Chaque dossier est un parcours au format du moteur (`AlsenyTECH/mathnexus-moteur`), migré le 07/12/2026 depuis
le paquet déjà préchargé sur la plateforme avec `moteur importer` :

- `contenu/etapes/<clé>.html` : le texte de chaque étape, **tel quel** (aucune réécriture) ;
- `contenu/registre.py` : parties et étapes, avec les **mêmes clés** que sur la plateforme (la progression des
  élèves y est accrochée : ne jamais les changer) ; `cles.lock` les garde ;
- `parcours.toml` : identité (slug, matière, thème, couverture).

Les pages du site (GitHub Pages) restent la source de travail pour l'instant ; pour mettre à jour la plateforme,
modifier le fichier de l'étape ici, puis pousser : la tâche « Plateforme » construit le paquet (contrôlé par la
plateforme) et, si le secret `MATHNEXUS_CLE_DEPLOIEMENT` existe, l'envoie en brouillon.

En local :

```bat
pip install "mathnexus-moteur @ git+https://github.com/AlsenyTECH/mathnexus-moteur@v0.6.0"
moteur paquet --dossier plateforme\<slug>
moteur pdf --dossier plateforme\<slug>
```
