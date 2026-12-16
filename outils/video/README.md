# Vidéos animées du parcours

Chaque vidéo est un script Python : des scènes, les phrases dites par la voix, et le dessin animé de chaque scène
(appareils, câbles, trames qui circulent). `moteur.py` fait la voix (Kokoro, voix française `ff_siwis`), dessine
chaque image avec Pillow, assemble avec ffmpeg et écrit les sous-titres WebVTT.

    pip install kokoro-onnx soundfile pillow fonttools
    KOKORO_DIR=/chemin/vers/modeles python3 outils/video/b1_couches.py videos/01-bases-couches-2-3.mp4

Contrôle de la mise en page sans faire la vidéo (deux images par scène) :

    python3 outils/video/b1_couches.py /tmp/x.mp4 /tmp/apercu

Une vidéo peut aussi prendre une voix enregistrée à part, un fichier par scène : c'est le cas de l'étape 2
(`b2_switch.py`, texte dans `b2_texte.py`). Le moteur ramène le volume à -16 LUFS, repère les pauses et coupe chaque
enregistrement en ses phrases, pour caler animations et sous-titres. Quand un fichier `NN.mots.json` accompagne la piste (texte, un paragraphe par phrase, et repères
`mots[{text, start, end}]` donnés par la synthèse), le moteur coupe la piste sur ces repères plutôt que sur les pauses.
Chaque coupe glisse jusqu'au premier moment calme de la piste (sans dépasser le milieu de la pause), puis le morceau entre et sort en fondu court (25 ms et 45 ms) : aucune phrase ne commence ni ne finit sur un son coupé net. Les enregistrements ne sont pas dans le dépôt.

L'étape 1 se refait de même avec `VOIX_DIR=… python3 outils/video/b1_couches.py videos/01-bases-couches-2-3.mp4` ;
`dire.py` donne le texte à faire lire (adresses, masque, types et sigles en toutes lettres), les sous-titres gardent
l'écriture normale.

    VOIX_DIR=/chemin/vers/voix VOIX_REQUISE=1 python3 outils/video/b2_switch.py videos/02-bases-switch-ports.mp4

La vidéo du TP de l'étape 1 (`tp1_packet_tracer.py`, texte dans `tp1_texte.py`) redessine l'écran de Packet Tracer :
ce n'est pas une capture, et un libellé peut varier selon la version.

    VOIX_DIR=/chemin/vers/voix VOIX_REQUISE=1 python3 outils/video/tp1_packet_tracer.py videos/01-bases-couches-tp-packet-tracer.mp4

L'étape 3 (les VLAN) : `b3_vlan.py` (texte `b3_texte.py`) et `tp3_packet_tracer.py` (texte `tp3_texte.py`, mêmes
outils d'écran que le TP de l'étape 1).

    VOIX_DIR=/chemin/vers/voix VOIX_REQUISE=1 python3 outils/video/b3_vlan.py videos/03-bases-vlan.mp4
    VOIX_DIR=/chemin/vers/voix VOIX_REQUISE=1 python3 outils/video/tp3_packet_tracer.py videos/03-bases-vlan-tp-packet-tracer.mp4

Les modèles `kokoro-v1.0.onnx` et `voices-v1.0.bin` ne sont pas dans le dépôt. La narration est une voix de synthèse.
Polices : Source Sans 3 (SIL Open Font License 1.1), converties depuis `assets/fonts`.
