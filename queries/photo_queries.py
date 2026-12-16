import db


def ajouter(libelle, chemin, est_couverture, id_personne=None, id_oeuvre=None):
    with db.connect() as conn, conn.cursor() as cur:
        if est_couverture:
            cur.execute(
                "UPDATE Photo SET est_couverture = FALSE "
                "WHERE id_personne IS NOT DISTINCT FROM %s "
                "AND id_oeuvre IS NOT DISTINCT FROM %s",
                (id_personne, id_oeuvre),
            )
        cur.execute(
            "INSERT INTO Photo (libelle, chemin, est_couverture, id_personne, "
            "id_oeuvre) VALUES (%s, %s, %s, %s, %s)",
            (libelle, chemin, est_couverture, id_personne, id_oeuvre),
        )
