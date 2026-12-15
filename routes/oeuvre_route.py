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
from utils.decorateurs_utils import connexion_requise, moderateur_requis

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

    commentaires = []
    commentaires_saisons = {}
    if contenu.oeuvre.type_oeuvre == "serie":
        for saison in contenu.saisons:
            commentaires_saisons[saison.id_saison] = oeuvre_queries.commentaires_saison(
                saison.id_saison
            )
    else:
        commentaires = oeuvre_queries.commentaires_film(id_oeuvre)

    nb_favoris = oeuvre_queries.compter_favoris(id_oeuvre)
    est_favori = False
    if connecte:
        est_favori = oeuvre_queries.est_favori(id_oeuvre, session["id_utilisateur"])

    return render_template(
        "oeuvre_fiche.html",
        fiche=contenu,
        sagas=sagas,
        oeuvres_pour_lien=oeuvres_pour_lien,
        types_lien=TYPES_LIEN,
        commentaires=commentaires,
        commentaires_saisons=commentaires_saisons,
        nb_favoris=nb_favoris,
        est_favori=est_favori,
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


@bp.route("/oeuvres/<int:id_oeuvre>/modification", methods=["GET", "POST"])
@moderateur_requis
def modification(id_oeuvre):
    fiche = oeuvre_queries.trouver_fiche(id_oeuvre)
    if fiche is None:
        abort(404, description="Œuvre introuvable.")
    oeuvre = fiche.oeuvre

    if request.method == "GET":
        valeurs = {
            "titre": oeuvre.titre,
            "date_parution": oeuvre.date_parution.isoformat()
            if oeuvre.date_parution
            else "",
            "synopsis": oeuvre.synopsis or "",
            "genres": [str(genre.id_genre) for genre in fiche.genres],
            "id_saga": str(oeuvre.id_saga or ""),
            "id_origine": str(oeuvre.id_origine or ""),
            "type_lien": oeuvre.type_lien or "",
        }
    else:
        valeurs = {
            "titre": request.form.get("titre", "").strip(),
            "date_parution": request.form.get("date_parution", ""),
            "synopsis": request.form.get("synopsis", "").strip(),
            "genres": request.form.getlist("genres"),
            "id_saga": request.form.get("id_saga", ""),
            "id_origine": request.form.get("id_origine", ""),
            "type_lien": request.form.get("type_lien", ""),
        }

        if not valeurs["titre"]:
            flash("Le titre est obligatoire.", "danger")
        elif not valeurs["genres"]:
            flash("Choisissez au moins un genre.", "danger")
        elif valeurs["id_origine"] and oeuvre_queries.lien_circulaire(
            id_oeuvre, valeurs["id_origine"]
        ):
            flash(
                "Lien impossible : l'œuvre choisie est déjà issue de celle-ci.",
                "danger",
            )
        elif oeuvre_queries.modifier(
            id_oeuvre,
            valeurs["titre"],
            valeurs["date_parution"],
            valeurs["synopsis"] or None,
            valeurs["genres"],
            valeurs["id_saga"] or None,
            valeurs["id_origine"] or None,
            valeurs["type_lien"] if valeurs["id_origine"] else None,
            oeuvre.type_oeuvre == "film",
        ):
            flash("Œuvre modifiée.", "success")
            return redirect(url_for("oeuvres.fiche", id_oeuvre=id_oeuvre))
        else:
            flash(
                "Une œuvre avec ce titre et cette date de parution existe déjà.",
                "danger",
            )

    return render_template(
        "oeuvre_modification.html",
        fiche=fiche,
        valeurs=valeurs,
        genres=genre_queries.lister(),
        sagas=saga_queries.lister(),
        oeuvres_pour_lien=oeuvre_queries.lister_pour_lien(id_oeuvre),
        types_lien=TYPES_LIEN,
    )


@bp.route(
    "/oeuvres/<int:id_oeuvre>/saisons/<int:id_saison>/modification", methods=["POST"]
)
@moderateur_requis
def modifier_saison(id_oeuvre, id_saison):
    numero = request.form.get("numero", "")
    date_premiere_episode = request.form.get("date_premiere_episode", "") or None
    if oeuvre_queries.modifier_saison(
        id_oeuvre, id_saison, numero, date_premiere_episode
    ):
        flash("Saison modifiée.", "success")
    else:
        flash("Ce numéro de saison existe déjà pour cette série.", "danger")
    return redirect(url_for("oeuvres.modification", id_oeuvre=id_oeuvre))


@bp.route(
    "/oeuvres/<int:id_oeuvre>/saisons/<int:id_saison>/suppression", methods=["POST"]
)
@moderateur_requis
def supprimer_saison(id_oeuvre, id_saison):
    oeuvre_queries.supprimer_saison(id_oeuvre, id_saison)
    flash("Saison supprimée.", "success")
    return redirect(url_for("oeuvres.modification", id_oeuvre=id_oeuvre))


@bp.route("/oeuvres/<int:id_oeuvre>/suppression", methods=["GET", "POST"])
@moderateur_requis
def suppression(id_oeuvre):
    fiche = oeuvre_queries.trouver_fiche(id_oeuvre)
    if fiche is None:
        abort(404, description="Œuvre introuvable.")

    if request.method == "POST":
        oeuvre_queries.supprimer(id_oeuvre)
        flash("Œuvre supprimée.", "success")
        return redirect(url_for("main.index"))

    return render_template(
        "oeuvre_suppression.html",
        fiche=fiche,
        nb_commentaires=oeuvre_queries.compter_commentaires(id_oeuvre),
    )


@bp.route("/oeuvres/<int:id_oeuvre>/commenter", methods=["POST"])
@connexion_requise
def commenter(id_oeuvre):
    texte = request.form.get("texte", "").strip()
    id_saison = request.form.get("id_saison")
    if not texte:
        flash("Le commentaire ne peut pas etre vide.", "danger")
        return redirect(url_for("oeuvres.fiche", id_oeuvre=id_oeuvre))
    if id_saison:
        ok = oeuvre_queries.ajouter_commentaire_saison(
            texte, session["id_utilisateur"], id_saison
        )
    else:
        ok = oeuvre_queries.ajouter_commentaire_film(
            texte, session["id_utilisateur"], id_oeuvre
        )
    if ok:
        flash("Commentaire publie !", "success")
    else:
        flash("Vous avez deja commente ce volet.", "danger")
    return redirect(url_for("oeuvres.fiche", id_oeuvre=id_oeuvre))


@bp.route("/commentaires/<int:id_commentaire>/supprimer", methods=["POST"])
@connexion_requise
def supprimer_commentaire(id_commentaire):
    oeuvre_queries.supprimer_commentaire(id_commentaire)
    flash("Commentaire supprime.", "success")
    return redirect(request.referrer or url_for("main.index"))


@bp.route("/oeuvres/<int:id_oeuvre>/favori", methods=["POST"])
@connexion_requise
def toggle_favori(id_oeuvre):
    ajoute = oeuvre_queries.toggle_favori(id_oeuvre, session["id_utilisateur"])
    if ajoute:
        flash("Oeuvre ajoutee a vos favoris !", "success")
    else:
        flash("Oeuvre retiree de vos favoris.", "success")
    return redirect(url_for("oeuvres.fiche", id_oeuvre=id_oeuvre))

@bp.route("/oeuvres/<int:id_oeuvre>/photo/ajouter", methods=["GET", "POST"])
@connexion_requise
def ajouter_photo_oeuvre(id_oeuvre):
    if request.method == "POST":
        libelle = request.form.get("libelle", "").strip() or None
        chemin = request.form.get("chemin", "").strip()
        est_couverture = request.form.get("est_couverture") == "on"
        if not chemin:
            flash("Le chemin de la photo est obligatoire.", "danger")
        else:
            oeuvre_queries.ajouter_photo(
                libelle, chemin, est_couverture, id_oeuvre=id_oeuvre
            )
            flash("Photo ajoutee.", "success")
            return redirect(url_for("oeuvres.fiche", id_oeuvre=id_oeuvre))
    return render_template("ajouter_photo.html", cible_type="oeuvre", id_cible=id_oeuvre)
