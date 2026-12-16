# Favoris (Apprecier)

## Ajouter / retirer une œuvre des favoris
- Route : `/oeuvres/<int:id_oeuvre>/favori` (POST, décorateur `connexion_requise`).
- Logique toggle :
  1. `SELECT 1 FROM Apprecier WHERE id_oeuvre = %s AND id_utilisateur = %s`
  2. Si existe : `DELETE FROM Apprecier WHERE id_oeuvre = %s AND id_utilisateur = %s` (retourne False).
  3. Sinon : `INSERT INTO Apprecier (id_oeuvre, id_utilisateur) VALUES (%s, %s)` (retourne True).
- Affichage sur `oeuvre_fiche.html` :
  - Compteur : `SELECT COUNT(*) FROM Apprecier WHERE id_oeuvre = %s`.
  - État : `SELECT 1 ...` pour savoir si l'utilisateur connecté a déjà liké.
- Message flash `success` : « Œuvre ajoutée à vos favoris ! » / « Œuvre retirée de vos favoris. ».