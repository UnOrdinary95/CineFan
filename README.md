<p align="center">
  <img src="static/img/cinefan-icon.svg" alt="Icône CinéFan" width="100">
</p>

<h1 align="center">CinéFan</h1>

<p align="center">Site web pour les fans de cinéma.</p>
<p align="center">Projet de bases de données (L2 Informatique, Université Gustave Eiffel), réalisé avec Flask, psycopg2 et PostgreSQL 17.</p>

## Prérequis

- Git, Python 3 et make
- Docker avec le plugin Compose

## Démarrage rapide

```bash
git clone https://github.com/UnOrdinary95/CineFan.git
cd CineFan
make setup                  # crée .venv et installe les dépendances
cp .env.example .env        # puis renseigner SECRET_KEY (voir Configuration)
make db-up                  # lance PostgreSQL et charge dump.sql
make run                    # lance le serveur Flask (ou make watch, avec rechargement automatique)
```

La base écoute sur `127.0.0.1:5433` (utilisateur, mot de passe et base : `cinefan`).

## Comptes de test

Le `dump.sql` crée trois comptes dont le mot de passe est le pseudo :

| Pseudo  | Mot de passe | Rôle                    |
| ------- | ------------ | ----------------------- |
| `alice` | `alice`      | modératrice             |
| `john`  | `john`       | utilisateur banni       |
| `chloe` | `chloe`      | utilisateur ordinaire   |

## Configuration (.env)

Le fichier `.env` n'est pas versionné : chaque développeur crée le sien à la racine du projet, à partir de `.env.example`.

| Variable     | Rôle                                                                                         |
| ------------ | -------------------------------------------------------------------------------------------- |
| `SECRET_KEY` | Clé qui signe les cookies de session (connexion, messages `flash`). Valeur longue et aléatoire. |
| `SUPER_ADMIN_PSEUDO` | Pseudo du compte super admin (hors base). Valeur absente : compte désactivé. |
| `SUPER_ADMIN_MOT_DE_PASSE` | Mot de passe du super admin, en clair. Valeur absente : compte désactivé. |

Sans `SECRET_KEY`, le site fonctionne mais génère une clé aléatoire à chaque démarrage : toutes les sessions sont perdues à chaque redémarrage du serveur, et avec `make watch` à chaque sauvegarde d'un fichier. Une clé fixe dans le `.env` rend la session persistante.

Pour générer une clé :

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Copier le résultat dans `.env` : `SECRET_KEY=<clé générée>`.

Le `.env` est lu par `make run` comme par `make watch` : `main.py` le charge avec `python-dotenv`. Si ce paquet n'est pas installé, le site démarre quand même, avec une clé aléatoire.

## Commandes du Makefile

| Commande        | Description                                                         |
| --------------- | ------------------------------------------------------------------- |
| `make setup`    | Crée `.venv` et installe `requirements.txt`.                        |
| `make run`      | Lance `main.py` avec le Python du venv.                             |
| `make watch`    | Lance le serveur en mode debug, avec rechargement automatique.      |
| `make format`   | Formate le Python (ruff) et les templates Jinja (djlint).           |
| `make lint`     | Vérifie le Python (ruff) et les templates Jinja (djlint).           |
| `make db-up`    | Lance le conteneur PostgreSQL en arrière-plan.                      |
| `make db-down`  | Arrête le conteneur. Les données restent dans le volume `pgdata`.   |
| `make db-reset` | Supprime le volume et relance la base, ce qui recharge `dump.sql`.  |
| `make db-psql`  | Ouvre un shell `psql` sur la base, dans le conteneur.               |

`dump.sql` n'est chargé que si le volume est vide. Après l'avoir modifié, lance `make db-reset`

## Organisation du projet

```
db.py          # import de psycopg2 et connect()
main.py        # point d'entrée Flask
dump.sql       # schéma, vues et données d'exemple
templates/     # templates Jinja
static/        # fichiers statiques
routes/        # blueprints Flask
queries/       # requêtes SQL
utils/         # fonctions communes : sécurité, fichiers, recherche et décorateurs
compose.yml    # conteneur PostgreSQL 17
```
