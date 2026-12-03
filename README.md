# Prochain bus — TILT Lannion-Trégor

Petite app web minimaliste qui affiche les prochains passages à un arrêt du réseau TILT,
à partir des horaires théoriques du guide « hiver 2026-2027 » (valable du 1er septembre 2026 au 2 juillet 2027),
corrigés en direct par le flux temps réel officiel quand il est disponible.

Le logo TILT (`tilt-logo-*.png`) est extrait de la couverture du guide.

Ouvrir `index.html` dans un navigateur (aucun serveur nécessaire ; la carte charge Leaflet depuis cdnjs
et le fond de plan « Plan IGN » de la Géoplateforme de l'IGN, libre et sans clé, assombri en mode sombre).

- L'écran d'accueil liste tous tes arrêts enregistrés, chacun avec le temps restant et l'heure du prochain passage.
- « + Ajouter » : on choisit la ligne, puis la direction et l'arrêt (la liste est mémorisée dans le navigateur).
- En touchant un arrêt : prochain passage, passages suivants et arrêts suivants du bus avec leurs horaires
  (on peut toucher un autre passage pour voir les siens) ; « Retirer » l'enlève de la liste.
- Dans les arrêts suivants, on touche l'arrêt où l'on descend : l'app affiche l'heure d'arrivée et la durée
  du trajet, ne garde que les bus qui y vont, et s'en souvient (affiché aussi sur la carte de l'accueil).
- Profil : pseudo et photo (rond en haut à droite de l'accueil), gardés uniquement dans le navigateur ;
  la photo est recadrée en carré 256 px avant d'être enregistrée.
- « Arrêt le plus proche » : avec le GPS du téléphone, les 4 arrêts les plus proches (distance, temps de marche
  estimé, lien d'itinéraire à pied) et le prochain bus de chaque ligne. Les positions des arrêts sont
  celles des données officielles TILT (GTFS publié sur transport.data.gouv.fr), intégrées à `data.js` par
  `tools/geo_gtfs.py` : tout se calcule dans le téléphone, la position de l'utilisateur n'est envoyée nulle part.
- Temps réel : toutes les 30 s, l'app lit le flux GTFS-RT officiel de TILT (version JSON,
  `https://www.korrigo.bzh/ftp/OPENDATA/gtfsrt/TILT.GtfsRt.json`, mise à jour chaque minute, publiée par la
  Région Bretagne sur transport.data.gouv.fr). Il donne l'heure prévue de chaque course en cours à ses prochains
  arrêts ; l'app retrouve la course du guide correspondante (même ligne, mêmes arrêts aux mêmes heures
  théoriques à ± 2 min) et affiche l'heure corrigée avec un point vert « en direct » et le retard. Sans flux
  (hors connexion, course non suivie), elle affiche l'horaire théorique. La version `.pb` du même flux
  n'est pas mise à jour en journée, d'où le choix du JSON.
