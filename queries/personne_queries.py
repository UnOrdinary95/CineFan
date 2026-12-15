from datetime import date
from typing import NamedTuple

import psycopg2.errors

import db


class PersonneDetail(NamedTuple):
    id_personne: int
    nom: str
    prenom: str
    naissance: date


class PhotoPersonne(NamedTuple):
    id_photo: int
    chemin: str


class RoleJoue(NamedTuple):
    id_oeuvre: int
    titre: str
    date_parution: date | None
    nom_personnage: str
    type_role: str


class OeuvreRealisee(NamedTuple):
    id_oeuvre: int
    titre: str
    date_parution: date | None


class FichePersonne(NamedTuple):
    personne: PersonneDetail
    photo: PhotoPersonne | None
    photos: list[PhotoPersonne]
    acteur_dans: list[RoleJoue]
    realisateur_de: list[OeuvreRealisee]


class Personne(NamedTuple):
    id_personne: int
    prenom: str
    nom: str


class Personnage(NamedTuple):
    id_personnage: int
    nom_personnage: str


def lister() -> list[Personne]:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id_personne, prenom, nom FROM Personne ORDER BY nom, prenom"
        )
        return [Personne(*ligne) for ligne in cur.fetchall()]


def lister_personnages() -> list[Personnage]:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id_personnage, nom_personnage FROM Personnage "
            "ORDER BY nom_personnage"
        )
        return [Personnage(*ligne) for ligne in cur.fetchall()]


def trouver_fiche(id_personne) -> FichePersonne | None:
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id_personne, nom, prenom, naissance FROM Personne "
                "WHERE id_personne = %s",
                (id_personne,),
            )
            ligne = cur.fetchone()
            if ligne is None:
                return None
            personne = PersonneDetail(*ligne)

        with conn.cursor() as cur:
            cur.execute(
                "SELECT id_photo, chemin FROM Photo "
                "WHERE id_personne = %s AND est_couverture "
                "ORDER BY id_photo LIMIT 1",
                (id_personne,),
            )
            ligne = cur.fetchone()
            photo = PhotoPersonne(*ligne) if ligne else None

        with conn.cursor() as cur:
            cur.execute(
                "SELECT id_photo, chemin FROM Photo "
                "WHERE id_personne = %s "
                "ORDER BY est_couverture DESC, id_photo",
                (id_personne,),
            )
            photos = [PhotoPersonne(*ligne) for ligne in cur.fetchall()]

        with conn.cursor() as cur:
            cur.execute(
                "SELECT o.id_oeuvre, o.titre, o.date_parution, "
                "pers.nom_personnage, j.type_role "
                "FROM Jouer j "
                "JOIN Personnage pers ON pers.id_personnage = j.id_personnage "
                "JOIN Oeuvre o ON o.id_oeuvre = COALESCE(j.id_film, "
                "(SELECT id_serie FROM Saison WHERE id_saison = j.id_saison)) "
                "WHERE j.id_personne = %s ORDER BY o.date_parution DESC",
                (id_personne,),
            )
            acteur_dans = [RoleJoue(*ligne) for ligne in cur.fetchall()]

        with conn.cursor() as cur:
            cur.execute(
                "SELECT o.id_oeuvre, o.titre, o.date_parution "
                "FROM Realiser r "
                "JOIN Oeuvre o ON o.id_oeuvre = COALESCE(r.id_film, "
                "(SELECT id_serie FROM Saison WHERE id_saison = r.id_saison)) "
                "WHERE r.id_personne = %s ORDER BY o.date_parution DESC",
                (id_personne,),
            )
            realisateur_de = [OeuvreRealisee(*ligne) for ligne in cur.fetchall()]

    return FichePersonne(personne, photo, photos, acteur_dans, realisateur_de)


def creer(nom, prenom, naissance):
    if len(nom) > 50 or len(prenom) > 50:
        return None
    try:
        with db.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO Personne (nom, prenom, naissance) "
                "VALUES (%s, %s, %s) RETURNING id_personne",
                (nom, prenom, naissance),
            )
            return cur.fetchone()[0]
    except psycopg2.errors.UniqueViolation:
        return None


def ajouter_casting(id_personne, id_oeuvre, nom_personnage, type_role, id_saison=None):
    try:
        with db.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT id_personnage FROM Personnage WHERE nom_personnage = %s",
                (nom_personnage,),
            )
            pers = cur.fetchone()
            if pers:
                id_personnage = pers[0]
            else:
                cur.execute(
                    "INSERT INTO Personnage (nom_personnage) VALUES (%s) "
                    "RETURNING id_personnage",
                    (nom_personnage,),
                )
                id_personnage = cur.fetchone()[0]

            cur.execute(
                "SELECT id_serie FROM Serie WHERE id_serie = %s", (id_oeuvre,)
            )
            est_serie = cur.fetchone() is not None

            if est_serie:
                if id_saison is None:
                    cur.execute(
                        "SELECT id_saison FROM Saison WHERE id_serie = %s "
                        "ORDER BY numero LIMIT 1",
                        (id_oeuvre,),
                    )
                    ligne = cur.fetchone()
                    if ligne is None:
                        return "pas_de_saison"
                    id_saison = ligne[0]
                cur.execute(
                    "INSERT INTO Jouer (id_personne, id_personnage, id_saison, "
                    "type_role) VALUES (%s, %s, %s, %s)",
                    (id_personne, id_personnage, id_saison, type_role),
                )
            else:
                cur.execute(
                    "INSERT INTO Jouer (id_personne, id_personnage, id_film, "
                    "type_role) VALUES (%s, %s, %s, %s)",
                    (id_personne, id_personnage, id_oeuvre, type_role),
                )
        return True
    except psycopg2.errors.UniqueViolation:
        return "doublon"


def ajouter_realisateur(id_personne, id_oeuvre, id_saison=None):
    try:
        with db.connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT id_serie FROM Serie WHERE id_serie = %s", (id_oeuvre,))
            est_serie = cur.fetchone() is not None

            if est_serie:
                if id_saison is None:
                    cur.execute(
                        "SELECT id_saison FROM Saison WHERE id_serie = %s "
                        "ORDER BY numero LIMIT 1",
                        (id_oeuvre,),
                    )
                    ligne = cur.fetchone()
                    if ligne is None:
                        return False
                    id_saison = ligne[0]
                cur.execute(
                    "INSERT INTO Realiser (id_personne, id_saison) VALUES (%s, %s)",
                    (id_personne, id_saison),
                )
            else:
                cur.execute(
                    "INSERT INTO Realiser (id_personne, id_film) VALUES (%s, %s)",
                    (id_personne, id_oeuvre),
                )
        return True
    except psycopg2.errors.UniqueViolation:
        return False


def ajouter_photo(libelle, chemin, est_couverture, id_personne=None, id_oeuvre=None):
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO Photo (libelle, chemin, est_couverture, id_personne, id_oeuvre) VALUES (%s, %s, %s, %s, %s)",
            (libelle, chemin, est_couverture, id_personne, id_oeuvre),
        )
