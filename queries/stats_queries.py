from decimal import Decimal
from typing import NamedTuple

import db


class FilmsActeurGenre(NamedTuple):
    id_personne: int
    id_genre: int
    prenom: str
    nom: str
    genre: str
    nb_films: int


class MoyenneGenre(NamedTuple):
    id_genre: int
    genre: str
    moyenne: Decimal


class OeuvresRealisateur(NamedTuple):
    id_personne: int
    prenom: str
    nom: str
    nb_oeuvres: int


class MoyenneMessagesParJour(NamedTuple):
    pseudo: str
    moyenne: Decimal


class CommentairesUtilisateur(NamedTuple):
    pseudo: str
    nb_commentaires: int
    nb_oeuvres_distinctes: int


def films_par_acteur_genre(limite=None) -> list[FilmsActeurGenre]:
    requete = (
        "SELECT p.id_personne, g.id_genre, p.prenom, p.nom, "
        "g.libelle AS genre, v.nb_films "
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
        "SELECT g.id_genre, g.libelle AS genre, "
        "ROUND(v.moy_commentaires, 2) AS moyenne "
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


def oeuvres_par_realisateur(limite=None) -> list[OeuvresRealisateur]:
    requete = (
        "SELECT p.id_personne, p.prenom, p.nom, "
        "COUNT(DISTINCT o.id_oeuvre) AS nb_oeuvres "
        "FROM Realiser r "
        "JOIN Personne p ON p.id_personne = r.id_personne "
        "JOIN Oeuvre o ON o.id_oeuvre = COALESCE(r.id_film, "
        "(SELECT id_serie FROM Saison WHERE id_saison = r.id_saison)) "
        "GROUP BY p.id_personne, p.prenom, p.nom "
        "ORDER BY nb_oeuvres DESC, p.nom, p.prenom"
    )
    parametres = []
    if limite is not None:
        requete += " LIMIT %s"
        parametres.append(limite)
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(requete, parametres)
        return [OeuvresRealisateur(*ligne) for ligne in cur.fetchall()]


JOURS_DEPUIS_PREMIER_MESSAGE = "GREATEST(CURRENT_DATE - (SELECT MIN(date_publication)::date FROM Commentaire) + 1, 1)"


def moyenne_messages_par_jour_global() -> Decimal:
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT ROUND(COUNT(*)::numeric / " + JOURS_DEPUIS_PREMIER_MESSAGE + ", 2) "
            "AS moyenne FROM Commentaire"
        )
        ligne = cur.fetchone()
        return ligne[0] if ligne else Decimal(0)


def moyenne_messages_par_jour_par_utilisateur(
    limite=None,
) -> list[MoyenneMessagesParJour]:
    requete = (
        "SELECT u.pseudo, "
        "ROUND(COUNT(c.id_commentaire)::numeric / "
        + JOURS_DEPUIS_PREMIER_MESSAGE
        + ", 2) AS moyenne "
        "FROM Utilisateur u "
        "LEFT JOIN Commentaire c ON c.id_utilisateur = u.id_utilisateur "
        "GROUP BY u.id_utilisateur, u.pseudo "
        "ORDER BY moyenne DESC, u.pseudo"
    )
    parametres = []
    if limite is not None:
        requete += " LIMIT %s"
        parametres.append(limite)
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(requete, parametres)
        return [MoyenneMessagesParJour(*ligne) for ligne in cur.fetchall()]


def commentaires_et_oeuvres_par_utilisateur(
    limite=None,
) -> list[CommentairesUtilisateur]:
    requete = (
        "SELECT u.pseudo, "
        "COUNT(c.id_commentaire) AS nb_commentaires, "
        "COUNT(DISTINCT COALESCE(c.id_film, s.id_serie)) AS nb_oeuvres_distinctes "
        "FROM Utilisateur u "
        "LEFT JOIN Commentaire c ON c.id_utilisateur = u.id_utilisateur "
        "LEFT JOIN Saison s ON s.id_saison = c.id_saison "
        "GROUP BY u.id_utilisateur, u.pseudo "
        "ORDER BY nb_commentaires DESC, u.pseudo"
    )
    parametres = []
    if limite is not None:
        requete += " LIMIT %s"
        parametres.append(limite)
    with db.connect() as conn, conn.cursor() as cur:
        cur.execute(requete, parametres)
        return [CommentairesUtilisateur(*ligne) for ligne in cur.fetchall()]
