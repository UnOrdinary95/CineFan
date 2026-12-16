# Profil public

## Page profil public
- Route : `/profils/<int:id_utilisateur>` (blueprint `profils`).
- Requêtes :
  - Infos utilisateur : `utilisateur_queries.trouver(id_utilisateur)` (nouvelle fonction ajoutée, `SELECT id_utilisateur, pseudo, email, mot_de_passe, est_moderateur, est_banni FROM Utilisateur WHERE id_utilisateur = %s`).
  - Favoris (`profil_queries.favoris_utilisateur`) : `SELECT o.id_oeuvre, o.titre, o.date_parution FROM Apprecier a JOIN Oeuvre o ON o.id_oeuvre = a.id_oeuvre WHERE a.id_utilisateur = %s ORDER BY o.titre`.
  - Commentaires (`profil_queries.commentaires_utilisateur`) : requête avec `COALESCE(o.id_oeuvre, s.id_serie)` et `COALESCE(o.titre, so.titre)` pour afficher soit le film soit la série + le numéro de saison :
    ```sql
    SELECT c.id_commentaire, c.texte, c.date_publication,
           COALESCE(o.id_oeuvre, s.id_serie) AS id_oeuvre,
           COALESCE(o.titre, so.titre) AS titre,
           s.numero
    FROM Commentaire c
    LEFT JOIN Oeuvre o ON o.id_oeuvre = c.id_film
    LEFT JOIN Saison s ON s.id_saison = c.id_saison
    LEFT JOIN Oeuvre so ON so.id_oeuvre = s.id_serie
    WHERE c.id_utilisateur = %s
    ORDER BY c.date_publication DESC
    ```
- Template : `profil_public.html` (extends `base.html`).
- Accès : lien sur le pseudo dans la navbar (`base.html`), et sur les pseudos dans les commentaires.