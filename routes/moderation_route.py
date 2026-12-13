from flask import Blueprint, redirect, render_template, request, url_for

from queries import utilisateur_queries
from utils.decorateurs_utils import moderateur_requis

bp = Blueprint("moderation", __name__, url_prefix="/moderation")


@bp.route("/")
@moderateur_requis
def panneau():
    recherche = request.args.get("q", "").strip()
    return render_template(
        "moderation.html",
        utilisateurs=utilisateur_queries.lister(
            recherche=recherche, sans_moderateurs=True
        ),
        recherche=recherche,
    )


@bp.route("/utilisateurs/<int:id_utilisateur>/bannir", methods=["POST"])
@moderateur_requis
def bannir(id_utilisateur):
    utilisateur_queries.definir_banni(id_utilisateur, True)
    return redirect(url_for("moderation.panneau", q=request.form.get("q", "")))


@bp.route("/utilisateurs/<int:id_utilisateur>/debannir", methods=["POST"])
@moderateur_requis
def debannir(id_utilisateur):
    utilisateur_queries.definir_banni(id_utilisateur, False)
    return redirect(url_for("moderation.panneau", q=request.form.get("q", "")))
