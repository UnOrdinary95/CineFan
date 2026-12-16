# Cahier des charges : où chaque demande est sur le site

Sources : `CinéFan.pdf` (sujet) et `ajouts_specs.pdf` (section CinéFan, indicateurs).

| Demande | Où sur le site | Côté base |
| --- | --- | --- |
| Fiche d'un acteur ou d'un réalisateur, avec une ou plusieurs photos | Création `/personnes/creation`, fiche `/personnes/<id>` (galerie), ajout de photo `/personnes/<id>/photo/ajouter` | `Personne`, `Photo` |
| Fiche d'un film, d'une série de films, d'une série télévisée | Création `/oeuvres/creation` (film ou série), fiche `/oeuvres/<id>`, saga depuis la fiche d'un film (`/oeuvres/<id>/saga`) | `Oeuvre`, `Film`, `Serie`, `Saga` |
| Spin-off, suite (Better Call Saul, spin-off de Breaking Bad) | Formulaire « Indiquer l'œuvre dont celle-ci est issue » sur la fiche ; la fiche affiche « Spin-off de » ou « Suite de » et la liste des œuvres liées | `Oeuvre.id_oeuvre_origine`, `type_lien` |
| Plusieurs réalisateurs (coréalisation, par saison) | `/oeuvres/<id>/realisateur/ajouter`, avec le choix de la saison pour une série | `Realiser` |
| Un réalisateur peut être acteur, et inversement | Une seule table : la fiche d'une personne montre sa carrière d'acteur et de réalisateur | `Personne` |
| Date de parution de chaque volet, date du premier épisode de chaque saison | Fiche de l'œuvre : date de parution et liste des saisons avec leur premier épisode ; saison 1 créée avec la série, saisons suivantes ajoutées depuis la fiche | `Oeuvre.date_parution`, `Saison.date_premiere_episode` |
| Plusieurs genres par œuvre | Cases à cocher à la création et à la modification, page `/genres/<id>`, liste sur l'accueil | `Genre`, `Classer` |
| Acteurs et rôle joué (personnage), doublage | `/oeuvres/<id>/casting/ajouter` (personnage, interprétation ou doublage), casting affiché sur la fiche | `Jouer`, `Personnage` |
| Un acteur qui réapparaît sous un autre personnage dans une autre saison ou un autre volet | Le casting se choisit par saison pour une série ; un acteur peut avoir plusieurs personnages | `Jouer.id_saison` |
| Recherche d'un film ou d'une série | Barre de recherche de l'en-tête (`/?q=`), qui cherche aussi les personnes ; recherche dans un genre sur `/genres/<id>` | `ILIKE` sur `Oeuvre.titre` |
| Commentaire daté, lié à un volet ou à une saison | Formulaire sur la fiche de l'œuvre (par film, ou par saison pour une série) | `Commentaire` (`id_film` ou `id_saison`, `date_publication`) |
| Films et séries favoris, visibles par les autres | Bouton sur la fiche ; page publique `/profils/<id>` (lien sur chaque pseudo) | `Apprecier` |
| Éviter les doublons d'acteurs, de réalisateurs, de films | Message « existe déjà » à la création et à la modification | `UNIQUE` et vérification sans tenir compte de la casse (voir `unicite.md`) |
| Modérateurs : supprimer des commentaires | Bouton « Supprimer (modération) » sous chaque commentaire de la fiche | `Commentaire` |
| Modérateurs : bannir sans détruire le compte | Panneau `/moderation` (bannir et débannir, recherche par pseudo) | `Utilisateur.est_banni` |
| Modérateurs : modifier la description d'un film ou d'une série | `/oeuvres/<id>/modification` (titre, date, synopsis, genres, saisons, saga, lien) | `UPDATE Oeuvre` |
| Statistique : nombre d'œuvres par réalisateur | Page `/statistiques`, top 10 sur l'accueil | `Realiser`, `Oeuvre` |
| Statistique : nombre moyen de messages par jour, global et par usager | Page `/statistiques` | `Commentaire` |
| Ajout du client 1 : films par acteur et par genre, tri décroissant | `/statistiques` et top 10 de l'accueil | vue `nb_films_par_acteur_genre` |
| Ajout du client 2 : commentaires et œuvres distinctes par utilisateur | `/statistiques` et top 10 de l'accueil | vue `stats_commentaires_par_utilisateur` |
| Ajout du client 3 : moyenne de commentaires par genre | `/statistiques` et top 10 de l'accueil | vue `moy_commentaires_par_utilisateur_genre` |

## Points à interpréter
- « Better Call Saul est la suite au niveau des dates » : le site enregistre le lien et son type, et l'ordre chronologique se lit sur les deux dates de parution. Il n'y a pas de page qui trie les œuvres liées par date.
- « Photos associées à un film ou une série » : une photo appartient soit à une personne, soit à une œuvre (`CHECK` en OU exclusif). Une photo d'un acteur dans un film précis n'est pas représentée en tant que telle.
- Le sujet ne dit pas comment on devient modérateur : choix de conception, un compte super admin (voir `super_admin.md`).