- Infos trafic : les perturbations publiées par TILT dans ce même flux (alertes GTFS-RT : titre, texte,
  période, lignes ou arrêts concernés, type : déviation, arrêt déplacé, service interrompu…) s'affichent en
  encadré, rouge si le service est touché, jaune sinon, avec le texte complet au toucher. Sur l'accueil :
  celles qui concernent tes arrêts ; sur la liste des lignes : celles de tout le réseau et un badge par ligne
  touchée (« à venir » si elle commence plus tard, jusqu'à 7 jours avant) ; sur la page d'un arrêt, de la
  ligne et sur la carte : celles de la ligne ; dans « Où vas-tu ? » : celles des bus de chaque trajet proposé,
  à l'heure du trajet. Une alerte sur un arrêt seul est rattachée aux lignes qui y passent. Sans alerte, rien
  ne s'affiche.
- Page des arrêts d'une ligne : les bus qui roulent dans ce sens sont placés sur le tracé, entre le dernier
  arrêt passé et le prochain (en direct ou estimé) ; en bas, « Bus en circulation » donne le trajet complet de
  chaque bus avec ses heures (arrêts passés en gris). Toucher un bus sur le tracé ouvre son trajet. Tout en
  bas, une carte montre uniquement le tracé de ce bus (morceaux du tracé officiel entre ses arrêts), ses arrêts
  et sa position ; sans bus en circulation, le trajet de la ligne dans ce sens.
- Carte (« Voir les bus sur la carte ») : tracé officiel de la ligne, ses arrêts, et les bus en circulation.
  Le flux ne publie pas la position GPS des véhicules : chaque bus est placé sur le tracé entre le dernier
  arrêt passé et le prochain, au prorata du temps (heures en direct si la course est suivie, sinon horaires).
- « Où vas-tu ? » : on choisit une arrivée (un lieu courant — centres-villes, gare, hôpital, plages… —, une adresse
  ou un lieu trouvé par la recherche de la Géoplateforme IGN, un arrêt, ou un endroit placé sur la carte) et un départ (sa position
  GPS, un arrêt ou un endroit sur la carte), maintenant ou à une heure donnée. L'app cherche les trajets qui
  arrivent le plus tôt (algorithme « Connection Scan » sur les courses du jour) : marche jusqu'à l'arrêt (arrêts
  à moins de 1,5 km), correspondances (y compris à pied entre arrêts à moins de 400 m, 1 min 30 au moins),
  heures en direct quand le bus est suivi. Elle garde jusqu'à 4 trajets utiles (pour une même arrivée, celui
  qui part le plus tard), propose la marche si c'est plus rapide, et « Suivre le bus » ajoute l'arrêt de
  montée à la liste avec l'arrêt de descente déjà choisi. Les 5 dernières destinations sont mémorisées.
- Tient compte des jours (L-V, samedi, dimanche), des jours fériés et des vacances scolaires zone B :
  ligne C et courses « période scolaire » uniquement en période scolaire, ligne G le dimanche soir avant
  un jour de classe, lignes D/E PRO du lundi au vendredi, arrêts non desservis à Trégastel le lundi (marché),
  ligne 30 ne circulant pas les 25/12 et 01/01.

Lignes incluses : A, B, C, D, E, F, G, 30, Le Macareux et les lignes du marché « M » (Penvénan, Trédrez-Locquémeau,
Rospez et Lanvellec ⇄ Lannion le jeudi, Lanvellec ⇄ Plouaret un mardi sur deux). Ces dernières ne sont pas dans
le guide : arrêts, horaires et dates exactes de circulation viennent des données officielles GTFS
(`tools/gtfs_lines.py`), qui ne couvrent qu'à partir du 26 novembre 2026. Non incluses : Allô TILT (à la demande),
arrêts « sur réservation » de la ligne B (pas d'heure dans le guide).

## Données

`data.js` est généré à partir du PDF :

```sh
tools/regen.sh BrochureTILT-hiver2627.pdf dossier_gtfs_dezippe
```

Le second argument (GTFS TILT dézippé, https://www.korrigo.bzh/ftp/OPENDATA/TILT.gtfs.zip) ajoute, via
`tools/geo_gtfs.py`, la position des arrêts (`geo`), la correspondance avec les identifiants d'arrêts du flux
temps réel (`gs`) et le tracé simplifié de chaque ligne (`sh`). Puis `tools/gtfs_lines.py` ajoute les lignes du marché
(courses avec leurs dates exactes `dt`, nouveaux arrêts nommés avec leur commune quand le nom est générique).

`tools/build.py` lit les tableaux (positions du texte + couleur des cellules), `tools/finalize.py`
normalise les noms d'arrêts et applique les règles des légendes. Le calendrier des vacances et des
jours fériés est dans `index.html`.

Note : dans le guide, la course A de 19:15 au départ de l'Aéroport (semaine) affiche des horaires non
croissants (Aéroport 19:15, Frénandour 19:09…) ; ils sont repris tels quels.
