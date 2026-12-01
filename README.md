# Prochain bus — TILT Lannion-Trégor

Petite app web minimaliste qui affiche les prochains passages à un arrêt du réseau TILT,
à partir des horaires théoriques du guide « hiver 2026-2027 » (valable du 1er septembre 2026 au 2 juillet 2027).

Ouvrir `index.html` dans un navigateur (aucun serveur ni dépendance nécessaire).

- On choisit la ligne, puis la direction et l'arrêt dans la liste des arrêts (le choix est mémorisé).
- L'écran d'accueil affiche l'heure du prochain passage et le temps restant, les passages suivants,
  et les arrêts suivants de ce bus avec leurs horaires (on peut toucher un autre passage pour voir les siens).
- Tient compte des jours (L-V, samedi, dimanche), des jours fériés et des vacances scolaires zone B :
  ligne C et courses « période scolaire » uniquement en période scolaire, ligne G le dimanche soir avant
  un jour de classe, lignes D/E PRO du lundi au vendredi, arrêts non desservis à Trégastel le lundi (marché),
  ligne 30 ne circulant pas les 25/12 et 01/01.

Lignes incluses : A, B, C, D, E, F, G, 30 et Le Macareux. Non incluses : lignes M (horaires dans un guide
séparé), Allô TILT (à la demande), arrêts « sur réservation » de la ligne B (pas d'heure dans le guide).

## Données

`data.js` est généré à partir du PDF :

```sh
tools/regen.sh BrochureTILT-hiver2627.pdf
```

`tools/build.py` lit les tableaux (positions du texte + couleur des cellules), `tools/finalize.py`
normalise les noms d'arrêts et applique les règles des légendes. Le calendrier des vacances et des
jours fériés est dans `index.html`.

Note : dans le guide, la course A de 19:15 au départ de l'Aéroport (semaine) affiche des horaires non
croissants (Aéroport 19:15, Frénandour 19:09…) ; ils sont repris tels quels.
