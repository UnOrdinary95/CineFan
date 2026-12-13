from datetime import date
from typing import NamedTuple

import psycopg2.errors

import db
from queries.genre_queries import Genre
from utils.recherche_utils import motif_recherche

COUVERTURES = (
    "WITH couvertures AS ("
    "SELECT id_oeuvre, MIN(id_photo) AS id_photo FROM Photo "
    "WHERE est_couverture GROUP BY id_oeuvre) "
)


class OeuvreCarte(NamedTuple):
    id_oeuvre: int
    titre: str
    date_parution: date | None
    chemin_couverture: str | None


class OeuvreChoix(NamedTuple):
    id_oeuvre: int
    titre: str
    date_parution: date | None


class OeuvreDetail(NamedTuple):
    id_oeuvre: int
    titre: str
    date_parution: date | None
    synopsis: str | None
    id_serie: int | None
    pseudo_auteur: str | None
    id_saga: int | None
    titre_saga: str | None
    chemin_couverture: str | None
    id_origine: int | None
    titre_origine: str | None
    type_lien: str | None

    @property
    def type_oeuvre(self) -> str:
        return "serie" if self.id_serie is not None else "film"


class Personne(NamedTuple):
    id_personne: int
    prenom: str
    nom: str


class Saison(NamedTuple):
    id_saison: int
    numero: int
    date_premiere_episode: date | None


class OeuvreDerivee(NamedTuple):
    id_oeuvre: int
    titre: str
    type_lien: str


class FicheOeuvre(NamedTuple):
    oeuvre: OeuvreDetail
    genres: list[Genre]
    realisateurs: list[Personne]
    saisons: list[Saison]
    films_saga: list[OeuvreCarte]
    derivees: list[OeuvreDerivee]


def lister(recherche=None, id_genre=None) -> list[OeuvreCarte]:
    conditions = []
    parametres = []
    if recherche:
        conditions.append("o.titre ILIKE %s")
        parametres.append(motif_recherche(recherche))
    if id_genre is not None:
        conditions.append(
            "EXISTS (SELECT 1 FROM Classer c "
            "WHERE c.id_oeuvre = o.id_oeuvre AND c.id_genre = %s)"
        )
        parametres.append(id_genre)
    requete = (
        COUVERTURES
        + "SELECT o.id_oeuvre, o.titre, o.date_parution, p.chemin FROM Oeuvre o "
        "LEFT JOIN couvertures cv ON cv.id_oeuvre = o.id_oeuvre "
        "LEFT JOIN Photo p ON p.id_photo = cv.id_photo"
    )
    if conditions:
        requete += " WHERE " + " AND ".join(conditions)
    requete += " ORDER BY o.titre"
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(requete, parametres)
        return [OeuvreCarte(*ligne) for ligne in cur.fetchall()]


def lister_pour_lien(id_oeuvre) -> list[OeuvreChoix]:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id_oeuvre, titre, date_parution "
            "FROM Oeuvre WHERE id_oeuvre <> %s ORDER BY titre",
            (id_oeuvre,),
        )
        return [OeuvreChoix(*ligne) for ligne in cur.fetchall()]


def trouver_fiche(id_oeuvre) -> FicheOeuvre | None:
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                COUVERTURES
                + "SELECT o.id_oeuvre, o.titre, o.date_parution, o.synopsis, "
                "s.id_serie, "
                "u.pseudo AS pseudo_auteur, f.id_saga, sg.titre AS titre_saga, "
                "p.chemin AS chemin_couverture, "
                "o.id_oeuvre_origine AS id_origine, origine.titre AS titre_origine, "
                "o.type_lien "
                "FROM Oeuvre o "
                "LEFT JOIN Utilisateur u ON u.id_utilisateur = o.id_utilisateur "
                "LEFT JOIN Film f ON f.id_film = o.id_oeuvre "
                "LEFT JOIN Serie s ON s.id_serie = o.id_oeuvre "
                "LEFT JOIN Saga sg ON sg.id_saga = f.id_saga "
                "LEFT JOIN Oeuvre origine ON origine.id_oeuvre = o.id_oeuvre_origine "
                "LEFT JOIN couvertures cv ON cv.id_oeuvre = o.id_oeuvre "
                "LEFT JOIN Photo p ON p.id_photo = cv.id_photo "
                "WHERE o.id_oeuvre = %s",
                (id_oeuvre,),
            )
            ligne = cur.fetchone()
            if ligne is None:
                return None
            oeuvre = OeuvreDetail(*ligne)

        with conn.cursor() as cur:
            cur.execute(
                "SELECT g.id_genre, g.libelle FROM Classer c "
                "JOIN Genre g ON g.id_genre = c.id_genre "
                "WHERE c.id_oeuvre = %s ORDER BY g.libelle",
                (id_oeuvre,),
            )
            genres = [Genre(*ligne) for ligne in cur.fetchall()]

        with conn.cursor() as cur:
            cur.execute(
                "SELECT DISTINCT p.id_personne, p.prenom, p.nom FROM Realiser r "
                "JOIN Personne p ON p.id_personne = r.id_personne "
                "LEFT JOIN Saison s ON s.id_saison = r.id_saison "
                "WHERE r.id_film = %s OR s.id_serie = %s ORDER BY p.nom, p.prenom",
                (id_oeuvre, id_oeuvre),
            )
            realisateurs = [Personne(*ligne) for ligne in cur.fetchall()]

        with conn.cursor() as cur:
            cur.execute(
                "SELECT id_saison, numero, date_premiere_episode FROM Saison "
                "WHERE id_serie = %s ORDER BY numero",
                (id_oeuvre,),
            )
            saisons = [Saison(*ligne) for ligne in cur.fetchall()]

        films_saga = []
        if oeuvre.id_saga is not None:
            with conn.cursor() as cur:
                cur.execute(
                    COUVERTURES
                    + "SELECT o.id_oeuvre, o.titre, o.date_parution, p.chemin "
                    "FROM Film f JOIN Oeuvre o ON o.id_oeuvre = f.id_film "
                    "LEFT JOIN couvertures cv ON cv.id_oeuvre = o.id_oeuvre "
                    "LEFT JOIN Photo p ON p.id_photo = cv.id_photo "
                    "WHERE f.id_saga = %s AND f.id_film <> %s "
                    "ORDER BY o.date_parution, o.titre",
                    (oeuvre.id_saga, id_oeuvre),
                )
                films_saga = [OeuvreCarte(*ligne) for ligne in cur.fetchall()]

        with conn.cursor() as cur:
            cur.execute(
                "SELECT id_oeuvre, titre, type_lien FROM Oeuvre "
                "WHERE id_oeuvre_origine = %s ORDER BY date_parution, titre",
                (id_oeuvre,),
            )
            derivees = [OeuvreDerivee(*ligne) for ligne in cur.fetchall()]

    return FicheOeuvre(oeuvre, genres, realisateurs, saisons, films_saga, derivees)


