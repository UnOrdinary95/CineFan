from typing import NamedTuple

import db


class Genre(NamedTuple):
    id_genre: int
    libelle: str


def lister() -> list[Genre]:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute("SELECT id_genre, libelle FROM Genre ORDER BY libelle")
        return [Genre(*ligne) for ligne in cur.fetchall()]


def trouver(id_genre) -> Genre | None:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id_genre, libelle FROM Genre WHERE id_genre = %s", (id_genre,)
        )
        ligne = cur.fetchone()
    if ligne is None:
        return None
    return Genre(*ligne)
