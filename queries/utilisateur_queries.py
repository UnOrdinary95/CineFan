from typing import NamedTuple

import psycopg2.errors

import db


class Utilisateur(NamedTuple):
    id_utilisateur: int
    pseudo: str
    email: str
    mot_de_passe: str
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
