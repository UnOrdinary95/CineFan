# Unicité des personnes et des œuvres

- **Principe** : l'unicité est garantie par la base de données (contrainte `UNIQUE`), pas par le code. Le code tente l'insertion et attrape `psycopg2.errors.UniqueViolation` pour afficher un message lisible. Aucune insertion ne peut donc contourner la règle.
- **Personnes** : `UNIQUE(nom, prenom, naissance)`. La date de naissance distingue les homonymes. `personne_queries.creer` renvoie `None` en cas de doublon, et la route affiche « existe déjà dans la base ».
- **Œuvres** : `UNIQUE(titre, date_parution)`. La création (en une transaction avec le film ou la série, ses genres et la saison 1) et la modification attrapent la même erreur : en cas de doublon, rien n'est enregistré.
- **Date obligatoire** : en SQL, deux `NULL` sont considérés comme différents. Sans date, deux œuvres de même titre passeraient la contrainte : le champ `date_parution` est donc obligatoire dans le formulaire.
- **Sans contrainte en base** : les sagas (`saga_queries`) et les personnages (`personne_queries.ajouter_casting`) sont vérifiés dans le code, sans tenir compte de la casse (`LOWER(titre) = LOWER(%s)`). Limite : cette vérification ne protège pas de deux créations simultanées.
- **Autres unicités du modèle** : `pseudo` et `email` des utilisateurs, `libelle` des genres, `(id_serie, numero)` des saisons, un commentaire par utilisateur et par volet.
