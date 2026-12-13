# Modération : bannir et débannir (routes/moderation_route.py)

- Panneau `/moderation`, réservé aux modérateurs (`moderateur_requis`), construit comme le panneau du super admin : recherche par pseudo (`ILIKE`, voir `motif_recherche.md`) et bouton Bannir ou Débannir par ligne. Un lien « Modération » apparaît dans l'en-tête pour les modérateurs.
- Un modérateur ne peut pas bannir un autre modérateur, ni se bannir lui-même : la liste exclut les modérateurs (`lister(sans_moderateurs=True)`) et l'`UPDATE` de `definir_banni` porte `AND NOT est_moderateur`. La règle tient donc aussi côté base.
- Rétrograder un modérateur reste réservé au super admin (voir `super_admin.md`).
- Bannissement vérifié à chaque requête : un `before_request` (`verifier_compte`, `main.py`) relit `est_moderateur` et `est_banni` dans la base pour tout utilisateur connecté. Un compte banni est déconnecté (`session.clear()`) et renvoyé vers la connexion avec un message. Le bannissement s'applique donc dès la requête suivante, même pour une session déjà ouverte. Sans ce hook, il ne jouerait qu'à la prochaine connexion.
- Le résultat est rangé dans `g.est_moderateur`, objet de Flask qui ne vit que le temps d'une requête et qui est lisible dans les templates. Une seule requête SQL par page suffit : `moderateur_requis`, la fiche d'une œuvre et l'en-tête lisent `g` sans interroger la base. Les fichiers statiques sont exclus du contrôle.
- Limite : le contrôle ajoute une requête SQL par page pour les utilisateurs connectés. Acceptable à cette échelle.
