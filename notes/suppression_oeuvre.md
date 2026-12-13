# Suppression d'une œuvre (queries/oeuvre_queries.py, `supprimer`)

- Un `DELETE FROM Oeuvre` supprime en cascade (`ON DELETE CASCADE`) le film ou la série, les saisons, les genres (`Classer`), les photos, les favoris, les commentaires, le casting et les réalisations.
- Blocage : `id_oeuvre_origine` (suite ou spin-off) n'a pas de `ON DELETE`, donc PostgreSQL applique `NO ACTION`. Supprimer une œuvre dont d'autres sont issues (Breaking Bad, origine de Better Call Saul) échoue avec une erreur de clé étrangère.
- `ON DELETE SET NULL` ne règle pas le problème : il ne vide que `id_oeuvre_origine`, alors que le `CHECK ((id_oeuvre_origine IS NULL) = (type_lien IS NULL))` exige que `type_lien` soit vidé en même temps. La forme `SET NULL (colonnes)` de PostgreSQL 15+ ne peut viser que des colonnes de la clé étrangère, et `type_lien` n'en fait pas partie.
- Solution : dans la même transaction, un `UPDATE` remet `id_oeuvre_origine` et `type_lien` à `NULL` pour les œuvres dérivées, puis le `DELETE` s'exécute. Si l'un des deux échoue, rien n'est modifié.
- Réservé aux modérateurs, avec une page de confirmation (`GET`) qui liste ce qui disparaît : saisons, commentaires, œuvres dérivées qui perdent leur lien. La suppression se fait en `POST` sur la même URL.
- Limites : les fichiers image restent sur le disque, et une saga devenue vide reste en base.
