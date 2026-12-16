from datetime import datetime
from typing import NamedTuple

import db
from queries.oeuvre_queries import COUVERTURES, OeuvreCarte


class CommentaireProfil(NamedTuple):
    id_commentaire: int
    texte: str
    date_publication: datetime
    id_oeuvre: int
    titre: str
    numero_saison: int | None


def favoris_utilisateur(id_utilisateur) -> list[OeuvreCarte]:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            COUVERTURES + "SELECT o.id_oeuvre, o.titre, o.date_parution, p.chemin "
            "FROM Apprecier a JOIN Oeuvre o ON o.id_oeuvre = a.id_oeuvre "
            "LEFT JOIN couvertures cv ON cv.id_oeuvre = o.id_oeuvre "
            "LEFT JOIN Photo p ON p.id_photo = cv.id_photo "
            "WHERE a.id_utilisateur = %s ORDER BY o.titre",
            (id_utilisateur,),
        )
        return [OeuvreCarte(*ligne) for ligne in cur.fetchall()]


def commentaires_utilisateur(id_utilisateur) -> list[CommentaireProfil]:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT c.id_commentaire, c.texte, c.date_publication, "
            "COALESCE(o.id_oeuvre, s.id_serie) AS id_oeuvre, "
            "COALESCE(o.titre, so.titre) AS titre, "
            "s.numero AS numero_saison "
            "FROM Commentaire c "
            "LEFT JOIN Oeuvre o ON o.id_oeuvre = c.id_film "
            "LEFT JOIN Saison s ON s.id_saison = c.id_saison "
            "LEFT JOIN Oeuvre so ON so.id_oeuvre = s.id_serie "
            "WHERE c.id_utilisateur = %s "
            "ORDER BY c.date_publication DESC",
            (id_utilisateur,),
        )
        return [CommentaireProfil(*ligne) for ligne in cur.fetchall()]
