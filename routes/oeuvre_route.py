from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from queries import genre_queries, oeuvre_queries, saga_queries
from utils.decorateurs_utils import connexion_requise

bp = Blueprint("oeuvres", __name__)

TYPES_LIEN = ("suite", "spin-off")


@bp.route("/oeuvres/<int:id_oeuvre>")
def fiche(id_oeuvre):
    contenu = oeuvre_queries.trouver_fiche(id_oeuvre)
    if contenu is None:
        abort(404, description="Œuvre introuvable.")
    connecte = "id_utilisateur" in session
    sagas = []
    oeuvres_pour_lien = []
    if (
        connecte
        and contenu.oeuvre.type_oeuvre == "film"
        and contenu.oeuvre.id_saga is None
    ):
        sagas = saga_queries.lister()
    if connecte and contenu.oeuvre.id_origine is None:
        oeuvres_pour_lien = oeuvre_queries.lister_pour_lien(id_oeuvre)
    return render_template(
        "oeuvre_fiche.html",
        fiche=contenu,
        sagas=sagas,
        oeuvres_pour_lien=oeuvres_pour_lien,
        types_lien=TYPES_LIEN,
    )


@bp.route("/oeuvres/creation", methods=["GET", "POST"])
@connexion_requise
def creation():
    genres = genre_queries.lister()
    if request.method == "GET":
        return render_template("oeuvre_creation.html", genres=genres, valeurs={})

    titre = request.form.get("titre", "").strip()
    date_parution = request.form.get("date_parution", "")
    synopsis = request.form.get("synopsis", "").strip()
    type_oeuvre = request.form.get("type_oeuvre", "")
    ids_choisis = request.form.getlist("genres")

    valeurs = {
        "titre": titre,
        "date_parution": date_parution,
        "synopsis": synopsis,
        "type_oeuvre": type_oeuvre,
        "genres": ids_choisis,
    }

    if not titre:
        flash("Le titre est obligatoire.", "danger")
    elif not ids_choisis:
        flash("Choisissez au moins un genre.", "danger")
    else:
        id_oeuvre = oeuvre_queries.creer(
            titre,
            date_parution,
            synopsis or None,
            type_oeuvre,
            ids_choisis,
            session["id_utilisateur"],
        )
        if id_oeuvre is None:
            flash(
                "Une œuvre avec ce titre et cette date de parution existe déjà.",
                "danger",
            )
        else:
            flash("Œuvre ajoutée.", "success")
            return redirect(url_for("oeuvres.fiche", id_oeuvre=id_oeuvre))

    return render_template("oeuvre_creation.html", genres=genres, valeurs=valeurs)


@bp.route("/oeuvres/<int:id_oeuvre>/saisons", methods=["POST"])
@connexion_requise
def ajouter_saison(id_oeuvre):
    numero = request.form.get("numero", "")
    date_premiere_episode = request.form.get("date_premiere_episode", "") or None
    if oeuvre_queries.ajouter_saison(id_oeuvre, numero, date_premiere_episode):
        flash("Saison ajoutée.", "success")
    else:
        flash("Cette saison existe déjà.", "danger")
    return redirect(url_for("oeuvres.fiche", id_oeuvre=id_oeuvre))


@bp.route("/oeuvres/<int:id_oeuvre>/saga", methods=["POST"])
@connexion_requise
def rattacher_saga(id_oeuvre):
    choix = request.form.get("id_saga", "")
    titre_saga = request.form.get("titre_saga", "").strip()

    if choix == "nouvelle":
        if not titre_saga:
            flash("Donnez un titre à la nouvelle saga.", "danger")
        elif saga_queries.creer_et_rattacher(titre_saga, id_oeuvre):
            flash("Saga créée et film ajouté.", "success")
        else:
            flash("Une saga porte déjà ce titre.", "danger")
    elif saga_queries.rattacher(id_oeuvre, choix):
        flash("Film ajouté à la saga.", "success")
    else:
        flash("Ce film est déjà dans une saga.", "danger")
    return redirect(url_for("oeuvres.fiche", id_oeuvre=id_oeuvre))


@bp.route("/oeuvres/<int:id_oeuvre>/lien", methods=["POST"])
@connexion_requise
def ajouter_lien(id_oeuvre):
    id_origine = request.form.get("id_origine", "")
    type_lien = request.form.get("type_lien", "")
    if oeuvre_queries.ajouter_lien(id_oeuvre, id_origine, type_lien):
        flash("Lien ajouté.", "success")
    else:
        flash(
            "Impossible d'ajouter ce lien : l'œuvre choisie est déjà issue de "
            "celle-ci, ou un lien existe déjà.",
            "danger",
        )
    return redirect(url_for("oeuvres.fiche", id_oeuvre=id_oeuvre))
