# Compte super admin

- Le sujet ne dit pas comment on devient modérateur. Solution retenue : un compte « super admin » qui sert uniquement à promouvoir ou rétrograder des modérateurs.
- Ce compte n'existe pas dans la table `Utilisateur` : son pseudo et son mot de passe (en clair, sans hash) sont lus dans le `.env` (`SUPER_ADMIN_PSEUDO`, `SUPER_ADMIN_MOT_DE_PASSE`). Si une variable est absente, le compte est désactivé. Limite assumée : un mot de passe en clair dans un fichier non versionné, acceptable pour un projet scolaire.
- Connexion : la route vérifie d'abord ces identifiants (simple `==`, suffisant ici). La session reçoit `super_admin` et `pseudo`, sans `id_utilisateur` : les routes protégées par `connexion_requise` lui sont donc refusées.
- Enfermement : un `before_request` global (`main.py`) redirige le super admin vers `/admin` pour toute route hors du panneau, de la déconnexion et des fichiers statiques. Une route oubliée reste bloquée par défaut, sans décorateur à penser à ajouter.
- Protection du panneau : le décorateur `super_admin_requis` refuse l'accès aux autres visiteurs.
- Panneau (`/admin`) : liste des utilisateurs avec recherche par pseudo (`ILIKE`, voir `motif_recherche.md`) et boutons Promouvoir / Rétrograder. Les utilisateurs bannis ne peuvent pas être promus.
- L'inscription refuse le pseudo du super admin, sinon un utilisateur ne pourrait jamais s'y connecter.
- Reste à faire avec le panneau de modération : un modérateur ne peut ni rétrograder ni bannir un autre modérateur.
