from flask import Blueprint, abort, render_template, request

from queries import genre_queries, oeuvre_queries

bp = Blueprint("genres", __name__)


@bp.route("/genres/<int:id_genre>")
def afficher(id_genre):
    genre = genre_queries.trouver(id_genre)
    if genre is None:
        abort(404, description="Genre introuvable.")
    recherche = request.args.get("q", "").strip()
    return render_template(
        "genre.html",
        genre=genre,
        oeuvres=oeuvre_queries.lister(recherche=recherche, id_genre=id_genre),
        recherche=recherche,
    )
