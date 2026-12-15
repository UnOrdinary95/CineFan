from flask import Blueprint, abort, render_template

from queries import oeuvre_queries, utilisateur_queries

bp = Blueprint("profils", __name__)


@bp.route("/profils/<int:id_utilisateur>")
def afficher(id_utilisateur):
    utilisateur = utilisateur_queries.trouver(id_utilisateur)
    if utilisateur is None:
        abort(404, description="Utilisateur introuvable.")
    favoris = oeuvre_queries.favoris_utilisateur(id_utilisateur)
    commentaires = oeuvre_queries.commentaires_utilisateur(id_utilisateur)
    return render_template(
        "profil_public.html",
        utilisateur=utilisateur,
        favoris=favoris,
        commentaires=commentaires,
    )
