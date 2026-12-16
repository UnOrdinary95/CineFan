from flask import Blueprint, render_template, request

from queries import genre_queries, oeuvre_queries, personne_queries, stats_queries

bp = Blueprint("main", __name__)

TAILLE_TOP = 10


@bp.route("/")
def index():
    recherche = request.args.get("q", "").strip()
    films_acteur_genre = []
    moyennes_genre = []
    oeuvres_realisateur = []
    commentaires_utilisateur = []
    if not recherche:
        films_acteur_genre = stats_queries.films_par_acteur_genre(TAILLE_TOP)
        moyennes_genre = stats_queries.moyenne_commentaires_par_genre(TAILLE_TOP)
        oeuvres_realisateur = stats_queries.oeuvres_par_realisateur(TAILLE_TOP)
        commentaires_utilisateur = (
            stats_queries.commentaires_et_oeuvres_par_utilisateur(TAILLE_TOP)
        )
    return render_template(
        "accueil.html",
        genres=genre_queries.lister(),
        oeuvres=oeuvre_queries.lister(recherche=recherche),
        personnes=personne_queries.lister_cartes(recherche=recherche),
        recherche=recherche,
        films_acteur_genre=films_acteur_genre,
        moyennes_genre=moyennes_genre,
        oeuvres_realisateur=oeuvres_realisateur,
        commentaires_utilisateur=commentaires_utilisateur,
    )
