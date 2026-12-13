from decimal import Decimal
from typing import NamedTuple

import db


class FilmsActeurGenre(NamedTuple):
    prenom: str
    nom: str
    genre: str
    nb_films: int


class MoyenneGenre(NamedTuple):
    genre: str
    moyenne: Decimal


def films_par_acteur_genre(limite=None) -> list[FilmsActeurGenre]:
    requete = (
        "SELECT p.prenom, p.nom, g.libelle AS genre, v.nb_films "
        "FROM nb_films_par_acteur_genre v "
        "JOIN Personne p ON p.id_personne = v.id_personne "
        "JOIN Genre g ON g.id_genre = v.id_genre "
        "ORDER BY v.nb_films DESC, p.nom, p.prenom, g.libelle"
    )
    parametres = []
    if limite is not None:
        requete += " LIMIT %s"
        parametres.append(limite)
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(requete, parametres)
        return [FilmsActeurGenre(*ligne) for ligne in cur.fetchall()]


def moyenne_commentaires_par_genre(limite=None) -> list[MoyenneGenre]:
    requete = (
        "SELECT g.libelle AS genre, ROUND(v.moy_commentaires, 2) AS moyenne "  # ROUND pour arrondir à 2 chiffres après la virgule
        "FROM moy_commentaires_par_utilisateur_genre v "
        "JOIN Genre g ON g.id_genre = v.id_genre "
        "ORDER BY v.moy_commentaires DESC, g.libelle"
    )
    parametres = []
    if limite is not None:
        requete += " LIMIT %s"
        parametres.append(limite)
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(requete, parametres)
        return [MoyenneGenre(*ligne) for ligne in cur.fetchall()]
