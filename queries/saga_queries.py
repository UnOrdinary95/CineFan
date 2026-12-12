from typing import NamedTuple

import db


class Saga(NamedTuple):
    id_saga: int
    titre: str


def lister() -> list[Saga]:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute("SELECT id_saga, titre FROM Saga ORDER BY titre")
        return [Saga(*ligne) for ligne in cur.fetchall()]


def rattacher(id_film, id_saga) -> bool:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE Film SET id_saga = %s WHERE id_film = %s AND id_saga IS NULL",
            (id_saga, id_film),
        )
        return cur.rowcount == 1


def creer_et_rattacher(titre, id_film) -> bool:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute("SELECT 1 FROM Saga WHERE LOWER(titre) = LOWER(%s)", (titre,))
        if cur.fetchone() is not None:
            return False
        cur.execute("INSERT INTO Saga (titre) VALUES (%s) RETURNING id_saga", (titre,))
        ligne = cur.fetchone()
        if ligne is None:
            return False
        cur.execute(
            "UPDATE Film SET id_saga = %s WHERE id_film = %s", (ligne[0], id_film)
        )
        return True
