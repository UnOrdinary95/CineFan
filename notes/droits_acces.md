# Droits d'accès selon le type d'utilisateur

| Fonctionnalité | Visiteur | Utilisateur | Modérateur | Super admin |
| --- | --- | --- | --- | --- |
| Voir l'accueil, les œuvres, les genres, les fiches de personnes, les profils, les statistiques, et rechercher | oui | oui | oui | non |
| S'inscrire, se connecter | oui | non (déjà connecté) | non (déjà connecté) | se connecte par la page de connexion, avec les identifiants du `.env` |
| Se déconnecter | non | oui | oui | oui |
| Ajouter une œuvre, une personne, une saison, une saga, un lien suite ou spin-off | non | oui | oui | non |
| Ajouter un acteur au casting, un réalisateur, une photo | non | oui | oui | non |
| Commenter, ajouter ou retirer un favori | non | oui | oui | non |
| Supprimer son propre commentaire | non | oui | oui | non |
| Supprimer le commentaire d'un autre utilisateur | non | non | oui | non |
| Modifier ou supprimer une œuvre (et ses saisons) | non | non | oui | non |
| Modifier ou supprimer une personne | non | non | oui | non |
| Bannir ou débannir un utilisateur (panneau `/moderation`) | non | non | oui, sauf les modérateurs | non |
| Promouvoir ou rétrograder un modérateur (panneau `/admin`) | non | non | non | oui |

## Règles
- **Visiteur** : non connecté. Une page réservée le renvoie vers la connexion.
- **Utilisateur** : compte de la table `Utilisateur`, ni modérateur ni banni.
- **Modérateur** : utilisateur dont `est_moderateur` est vrai. Il ne peut ni bannir ni se bannir lui-même, et ne peut pas être rétrogradé par un autre modérateur : la liste du panneau de modération exclut les modérateurs.
- **Banni** : il ne peut plus se connecter, et un compte déjà connecté est déconnecté à la requête suivante.
- **Super admin** : compte hors de la table `Utilisateur`, défini par `SUPER_ADMIN_PSEUDO` et `SUPER_ADMIN_MOT_DE_PASSE` dans le `.env`. Il n'a accès qu'à son panneau : toute autre page le renvoie vers `/admin`, sauf la déconnexion et les fichiers statiques.
- Le statut de modérateur et le bannissement sont relus dans la base à chaque requête (`verifier_compte`, `main.py`) : une promotion ou un bannissement s'applique tout de suite, sans déconnexion.
- En-tête : « Statistiques » et la recherche pour tous sauf le super admin ; le lien « Modération » seulement pour les modérateurs.
