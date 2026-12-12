# Compte super admin (idée, pas encore implémentée)

- Le sujet ne dit pas comment on devient modérateur. Idée retenue : un compte « super admin » qui sert uniquement à créer ou rétrograder des modérateurs.
- Ce compte n'existe pas dans la table `Utilisateur` : son pseudo et son mot de passe (en clair, sans hash) sont définis dans le `.env`.
- À la connexion, il n'a accès qu'au panneau admin, qui ne contient que la gestion des modérateurs.
- Les modérateurs ne peuvent pas rétrograder ni bannir un autre modérateur.
- À prévoir à l'implémentation : comparer le mot de passe avec `hmac.compare_digest`, et gérer l'absence de `id_utilisateur` pour ce compte dans la session.
