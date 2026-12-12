# Couverture d'une œuvre (queries/oeuvre_queries.py)

- Le schéma ne garantit pas qu'une œuvre n'a qu'une seule couverture : `Photo.est_couverture` est un simple booléen, rien n'interdit d'en mettre plusieurs à `TRUE` pour la même œuvre. Les triggers n'ont pas été vus en cours, on ne bloque donc pas ce cas côté base.
- On le gère à la lecture avec un `WITH` (constante `COUVERTURES`, concaténée au début des requêtes) : `couvertures` garde une seule photo par œuvre, la plus ancienne (`MIN(id_photo)` avec `GROUP BY id_oeuvre`).
- Les requêtes font ensuite `LEFT JOIN couvertures` puis `LEFT JOIN Photo` pour récupérer son chemin. Comme `couvertures` a une seule ligne par œuvre, une œuvre n'apparaît jamais en double dans une liste, même avec plusieurs couvertures.
- Le `LEFT JOIN` garde les œuvres sans couverture : leur chemin vaut `NULL` et les templates affichent l'image par défaut `img/pas_d_affiche.jpg`.
- Une jointure directe sur `Photo` sans cette étape ferait apparaître l'œuvre deux fois si elle a deux couvertures.
