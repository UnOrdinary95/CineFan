# flash()

- `flash("message", "catégorie")` permet au backend de laisser un message à l'utilisateur : erreur de saisie, confirmation d'une action (« Inscription réussie. », « Ce pseudo est déjà utilisé. »).
- Le message est stocké dans la session (cookie signé par `app.secret_key`, indispensable pour que `flash` fonctionne).
- `get_flashed_messages(with_categories=true)` dans `base.html` le lit et l'affiche, puis il est effacé : il ne s'affiche qu'une fois.
- Intérêt principal : le message survit à un `redirect`. Après un succès on redirige (pour qu'un F5 ne renvoie pas le formulaire), et sans la session le message serait perdu.
- La catégorie (`success`, `danger`) devient une classe CSS, pour colorer le message plus tard.
- Pour une simple erreur de formulaire sans redirection, on pourrait aussi passer le message en variable à `render_template` : `flash` n'est pas obligatoire dans ce cas, mais il garde un seul endroit d'affichage (`base.html`).
- `flash` n'est pas dans le cours (qui montre seulement `session`) : écart justifié par le retour utilisateur après une redirection.
