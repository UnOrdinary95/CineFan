Mot de passe limité à 72 octets (pas 72 caractères) : bcrypt ignore tout ce qui dépasse, donc la route d'inscription refuse au lieu de tronquer en silence. Source : https://passlib.readthedocs.io/en/stable/lib/passlib.hash.bcrypt.html

`verifier` renvoie `False` si le hash stocké est invalide (passlib lève une `ValueError`, par exemple `UnknownHashError` pour un hash non reconnu), pour que la connexion affiche « Identifiants incorrects » au lieu d'une erreur 500.
