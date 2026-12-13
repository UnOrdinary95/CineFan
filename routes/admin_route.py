from flask import Blueprint, redirect, render_template, request, url_for

from queries import utilisateur_queries
from utils.decorateurs_utils import super_admin_requis

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/")
@super_admin_requis
def panneau():
    recherche = request.args.get("q", "").strip()
    return render_template(
        "admin.html",
        utilisateurs=utilisateur_queries.lister(recherche=recherche),
        recherche=recherche,
    )


@bp.route("/utilisateurs/<int:id_utilisateur>/promouvoir", methods=["POST"])
@super_admin_requis
def promouvoir(id_utilisateur):
    utilisateur_queries.definir_moderateur(id_utilisateur, True)
    return redirect(url_for("admin.panneau", q=request.form.get("q", "")))


@bp.route("/utilisateurs/<int:id_utilisateur>/retrograder", methods=["POST"])
@super_admin_requis
def retrograder(id_utilisateur):
    utilisateur_queries.definir_moderateur(id_utilisateur, False)
    return redirect(url_for("admin.panneau", q=request.form.get("q", "")))
