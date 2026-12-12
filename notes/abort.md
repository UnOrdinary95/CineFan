# abort()

- `abort(404, description="...")` lève une exception HTTP : la route s'arrête à cette ligne, et on n'écrit donc pas `return abort(...)`.
- Flask transforme l'exception en réponse avec le code d'erreur. Le gestionnaire `@app.errorhandler(404)` de `main.py` lit `erreur.description` et affiche `templates/404.html` avec ce message.
- Une URL qui n'existe pas déclenche le même gestionnaire, avec le message par défaut « Page introuvable. ».
- Dans le projet, `abort(404)` sert quand une ressource demandée n'existe pas : `trouver_ou_404` (`routes/oeuvre_route.py`, « Œuvre introuvable. ») et la route d'un genre (`routes/genre_route.py`, « Genre introuvable. »). Pour une erreur de saisie dans un formulaire, on utilise `flash` à la place.
- Écart au cours : `flask_cm.pdf` (page 14) affiche une page d'erreur avec un code 200. `abort(404)` renvoie le bon code et évite une page d'erreur par type de ressource.
