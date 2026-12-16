from datetime import date
from typing import NamedTuple

import psycopg2.errors

import db
from utils.recherche_utils import motif_recherche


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
    date_parution: date
    nom_personnage: str
    type_role: str


class OeuvreRealisee(NamedTuple):
    id_oeuvre: int
    titre: str
    date_parution: date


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


class DependancesPersonne(NamedTuple):
    nb_roles: int
    nb_realisations: int
    nb_photos: int


class PersonneCarte(NamedTuple):
    id_personne: int
    prenom: str
    nom: str
    chemin_couverture: str | None


class Personnage(NamedTuple):
    id_personnage: int
    nom_personnage: str


def lister() -> list[Personne]:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id_personne, prenom, nom FROM Personne ORDER BY nom, prenom"
        )
        return [Personne(*ligne) for ligne in cur.fetchall()]


def lister_cartes(recherche=None) -> list[PersonneCarte]:
    requete = (
        "SELECT p.id_personne, p.prenom, p.nom, "
        "(SELECT ph.chemin FROM Photo ph "
        "WHERE ph.id_personne = p.id_personne AND ph.est_couverture "
        "ORDER BY ph.id_photo LIMIT 1) AS chemin_couverture "
        "FROM Personne p"
    )
    parametres = []
    if recherche:
        requete += " WHERE (p.prenom || ' ' || p.nom) ILIKE %s"
        parametres.append(motif_recherche(recherche))
    requete += " ORDER BY p.nom, p.prenom"
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(requete, parametres)
        return [PersonneCarte(*ligne) for ligne in cur.fetchall()]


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
                "WHERE id_personne = %s AND NOT est_couverture "
                "ORDER BY id_photo",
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
    try:
        with db.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM Personne WHERE LOWER(nom) = LOWER(%s) "
                "AND LOWER(prenom) = LOWER(%s) AND naissance = %s",
                (nom, prenom, naissance),
            )
            if cur.fetchone() is not None:
                return None
            cur.execute(
                "INSERT INTO Personne (nom, prenom, naissance) "
                "VALUES (%s, %s, %s) RETURNING id_personne",
                (nom, prenom, naissance),
            )
            ligne = cur.fetchone()
            return ligne[0] if ligne else None
    except psycopg2.errors.UniqueViolation:
        return None


def modifier(id_personne, nom, prenom, naissance) -> bool:
    try:
        with db.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM Personne WHERE LOWER(nom) = LOWER(%s) "
                "AND LOWER(prenom) = LOWER(%s) AND naissance = %s "
                "AND id_personne <> %s",
                (nom, prenom, naissance, id_personne),
            )
            if cur.fetchone() is not None:
                return False
            cur.execute(
                "UPDATE Personne SET nom = %s, prenom = %s, naissance = %s "
                "WHERE id_personne = %s",
                (nom, prenom, naissance, id_personne),
            )
    except psycopg2.errors.UniqueViolation:
        return False
    return True


def compter_dependances(id_personne) -> DependancesPersonne:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT (SELECT COUNT(*) FROM Jouer WHERE id_personne = %s) AS nb_roles, "
            "(SELECT COUNT(*) FROM Realiser WHERE id_personne = %s) AS nb_realisations, "
            "(SELECT COUNT(*) FROM Photo WHERE id_personne = %s) AS nb_photos",
            (id_personne, id_personne, id_personne),
        )
        ligne = cur.fetchone()
    return DependancesPersonne(*ligne) if ligne else DependancesPersonne(0, 0, 0)


def supprimer(id_personne):
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM Personne WHERE id_personne = %s", (id_personne,))


def ajouter_casting(id_personne, id_oeuvre, nom_personnage, type_role, id_saison=None):
    try:
        with db.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT id_personnage FROM Personnage "
                "WHERE LOWER(nom_personnage) = LOWER(%s)",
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
                ligne = cur.fetchone()
                id_personnage = ligne[0] if ligne else 0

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
                        return "pas_de_saison"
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
        return "doublon"
