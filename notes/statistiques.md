# Statistiques (queries/stats_queries.py, routes/stats_route.py)

- Le sujet (`CinéFan.pdf`, `ajouts_specs.pdf`) demande les indicateurs, pas de page précise. Les vues SQL du dump (`nb_films_par_acteur_genre`, `moy_commentaires_par_utilisateur_genre`, ...) renvoient des identifiants ; les requêtes de `stats_queries.py` les joignent à `Personne`, `Genre` pour afficher des noms.
- Le tri n'est pas dans les vues (une vue n'a pas à imposer un ordre) mais dans la requête qui les lit : `ORDER BY nb_films DESC`, comme le demande le sujet.
- Les doubles comptages sont évités dans les vues (`COUNT(DISTINCT id_film)`, une ligne par utilisateur et par genre) : un film a plusieurs acteurs et une œuvre plusieurs genres.
- Affichage : page `/statistiques` avec les tableaux complets (le sujet demande « pour chaque acteur et chaque genre »), et un encadré sur l'accueil avec les 10 premières lignes et un lien « Voir tout ». L'encadré est masqué pendant une recherche, pour ne pas exécuter les requêtes pour rien.
- Chaque tableau est un template partiel (`_stat_*.html`) réutilisé par l'accueil et par la page : ajouter une statistique revient à écrire une requête, un partiel et une ligne `include`.
- Le lien « Statistiques » est dans l'en-tête, sauf pour le super admin, qui reste enfermé sur son panneau.
- Nombre moyen de messages par jour : nombre de commentaires divisé par le nombre de jours écoulés depuis le premier commentaire du site (jour du premier commentaire compris). La même durée sert pour le global et pour chaque utilisateur, donc les moyennes par utilisateur s'additionnent pour donner la moyenne globale. Diviser par le nombre de jours où quelqu'un a écrit gonflerait la moyenne.
- Le top 10 de l'accueil comprend aussi le nombre d'œuvres par réalisateur et les commentaires par utilisateur ; la moyenne par jour n'est que sur la page `/statistiques`.
