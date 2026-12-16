# TODO CinéFan

Binôme : `UnOrdinary` et `Olredytaken`.
Objectif : chacun touche à plusieurs parties du projet, sans viser du 50/50 partout.
UnOrdinary pose les patterns d'implémentation sur les parties de référence (utilisateurs, œuvres, base),
Olredytaken s'en inspire pour les parties du même type (personnes, commentaires, favoris).

## Fait

### Mise en place du projet

| Tâche | Auteur |
| --- | --- |
| venv, `requirements.txt`, ruff et djlint (`pyproject.toml`) | UnOrdinary |
| `Makefile` (setup, run, format, lint, db-up, db-down, db-reset, db-psql) | UnOrdinary |
| PostgreSQL 17 sous Docker (`compose.yml`, port 5433, chargement de `dump.sql`) | UnOrdinary |
| `db.py` (NamedTupleCursor) | UnOrdinary |
| Structure `routes/` (blueprints) et `queries/`, première route `accueil` | UnOrdinary |
| `README.md`, `.gitignore`, dépôt GitHub privé | UnOrdinary |

### Authentification (migrée du prototype)

| Tâche | Auteur |
| --- | --- |
| Inscription : formulaire POST, validation des champs vides et des tailles côté serveur (pseudo, email, mot de passe), hachage bcrypt, anti-doublon pseudo/email | UnOrdinary |
| Connexion et déconnexion : session, refus des comptes bannis, message identique pour pseudo inconnu et mauvais mot de passe | UnOrdinary |
| Messages `flash` et en-tête selon l'état de connexion | UnOrdinary |
| `.env`, `.env.example`, `SECRET_KEY` et `python-dotenv` | UnOrdinary |
| Typage des lignes de la base (`NamedTuple`) | UnOrdinary |

### Données et documentation

| Tâche | Auteur |
| --- | --- |
| Casting et réalisation par saison (`id_film` / `id_saison` en OU exclusif) | UnOrdinary |
| Jeu de données : 28 œuvres, 36 personnes, 112 lignes de casting, vérifié sur Wikidata et Wikipédia | UnOrdinary |
| Images 400x600 (affiches et portraits) | UnOrdinary |
| Notes de documentation dans `notes/` | UnOrdinary |

### Prototype (`private/projet_binome_copie/`, à migrer : voir section 1)

| Tâche | Auteur |
| --- | --- |
| Inscription avec hachage bcrypt (passlib) | Olredytaken |
| Connexion, déconnexion, refus des comptes bannis, sessions | Olredytaken |
| Décorateur `moderator_required` | Olredytaken |
| Panneau de modération : bannir/débannir, supprimer un commentaire | Olredytaken |
| Accueil : liste des œuvres avec lien vers la fiche | Olredytaken |
| Fiche œuvre : affiche, synopsis, casting, commentaires | Olredytaken |
| Ajout d'un commentaire sur un film (POST) | Olredytaken |
| Messages flash (succès / erreur) | Olredytaken |
| Données MCU (films, saga, acteurs, personnages, casting) et affiches dans `static/poster/` | Olredytaken |

## À faire

### 1. Migration du prototype

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| Passer `app.py` en blueprints (`auth`, `oeuvres`) et déplacer le SQL dans `queries/` | UnOrdinary | oui | Blueprints `auth`, `main`, `genres` et `oeuvres`. Le panneau de modération viendra avec la section 6. |
| Adapter au `NamedTupleCursor` et à l'autocommit désactivé | UnOrdinary | oui | Authentification, œuvres, modération, personnes, commentaires, favoris et profil (`queries/profil_queries.py`, lignes en `NamedTuple`). |
| Corriger `connect()` non défini dans les `except UniqueViolation` | UnOrdinary | oui | Code réécrit : la route n'appelle plus `connect()` directement. |
| Ajouter `passlib` et `bcrypt` à `requirements.txt`, vérifier leur compatibilité | UnOrdinary | oui | Testé avec passlib 1.9.6 et bcrypt 5.1.0. `python-dotenv` ajouté aussi. |
| `secret_key` hors du code en clair, retirer `debug=True` | UnOrdinary | oui | `SECRET_KEY` lue dans `.env` (voir `README.md`). Plus de `debug=True`. |
| Intégrer les données MCU dans `dump.sql` (sans le `TRUNCATE`) et corriger les chemins des affiches | UnOrdinary | oui | 21 films du binôme, avec affiches recadrées en 400x600, réalisateurs, casting et saga. Insertions réécrites pour le schéma actuel (`id_film`, `id_saison`). |
| Remplacer les faux mots de passe du dump par de vrais hashs bcrypt | UnOrdinary | oui | Hashs bcrypt posés pour alice, john et chloe (mot de passe = pseudo). `verifier` renvoie `False` pour un hash invalide au lieu de planter (erreur 500). |
| Relire la version migrée de son code | Olredytaken | oui | Relue par Olredytaken après la migration. |

