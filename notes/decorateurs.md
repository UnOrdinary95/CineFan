# Décorateurs (utils/decorateurs_utils.py)

- Un décorateur est une fonction qui reçoit une autre fonction (ici une route Flask) et en renvoie une nouvelle qui l'enveloppe, pour ajouter un comportement sans modifier la route.
- Il sert à contrôler l'accès : juste avant d'exécuter la route, on vérifie une condition. Si elle est remplie, on laisse la route s'exécuter ; sinon on la refuse (message `flash` et redirection).
- `connexion_requise` vérifie que l'utilisateur est connecté (`id_utilisateur` présent dans la session, créé par la route de connexion).
- `moderateur_requis` vérifie que l'utilisateur est modérateur grâce à `g.est_moderateur`. Ce rôle est relu dans la base à chaque requête par le `before_request` `verifier_compte` (`main.py`), pas stocké dans la session, pour qu'un changement de droits ou un bannissement s'applique tout de suite (voir `moderation.md`).
- `super_admin_requis` vérifie la présence de `super_admin` dans la session (voir `super_admin.md`).
- Structure : la fonction du décorateur reçoit la route, `enveloppe(*args, **kwargs)` fait la vérification puis appelle la route avec les mêmes arguments, et le décorateur renvoie `enveloppe`.
- `@wraps(fonction)` fait garder à l'enveloppe le nom de la route : sans lui, Flask voit plusieurs routes nommées `enveloppe` et refuse de les enregistrer.
- Usage : `@bp.route(...)` au-dessus, puis le décorateur, pour que Flask enregistre la route déjà protégée.
