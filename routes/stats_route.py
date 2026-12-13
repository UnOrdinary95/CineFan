from flask import Blueprint, render_template

from queries import stats_queries

bp = Blueprint("stats", __name__)


@bp.route("/statistiques")
def statistiques():
    return render_template(
        "statistiques.html",
        films_acteur_genre=stats_queries.films_par_acteur_genre(),
        moyennes_genre=stats_queries.moyenne_commentaires_par_genre(),
    )
