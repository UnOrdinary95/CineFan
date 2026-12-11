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

| Tâche | Responsable |
| --- | --- |
| Passer `app.py` en blueprints (`auth`, `oeuvres`) et déplacer le SQL dans `queries/` | UnOrdinary |
| Adapter au `NamedTupleCursor` et à l'autocommit désactivé | UnOrdinary |
| Corriger `connect()` non défini dans les `except UniqueViolation` | UnOrdinary |
| Ajouter `passlib` et `bcrypt` à `requirements.txt`, vérifier leur compatibilité | UnOrdinary |
| `secret_key` hors du code en clair, retirer `debug=True` | UnOrdinary |
| Intégrer les données MCU dans `dump.sql` (sans le `TRUNCATE`) et corriger les chemins des affiches | UnOrdinary |
| Remplacer les faux mots de passe du dump par de vrais hashs bcrypt | UnOrdinary |
| Relire la version migrée de son code | Olredytaken |

### 2. Templates et ergonomie

| Tâche | Responsable |
| --- | --- |
| `base.html` (héritage) : en-tête, navigation, flash, pied de page | UnOrdinary |
| Navigation sans cul-de-sac, aucun identifiant à saisir dans une URL | UnOrdinary |
| Pages d'erreur 404 (œuvre, personne, utilisateur introuvable) | UnOrdinary |

### 3. Œuvres, volets, genres (partie de référence)

| Tâche | Responsable |
| --- | --- |
| Recherche d'œuvre par titre (formulaire GET) | UnOrdinary |
| Filtre ou navigation par genre | UnOrdinary |
| Fiche œuvre : type, genres, réalisateurs, saga, liens suite/spin-off | UnOrdinary |
| Fiche série (saisons et dates) et fiche saga (films par date) | UnOrdinary |
| Création d'une œuvre (film ou série) avec ses genres, en une transaction | UnOrdinary |
| Ajout d'une saison à une série, d'un film à une saga | UnOrdinary |
| Saisie d'un lien suite / spin-off entre deux œuvres | UnOrdinary |
| Anti-doublon à la création (titre + date) avec message clair | UnOrdinary |

### 4. Personnes (acteurs / réalisateurs)

| Tâche | Responsable |
| --- | --- |
| Fiche personne : filmographie (acteur et réalisateur), photos | Olredytaken |
| Création d'une fiche personne avec anti-doublon | Olredytaken |
| Ajout au casting (personnage, interprétation ou doublage) | Olredytaken |
| Ajout d'un réalisateur à une œuvre | Olredytaken |
| Ajout de photos liées à une personne ou à une œuvre | Olredytaken |

### 5. Commentaires et favoris

| Tâche | Responsable |
| --- | --- |
| Commenter une saison (le prototype ne gère que les films) | Olredytaken |
| Afficher les commentaires par volet (film ou saison) | Olredytaken |
| Ajouter / retirer une œuvre des favoris | Olredytaken |
| Page profil publique : favoris et commentaires | Olredytaken |

### 6. Modération

| Tâche | Responsable |
| --- | --- |
| Panneau de modération migré (bannir/débannir, supprimer un commentaire) | UnOrdinary |
| Modifier le synopsis d'une œuvre | UnOrdinary |
| Vérifier le bannissement à chaque requête, pas seulement à la connexion | UnOrdinary |
| Supprimer un commentaire depuis la fiche de l'œuvre | UnOrdinary |

### 7. Statistiques

| Tâche | Responsable |
| --- | --- |
| Nombre d'œuvres par réalisateur | Olredytaken |
| Nombre moyen de messages par jour, global et par utilisateur | Olredytaken |
| Indicateur 1 : films par acteur et par genre (sortir le `ORDER BY` de la vue) | UnOrdinary |
| Indicateur 2 : commentaires et œuvres distinctes par utilisateur | Olredytaken |
| Indicateur 3 : moyenne de commentaires par utilisateur et par genre | UnOrdinary |
| Page statistiques avec noms au lieu des identifiants | UnOrdinary |

### 8. Base de données

| Tâche | Responsable |
| --- | --- |
| Compléter les données (séries, spin-off, coréalisation, acteur réalisateur, changement de personnage, doublage) | UnOrdinary |
| Documenter les limites du modèle (casting par saison, œuvre à la fois film et série) | UnOrdinary |
| Produire le `dump.sql` final | UnOrdinary |

### 9. À la fin, quand toutes les fonctionnalités sont faites

| Tâche | Responsable |
| --- | --- |
| Feuille CSS commune dans `static/` (supprimer les styles inline) | |
