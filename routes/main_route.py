from flask import Blueprint, render_template, request

from queries import genre_queries, oeuvre_queries, stats_queries

bp = Blueprint("main", __name__)

TAILLE_TOP = 10


@bp.route("/")
def index():
    recherche = request.args.get("q", "").strip()
    films_acteur_genre = []
    moyennes_genre = []
    if not recherche:
        films_acteur_genre = stats_queries.films_par_acteur_genre(TAILLE_TOP)
        moyennes_genre = stats_queries.moyenne_commentaires_par_genre(TAILLE_TOP)
    return render_template(
        "accueil.html",
        genres=genre_queries.lister(),
        oeuvres=oeuvre_queries.lister(recherche=recherche),
        recherche=recherche,
        films_acteur_genre=films_acteur_genre,
        moyennes_genre=moyennes_genre,
    )