### 2. Templates et ergonomie

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| `base.html` (héritage) : en-tête, navigation, flash, pied de page | UnOrdinary | oui | |
| Navigation sans cul-de-sac, aucun identifiant à saisir dans une URL | UnOrdinary | oui | Vérifié en parcourant le site uniquement par les liens, comme visiteur, utilisateur et modérateur (337 pages visitées) : aucune page sans lien vers l'accueil, aucun lien mort, et toutes les pages atteignables sans taper d'URL (hors pages réservées au rôle). |
| Pages d'erreur 404 (œuvre, personne, utilisateur introuvable) | UnOrdinary | oui | |

### 3. Œuvres, volets, genres (partie de référence)

Cette partie couvre la création et la lecture. La modification et la suppression d'une œuvre sont réservées aux modérateurs : voir la section 6.

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| Recherche d'œuvre par titre (formulaire GET) | UnOrdinary | oui | Accueil et page d'un genre (`?q=`), insensible à la casse, sans pagination. |
| Filtre ou navigation par genre | UnOrdinary | oui | Liste des genres sur l'accueil, page `/genres/<id>` avec couvertures. |
| Fiche œuvre : type, genres, réalisateurs, saga, liens suite/spin-off | UnOrdinary | oui | Réalisateurs et auteur sans lien (liens : tâches d'Olredytaken). |
| Fiche série (saisons et dates) et fiche saga (films par date) | UnOrdinary | oui | Saisons avec date du premier épisode ; autres films de la saga sur la fiche d'un film. |
| Création d'une œuvre (film ou série) avec ses genres, en une transaction | UnOrdinary | oui | Une transaction : Oeuvre, Film ou Serie, Classer, et la saison 1 d'une série (date du premier épisode = date de parution). Genres choisis dans la base. |
| Ajout d'une saison à une série, d'un film à une saga | UnOrdinary | oui | Le numéro de la saison est calculé (dernier numéro + 1), pas saisi. Nouvelle saga possible depuis la fiche. Rattacher un film à une saga est un UPDATE de `Film.id_saga`. |
| Saisie d'un lien suite / spin-off entre deux œuvres | UnOrdinary | oui | Menu déroulant de toutes les œuvres ; refusé si l'œuvre a déjà une origine ou en cas de lien circulaire direct. |
| Anti-doublon à la création (titre + date) avec message clair | UnOrdinary | oui | `UNIQUE (titre, date_parution)` + `flash`. Date obligatoire (un `NULL` échapperait à l'unicité). Saga : vérification dans la route, sans contrainte en base. |

### 4. Personnes (acteurs / réalisateurs)

Cette partie couvre la création et la lecture. La modification et la suppression d'une personne sont réservées aux modérateurs : voir la section 6.

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| Fiche personne : filmographie (acteur et réalisateur), photos | Olredytaken | oui | Filmographie, photo de couverture et galerie des autres photos. Requêtes en `NamedTuple`. |
| Création d'une fiche personne avec anti-doublon | Olredytaken | oui | Anti-doublon par `UNIQUE (nom, prenom, naissance)`. Liens depuis l'accueil et depuis les pages d'ajout au casting et de réalisateur. |
| Ajout au casting (personnage, interprétation ou doublage) | Olredytaken | oui | Le personnage est créé depuis le champ texte, sans tenir compte de la casse. Pour une série, la saison se choisit dans le formulaire. Limite : un même acteur et un même personnage ne peuvent pas être en interprétation et en doublage. |
| Ajout d'un réalisateur à une œuvre | Olredytaken | oui | Choix dans les personnes existantes, avec la saison pour une série. |
| Ajout de photos liées à une personne ou à une œuvre | Olredytaken | oui | Envoi d'un fichier (JPEG, PNG, WebP, 5 Mo) depuis la fiche d'une œuvre ou d'une personne, avec légende et case « couverture » qui remplace l'actuelle. Voir `notes/photos.md`. |

### 5. Commentaires et favoris

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| Commenter une saison (le prototype ne gère que les films) | Olredytaken | oui | Route `/oeuvres/<id>/commenter`, un commentaire par volet (doublon refusé). |
| Afficher les commentaires par volet (film ou saison) | Olredytaken | oui | Film : une liste. Série : une liste par saison. |
| Supprimer son propre commentaire (DELETE) | Olredytaken | oui | Le bouton n'apparaît que pour l'auteur. La route vérifie seulement la connexion, sans contrôle de l'auteur côté serveur (accepté par la règle du projet sur les requêtes forgées). Le modérateur peut supprimer n'importe lequel : voir la section 6. |
| Ajouter / retirer une œuvre des favoris | Olredytaken | oui | Bouton unique (bascule), compteur de favoris sur la fiche. |
| Page profil publique : favoris et commentaires | Olredytaken | oui | Page `/profils/<id>`, liée depuis le pseudo de l'en-tête et ceux des commentaires. Le template lit les lignes par indice (`f[0]`, `c[3]`), et `queries/profil_queries.py` est vide. |

### 6. Modération

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| Panneau de modération migré (bannir/débannir) | UnOrdinary | oui | Panneau `/moderation` avec recherche par pseudo. Les modérateurs sont exclus de la liste. Voir `notes/moderation.md`. |
| Compte super admin : créer et rétrograder des modérateurs | UnOrdinary | oui | Voir `notes/super_admin.md`. Panneau `/admin` avec recherche par pseudo, `before_request` qui enferme le super admin. |
| Modifier une fiche d'œuvre : titre, date, genres, synopsis, saisons, saga, lien (UPDATE) | UnOrdinary | oui | Réservé aux modérateurs, page `/oeuvres/<id>/modification`. Le type film ou série n'est pas modifiable (le casting, les commentaires et les saisons y sont rattachés). Saisons modifiables et supprimables sur la même page. |
| Modifier une fiche de personne : nom, prénom, naissance (UPDATE) | UnOrdinary | oui | Réservé aux modérateurs, page `/personnes/<id>/modification` (formulaire partagé avec la création, anti-doublon `UNIQUE (nom, prenom, naissance)`). |
| Supprimer une personne (DELETE) | UnOrdinary | oui | Réservé aux modérateurs, avec page de confirmation (rôles, réalisations et photos supprimés en cascade). Les personnages joués restent dans `Personnage`. |
| Supprimer une œuvre (DELETE) | UnOrdinary | oui | Réservé aux modérateurs, avec page de confirmation. Les œuvres dérivées sont détachées avant le `DELETE` : voir `notes/suppression_oeuvre.md`. |
| Vérifier le bannissement à chaque requête, pas seulement à la connexion | UnOrdinary | oui | `before_request` `verifier_compte` : relit le statut et le rôle dans la base à chaque requête, déconnecte un compte banni, expose `g.est_moderateur`. |
| Supprimer un commentaire quel que soit son auteur, depuis la fiche de l'œuvre (DELETE) | UnOrdinary | oui | Bouton « Supprimer (modération) » sur chaque commentaire de la fiche de l'œuvre, pour les modérateurs ; l'auteur garde « Supprimer mon commentaire ». Route d'Olredytaken réutilisée. |

### 7. Statistiques

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| Nombre d'œuvres par réalisateur | Olredytaken | oui | |
| Nombre moyen de messages par jour, global et par utilisateur | Olredytaken | oui | Nombre de commentaires divisé par le nombre de jours depuis le premier commentaire. Voir `notes/statistiques.md`. |
| Indicateur 1 : films par acteur et par genre (sortir le `ORDER BY` de la vue) | UnOrdinary | oui | Le tri est fait par la requête qui lit la vue. Voir `notes/statistiques.md`. |
| Indicateur 2 : commentaires et œuvres distinctes par utilisateur | Olredytaken | oui | |
| Indicateur 3 : moyenne de commentaires par utilisateur et par genre | UnOrdinary | oui | |
| Page statistiques avec noms au lieu des identifiants | UnOrdinary | oui | Page `/statistiques` et top 10 sur l'accueil. Olredytaken ajoute ses statistiques en suivant le modèle (requête, partiel `_stat_*.html`, `include`). |

### 8. Base de données

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| Compléter les données (séries, spin-off, coréalisation, acteur réalisateur, changement de personnage, doublage) | UnOrdinary | oui | Séries (Breaking Bad, Better Call Saul, TWD, Kaamelott, What If...?), films d'animation avec doublage, spin-off, coréalisation, acteur-réalisateur. Reste à tester les cas de la partie 4. |
| Documenter les limites du modèle (casting par saison, œuvre à la fois film et série) | UnOrdinary | oui | Documenté dans `notes/limites.md`. Le site ne crée jamais une œuvre à la fois film et série ; la base ne l'interdit pas (limite à citer dans le rapport). |
| Produire le `dump.sql` final | UnOrdinary | oui | Version actuelle considérée comme finale. |

### 9. À la fin, quand toutes les fonctionnalités sont faites

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| Feuille CSS commune dans `static/` (supprimer les styles inline) | UnOrdinary | oui | `static/css/style.css` ; aucun style inline restant dans les templates. |
