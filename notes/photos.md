# Photos (routes/personne_route.py, routes/oeuvre_route.py, queries/photo_queries.py)

- Depuis la fiche d'une œuvre ou d'une personne (utilisateur connecté), un formulaire envoie un fichier image (`<input type="file">`, `enctype="multipart/form-data"`), avec une légende facultative et une case « couverture ».
- `utils/fichiers_utils.py` : le fichier est accepté si son extension est `.jpg`, `.jpeg`, `.png` ou `.webp` (après `secure_filename`), puis enregistré dans `static/img/oeuvres/` ou `static/img/personnes/` sous un nom aléatoire (`secrets.token_hex`), pour éviter les collisions et ne jamais réutiliser le nom donné par l'utilisateur. `Photo.chemin` reçoit le chemin relatif à `static/`.
- Taille limitée à 5 Mo (`MAX_CONTENT_LENGTH` dans `main.py`) : au-delà, Flask renvoie une erreur 413, affichée par une page dédiée.
- Couverture : si la case est cochée, `photo_queries.ajouter` passe d'abord les photos existantes de la même cible à `est_couverture = FALSE`, dans la même transaction que l'insertion. Il n'y a donc qu'une couverture par œuvre ou par personne.
- Affichage : la couverture est l'image principale de la fiche ; la galerie montre toutes les autres photos (les requêtes excluent la couverture : `AND NOT est_couverture`), sur une seule rangée horizontale avec défilement (`.rangee`). La légende n'est pas affichée : elle ne sert que de texte alternatif (`alt`) de l'image.
- Limites : le contenu du fichier n'est pas vérifié (seule l'extension l'est), les images ne sont pas redimensionnées et un fichier supprimé de la base reste sur le disque.
