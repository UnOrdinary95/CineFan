from flask import Blueprint, render_template, request

from queries import genre_queries, oeuvre_queries

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    recherche = request.args.get("q", "").strip()
    return render_template(
        "accueil.html",
        genres=genre_queries.lister(),
        oeuvres=oeuvre_queries.lister(recherche=recherche),
        recherche=recherche,
    )
