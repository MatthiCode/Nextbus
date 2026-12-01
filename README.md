# Prochain bus — TILT Lannion-Trégor

Petite app web minimaliste qui affiche les prochains passages à un arrêt du réseau TILT,
à partir des horaires théoriques du guide « hiver 2026-2027 » (valable du 1er septembre 2026 au 2 juillet 2027).

Ouvrir `index.html` dans un navigateur (aucun serveur ni dépendance nécessaire).

- Recherche d'arrêt (sans accents), favoris et dernier arrêt mémorisés dans le navigateur.
- Gros compte à rebours pour le prochain bus, puis la liste des suivants (y compris les jours suivants).
- Filtre par ligne, choix d'une autre date/heure.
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
