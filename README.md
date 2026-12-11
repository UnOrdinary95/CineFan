# CinéFan

Site web pour les fans de cinéma.
Projet de bases de données (L2 Informatique, Université Gustave Eiffel), réalisé avec Flask, psycopg2 et PostgreSQL 17.

## Prérequis

- Python 3 et make
- Docker avec le plugin Compose

## Démarrage rapide

```bash
make setup    # crée .venv et installe les dépendances
make db-up    # lance PostgreSQL et charge dump.sql
make run      # lance le serveur Flask
```

La base écoute sur `127.0.0.1:5433` (utilisateur, mot de passe et base : `cinefan`).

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
compose.yml    # conteneur PostgreSQL 17
```
