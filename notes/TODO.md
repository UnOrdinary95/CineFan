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
| Inscription : formulaire POST, validation des champs et des tailles côté serveur, hachage bcrypt, anti-doublon pseudo/email | UnOrdinary |
| Connexion et déconnexion : session, refus des comptes bannis, message identique pour pseudo inconnu et mauvais mot de passe | UnOrdinary |
| Messages `flash` et en-tête selon l'état de connexion | UnOrdinary |
| `.env`, `.env.example`, `SECRET_KEY` et `python-dotenv` | UnOrdinary |
| Typage des lignes de la base (`NamedTuple`) | UnOrdinary |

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
| Passer `app.py` en blueprints (`auth`, `oeuvres`) et déplacer le SQL dans `queries/` | UnOrdinary | en partie | Fait pour `auth` (inscription, connexion, déconnexion). Reste `oeuvres`. |
| Adapter au `NamedTupleCursor` et à l'autocommit désactivé | UnOrdinary | en partie | Fait pour l'authentification. Reste les œuvres, les commentaires et la modération. |
| Corriger `connect()` non défini dans les `except UniqueViolation` | UnOrdinary | oui | Code réécrit : la route n'appelle plus `connect()` directement. |
| Ajouter `passlib` et `bcrypt` à `requirements.txt`, vérifier leur compatibilité | UnOrdinary | oui | Testé avec passlib 1.9.6 et bcrypt 5.1.0. `python-dotenv` ajouté aussi. |
| `secret_key` hors du code en clair, retirer `debug=True` | UnOrdinary | oui | `SECRET_KEY` lue dans `.env` (voir `README.md`). Plus de `debug=True`. |
| Intégrer les données MCU dans `dump.sql` (sans le `TRUNCATE`) et corriger les chemins des affiches | UnOrdinary | non | |
| Remplacer les faux mots de passe du dump par de vrais hashs bcrypt | UnOrdinary | non | |
| Relire la version migrée de son code | Olredytaken | non | |

### 2. Templates et ergonomie

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| `base.html` (héritage) : en-tête, navigation, flash, pied de page | UnOrdinary | oui | |
| Navigation sans cul-de-sac, aucun identifiant à saisir dans une URL | UnOrdinary | non | À faire au fur et à mesure de chaque page, puis à vérifier sur tout le site à la toute fin. |
| Pages d'erreur 404 (œuvre, personne, utilisateur introuvable) | UnOrdinary | oui | |

### 3. Œuvres, volets, genres (partie de référence)

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| Recherche d'œuvre par titre (formulaire GET) | UnOrdinary | non | |
| Filtre ou navigation par genre | UnOrdinary | non | |
| Fiche œuvre : type, genres, réalisateurs, saga, liens suite/spin-off | UnOrdinary | non | |
| Fiche série (saisons et dates) et fiche saga (films par date) | UnOrdinary | non | |
| Création d'une œuvre (film ou série) avec ses genres, en une transaction | UnOrdinary | non | |
| Ajout d'une saison à une série, d'un film à une saga | UnOrdinary | non | |
| Saisie d'un lien suite / spin-off entre deux œuvres | UnOrdinary | non | |
| Anti-doublon à la création (titre + date) avec message clair | UnOrdinary | non | |

### 4. Personnes (acteurs / réalisateurs)

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| Fiche personne : filmographie (acteur et réalisateur), photos | Olredytaken | non | |
| Création d'une fiche personne avec anti-doublon | Olredytaken | non | |
| Ajout au casting (personnage, interprétation ou doublage) | Olredytaken | non | |
| Ajout d'un réalisateur à une œuvre | Olredytaken | non | |
| Ajout de photos liées à une personne ou à une œuvre | Olredytaken | non | |

### 5. Commentaires et favoris

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| Commenter une saison (le prototype ne gère que les films) | Olredytaken | non | |
| Afficher les commentaires par volet (film ou saison) | Olredytaken | non | |
| Ajouter / retirer une œuvre des favoris | Olredytaken | non | |
| Page profil publique : favoris et commentaires | Olredytaken | non | |

### 6. Modération

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| Panneau de modération migré (bannir/débannir, supprimer un commentaire) | UnOrdinary | non | |
| Modifier le synopsis d'une œuvre | UnOrdinary | non | |
| Vérifier le bannissement à chaque requête, pas seulement à la connexion | UnOrdinary | non | |
| Supprimer un commentaire depuis la fiche de l'œuvre | UnOrdinary | non | |

### 7. Statistiques

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| Nombre d'œuvres par réalisateur | Olredytaken | non | |
| Nombre moyen de messages par jour, global et par utilisateur | Olredytaken | non | |
| Indicateur 1 : films par acteur et par genre (sortir le `ORDER BY` de la vue) | UnOrdinary | non | |
| Indicateur 2 : commentaires et œuvres distinctes par utilisateur | Olredytaken | non | |
| Indicateur 3 : moyenne de commentaires par utilisateur et par genre | UnOrdinary | non | |
| Page statistiques avec noms au lieu des identifiants | UnOrdinary | non | |

### 8. Base de données

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| Compléter les données (séries, spin-off, coréalisation, acteur réalisateur, changement de personnage, doublage) | UnOrdinary | non | |
| Documenter les limites du modèle (casting par saison, œuvre à la fois film et série) | UnOrdinary | en partie | Documenté dans `notes/limite_casting_saison.md`. Reste à empêcher côté site qu'une œuvre soit à la fois film et série. |
| Produire le `dump.sql` final | UnOrdinary | non | |

### 9. À la fin, quand toutes les fonctionnalités sont faites

| Tâche | Responsable | Fait | Note |
| --- | --- | --- | --- |
| Feuille CSS commune dans `static/` (supprimer les styles inline) | UnOrdinary | non | |