def creer(titre, date_parution, synopsis, type_oeuvre, ids_genres, id_utilisateur):
    try:
        with db.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO Oeuvre (titre, date_parution, synopsis, id_utilisateur) "
                "VALUES (%s, %s, %s, %s) RETURNING id_oeuvre",
                (titre, date_parution, synopsis, id_utilisateur),
            )
            ligne = cur.fetchone()
            if ligne is None:
                return None
            id_oeuvre = ligne[0]
            if type_oeuvre == "serie":
                cur.execute("INSERT INTO Serie (id_serie) VALUES (%s)", (id_oeuvre,))
            else:
                cur.execute("INSERT INTO Film (id_film) VALUES (%s)", (id_oeuvre,))
            for id_genre in ids_genres:
                cur.execute(
                    "INSERT INTO Classer (id_oeuvre, id_genre) VALUES (%s, %s)",
                    (id_oeuvre, id_genre),
                )
    except psycopg2.errors.UniqueViolation:
        return None
    return id_oeuvre


def ajouter_saison(id_serie, numero, date_premiere_episode) -> bool:
    try:
        with db.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO Saison (numero, date_premiere_episode, id_serie) "
                "VALUES (%s, %s, %s)",
                (numero, date_premiere_episode, id_serie),
            )
    except psycopg2.errors.UniqueViolation:
        return False
    return True


def ajouter_lien(id_oeuvre, id_origine, type_lien) -> bool:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE Oeuvre SET id_oeuvre_origine = %s, type_lien = %s "
            "WHERE id_oeuvre = %s AND id_oeuvre_origine IS NULL "
            "AND NOT EXISTS (SELECT 1 FROM Oeuvre WHERE id_oeuvre = %s "
            "AND id_oeuvre_origine = %s)",
            (id_origine, type_lien, id_oeuvre, id_origine, id_oeuvre),
        )
        return cur.rowcount == 1


def lien_circulaire(id_oeuvre, id_origine) -> bool:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT 1 FROM Oeuvre WHERE id_oeuvre = %s AND id_oeuvre_origine = %s",
            (id_origine, id_oeuvre),
        )
        return cur.fetchone() is not None


def modifier(
    id_oeuvre,
    titre,
    date_parution,
    synopsis,
    ids_genres,
    id_saga,
    id_origine,
    type_lien,
    est_film,
) -> bool:
    try:
        with db.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "UPDATE Oeuvre SET titre = %s, date_parution = %s, synopsis = %s, "
                "id_oeuvre_origine = %s, type_lien = %s WHERE id_oeuvre = %s",
                (titre, date_parution, synopsis, id_origine, type_lien, id_oeuvre),
            )
            cur.execute("DELETE FROM Classer WHERE id_oeuvre = %s", (id_oeuvre,))
            for id_genre in ids_genres:
                cur.execute(
                    "INSERT INTO Classer (id_oeuvre, id_genre) VALUES (%s, %s)",
                    (id_oeuvre, id_genre),
                )
            if est_film:
                cur.execute(
                    "UPDATE Film SET id_saga = %s WHERE id_film = %s",
                    (id_saga, id_oeuvre),
                )
    except psycopg2.errors.UniqueViolation:
        return False
    return True


def modifier_saison(id_serie, id_saison, numero, date_premiere_episode) -> bool:
    try:
        with db.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "UPDATE Saison SET numero = %s, date_premiere_episode = %s "
                "WHERE id_saison = %s AND id_serie = %s",
                (numero, date_premiere_episode, id_saison, id_serie),
            )
    except psycopg2.errors.UniqueViolation:
        return False
    return True


def supprimer_saison(id_serie, id_saison):
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "DELETE FROM Saison WHERE id_saison = %s AND id_serie = %s",
            (id_saison, id_serie),
        )


def compter_commentaires(id_oeuvre) -> int:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT COUNT(*) AS nb_commentaires FROM Commentaire c "
            "LEFT JOIN Saison s ON s.id_saison = c.id_saison "
            "WHERE c.id_film = %s OR s.id_serie = %s",
            (id_oeuvre, id_oeuvre),
        )
        ligne = cur.fetchone()
    return ligne[0] if ligne else 0


def supprimer(id_oeuvre):
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE Oeuvre SET id_oeuvre_origine = NULL, type_lien = NULL "
            "WHERE id_oeuvre_origine = %s",
            (id_oeuvre,),
        )
        cur.execute("DELETE FROM Oeuvre WHERE id_oeuvre = %s", (id_oeuvre,))
