# COALESCE

- `COALESCE(a, b, ...)` renvoie la première valeur qui n'est pas `NULL`. `COALESCE(a, b)` vaut `a` si `a` n'est pas `NULL`, sinon `b`.
- Pourquoi on en a besoin : `Jouer`, `Realiser` et `Commentaire` ont soit `id_film`, soit `id_saison` (OU exclusif, `CHECK ((id_film IS NULL) != (id_saison IS NULL))`), l'autre colonne étant `NULL`. Pour remonter à l'œuvre dans les deux cas, on prend l'identifiant du film s'il existe, sinon la série de la saison.

| Fichier | Ligne | Utilisation |
| --- | --- | --- |
| `queries/personne_queries.py` | 141 | Fiche personne, rôles : `COALESCE(j.id_film, (SELECT id_serie FROM Saison WHERE id_saison = j.id_saison))` donne l'œuvre de chaque rôle |
| `queries/personne_queries.py` | 152 | Fiche personne, réalisations : même principe avec `Realiser` |
| `queries/profil_queries.py` | 34 | Profil, commentaires : `COALESCE(o.id_oeuvre, s.id_serie)` est l'œuvre commentée, que le commentaire porte sur un film ou sur une saison |
| `queries/profil_queries.py` | 35 | Profil, commentaires : `COALESCE(o.titre, so.titre)` est le titre de cette œuvre |
| `queries/stats_queries.py` | 74 | Œuvres par réalisateur : œuvre de chaque réalisation (film ou série de la saison) |
| `queries/stats_queries.py` | 129 | Commentaires par utilisateur : `COUNT(DISTINCT COALESCE(c.id_film, s.id_serie))` compte une série une seule fois, même commentée sur plusieurs saisons (pas de double comptage) |
| `queries/oeuvre_queries.py` | 285 | Ajout d'une saison : `COALESCE(MAX(numero), 0) + 1`. Sans saison, `MAX` renvoie `NULL` : `COALESCE` le remplace par 0, donc la première saison est la 1 |

- `dump.sql` n'en utilise aucun : les vues passent par des `LEFT JOIN`.
