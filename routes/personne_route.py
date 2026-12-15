from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from queries import personne_queries
from utils.decorateurs_utils import connexion_requise

bp = Blueprint("personnes", __name__)


@bp.route("/personnes/<int:id_personne>")
def fiche(id_personne):
    contenu = personne_queries.trouver_fiche(id_personne)
    if contenu is None:
        abort(404, description="Personne introuvable.")
    return render_template("personne_fiche.html", fiche=contenu)


@bp.route("/personnes/creation", methods=["GET", "POST"])
@connexion_requise
def creation():
    if request.method == "POST":
        nom = request.form["nom"].strip()
        prenom = request.form["prenom"].strip()
        naissance = request.form["naissance"]
        id_personne = personne_queries.creer(nom, prenom, naissance)
        if id_personne is None:
            flash(
                f"{prenom} {nom} (ne(e) le {naissance}) existe deja dans la base.",
                "danger",
            )
        else:
            flash(f"La personne {prenom} {nom} a ete ajoutee !", "success")
            return redirect(url_for("personnes.fiche", id_personne=id_personne))
    return render_template("personne_creation.html")


@bp.route("/oeuvres/<int:id_oeuvre>/casting/ajouter", methods=["GET", "POST"])
@connexion_requise
def ajouter_casting(id_oeuvre):
    from queries import oeuvre_queries

    if request.method == "POST":
        id_personne = request.form["id_personne"]
        nom_personnage = request.form["nom_personnage"].strip()
        type_role = request.form["type_role"]
        if personne_queries.ajouter_casting(
            id_personne, id_oeuvre, nom_personnage, type_role
        ):
            flash("Acteur ajoute au casting !", "success")
        else:
            flash("Cet acteur joue deja ce role dans ce film.", "danger")
        return redirect(url_for("oeuvres.fiche", id_oeuvre=id_oeuvre))

    personnes = personne_queries.lister()
    personnages = personne_queries.lister_personnages()
    oeuvre = oeuvre_queries.trouver_fiche(id_oeuvre)
    return render_template(
        "ajouter_casting.html",
        oeuvre=oeuvre.oeuvre,
        personnes=personnes,
        personnages=personnages,
    )


@bp.route("/oeuvres/<int:id_oeuvre>/realisateur/ajouter", methods=["GET", "POST"])
@connexion_requise
def ajouter_realisateur(id_oeuvre):
    from queries import oeuvre_queries

    if request.method == "POST":
        id_personne = request.form["id_personne"]
        if personne_queries.ajouter_realisateur(id_personne, id_oeuvre):
            flash("Realisateur ajoute !", "success")
        else:
            flash("Cette personne realise deja cette oeuvre.", "danger")
        return redirect(url_for("oeuvres.fiche", id_oeuvre=id_oeuvre))

    personnes = personne_queries.lister()
    fiche = oeuvre_queries.trouver_fiche(id_oeuvre)
    return render_template(
        "ajouter_realisateur.html", oeuvre=fiche.oeuvre, personnes=personnes
    )
