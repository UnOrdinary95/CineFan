# Commentaires

## Commenter un film ou une saison
- Route : `/oeuvres/<int:id_oeuvre>/commenter` (POST).
- Formulaire : champ `texte` + éventuellement `id_saison` caché.
- Logique :
  - Si `id_saison` présent : `INSERT INTO Commentaire (texte, id_utilisateur, id_saison)`.
  - Sinon : `INSERT INTO Commentaire (texte, id_utilisateur, id_film)`.
- Contrainte : `UNIQUE (id_utilisateur, id_film)` et `UNIQUE (id_utilisateur, id_saison)` -> un utilisateur ne peut commenter qu'une fois par volet. `UniqueViolation` géré.

## Affichage des commentaires par volet
- Pour un film : `SELECT c.id_commentaire, c.texte, c.date_publication, c.id_utilisateur, u.pseudo FROM Commentaire c JOIN Utilisateur u ON u.id_utilisateur = c.id_utilisateur WHERE c.id_film = %s ORDER BY c.date_publication DESC`.
- Pour une série : on boucle sur `fiche.saisons` et on fait la même requête avec `c.id_saison = %s`.
- Template : section commentaires de `oeuvre_fiche.html`.

## Supprimer son propre commentaire
- Route : `/commentaires/<int:id_commentaire>/supprimer` (POST).
- Requête : `DELETE FROM Commentaire WHERE id_commentaire = %s`.
- Le bouton n'apparaît dans le template que si `session['id_utilisateur'] == c.id_utilisateur`. Le modérateur peut supprimer n'importe quel commentaire depuis son panneau (section 6 du TODO).
## Suppression par un modérateur
- Sur la fiche d'une œuvre, chaque commentaire (film, ou saison d'une série) a un bouton de suppression pour son auteur (« Supprimer mon commentaire ») et pour les modérateurs (« Supprimer (modération) », sur ceux des autres). Le partiel `_bouton_suppression_commentaire.html` est inclus aux deux endroits.
- La route `/commentaires/<id>/supprimer` est la même pour les deux cas : elle exige d'être connecté, mais ne compare pas l'auteur côté serveur. Le bouton n'apparaît que pour l'auteur ou un modérateur.
