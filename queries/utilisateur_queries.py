from typing import NamedTuple

import psycopg2.errors

import db
from utils.recherche_utils import motif_recherche


class Utilisateur(NamedTuple):
    id_utilisateur: int
    pseudo: str
    email: str
    mot_de_passe: str
    est_moderateur: bool
    est_banni: bool


class UtilisateurListe(NamedTuple):
    id_utilisateur: int
    pseudo: str
    est_moderateur: bool
    est_banni: bool


class Droits(NamedTuple):
    est_moderateur: bool
    est_banni: bool


def creer(pseudo, email, mdp_hash):
    try:
        with db.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO Utilisateur (pseudo, email, mot_de_passe) "
                "VALUES (%s, %s, %s)",
                (pseudo, email, mdp_hash),
            )
    except psycopg2.errors.UniqueViolation:
        return False
    return True


def lister(recherche=None) -> list[UtilisateurListe]:
    requete = (
        "SELECT id_utilisateur, pseudo, est_moderateur, est_banni FROM Utilisateur"
    )
    parametres = []
    if recherche:
        requete += " WHERE pseudo ILIKE %s"
        parametres.append(motif_recherche(recherche))
    requete += " ORDER BY pseudo"
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(requete, parametres)
        return [UtilisateurListe(*ligne) for ligne in cur.fetchall()]


def definir_moderateur(id_utilisateur, est_moderateur):
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE Utilisateur SET est_moderateur = %s WHERE id_utilisateur = %s",
            (est_moderateur, id_utilisateur),
        )


def trouver_droits(id_utilisateur) -> Droits | None:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT est_moderateur, est_banni FROM Utilisateur "
            "WHERE id_utilisateur = %s",
            (id_utilisateur,),
        )
        ligne = cur.fetchone()
    if ligne is None:
        return None
    return Droits(*ligne)


def trouver_par_pseudo(pseudo) -> Utilisateur | None:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id_utilisateur, pseudo, email, mot_de_passe, "
            "est_moderateur, est_banni "
            "FROM Utilisateur WHERE pseudo = %s",
            (pseudo,),
        )
        ligne = cur.fetchone()
    if ligne is None:
        return None
    return Utilisateur(*ligne)
