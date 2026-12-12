# Typage des lignes de la base avec NamedTuple

- `db.py` utilise `NamedTupleCursor`, donc à l'exécution `fetchone()` renvoie un tuple nommé (`utilisateur.pseudo`). Mais l'éditeur (Pyright) le voit comme un simple `tuple` et souligne `utilisateur.pseudo`.
- On déclare donc une classe qui étend `NamedTuple`, par exemple `Utilisateur(NamedTuple)`, avec un champ typé par colonne de la table.
- Les fonctions de `queries/` qui renvoient une ligne sont typées : `def trouver_par_pseudo(pseudo) -> Utilisateur | None`.
- Valeur de retour : `None` si aucune ligne, sinon `Utilisateur(*ligne)`. Le `*` déplie le tuple en arguments, par position : le `SELECT` liste donc les colonnes explicitement, dans le même ordre que les champs de la classe (pas de `SELECT *`).
- Contrepartie : ajouter une colonne à la table demande de la mettre aussi dans la classe et dans le `SELECT`.
