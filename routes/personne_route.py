from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from queries import oeuvre_queries, personne_queries, photo_queries
from utils import fichiers_utils
from utils.decorateurs_utils import connexion_requise, moderateur_requis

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
                f"{prenom} {nom} (né(e) le {naissance}) existe déjà dans la base.",
                "danger",
            )
        else:
            flash(f"La personne {prenom} {nom} a été ajoutée.", "success")
            return redirect(url_for("personnes.fiche", id_personne=id_personne))
        valeurs = {"nom": nom, "prenom": prenom, "naissance": naissance}
        return render_template("personne_creation.html", valeurs=valeurs)
    return render_template("personne_creation.html", valeurs={})


@bp.route("/personnes/<int:id_personne>/modification", methods=["GET", "POST"])
@moderateur_requis
def modification(id_personne):
    fiche = personne_queries.trouver_fiche(id_personne)
    if fiche is None:
        abort(404, description="Personne introuvable.")
    personne = fiche.personne

    if request.method == "GET":
        valeurs = {
            "nom": personne.nom,
            "prenom": personne.prenom,
            "naissance": personne.naissance.isoformat(),
        }
    else:
        valeurs = {
            "nom": request.form["nom"].strip(),
            "prenom": request.form["prenom"].strip(),
            "naissance": request.form["naissance"],
        }
        if personne_queries.modifier(
            id_personne, valeurs["nom"], valeurs["prenom"], valeurs["naissance"]
        ):
            flash("Personne modifiée.", "success")
            return redirect(url_for("personnes.fiche", id_personne=id_personne))
        flash(
            f"{valeurs['prenom']} {valeurs['nom']} (né(e) le {valeurs['naissance']}) "
            "existe déjà dans la base.",
            "danger",
        )
    return render_template(
        "personne_modification.html", personne=personne, valeurs=valeurs
    )


@bp.route("/personnes/<int:id_personne>/suppression", methods=["GET", "POST"])
@moderateur_requis
def suppression(id_personne):
    fiche = personne_queries.trouver_fiche(id_personne)
    if fiche is None:
        abort(404, description="Personne introuvable.")

    if request.method == "POST":
        personne_queries.supprimer(id_personne)
        flash("Personne supprimée.", "success")
        return redirect(url_for("main.index"))

    return render_template(
        "personne_suppression.html",
        personne=fiche.personne,
        dependances=personne_queries.compter_dependances(id_personne),
    )


@bp.route("/oeuvres/<int:id_oeuvre>/casting/ajouter", methods=["GET", "POST"])
@connexion_requise
def ajouter_casting(id_oeuvre):
    if request.method == "POST":
        resultat = personne_queries.ajouter_casting(
            request.form["id_personne"],
            id_oeuvre,
            request.form["nom_personnage"].strip(),
            request.form["type_role"],
            request.form.get("id_saison") or None,
        )
        if resultat is True:
            flash("Acteur ajouté au casting.", "success")
        elif resultat == "pas_de_saison":
            flash(
                "Impossible d'ajouter l'acteur : cette série n'a aucune saison.",
                "danger",
            )
        else:
            flash("Cet acteur joue déjà ce rôle dans ce volet.", "danger")
        return redirect(url_for("oeuvres.fiche", id_oeuvre=id_oeuvre))

    fiche = oeuvre_queries.trouver_fiche(id_oeuvre)
    if fiche is None:
        abort(404, description="Œuvre introuvable.")
    return render_template(
        "ajouter_casting.html",
        oeuvre=fiche.oeuvre,
        saisons=fiche.saisons,
        personnes=personne_queries.lister(),
        personnages=personne_queries.lister_personnages(),
    )


@bp.route("/oeuvres/<int:id_oeuvre>/realisateur/ajouter", methods=["GET", "POST"])
@connexion_requise
def ajouter_realisateur(id_oeuvre):
    if request.method == "POST":
        resultat = personne_queries.ajouter_realisateur(
            request.form["id_personne"],
            id_oeuvre,
            request.form.get("id_saison") or None,
        )
        if resultat is True:
            flash("Réalisateur ajouté.", "success")
        elif resultat == "pas_de_saison":
            flash(
                "Impossible d'ajouter le réalisateur : cette série n'a aucune saison.",
                "danger",
            )
        else:
            flash("Cette personne réalise déjà ce volet.", "danger")
        return redirect(url_for("oeuvres.fiche", id_oeuvre=id_oeuvre))

    fiche = oeuvre_queries.trouver_fiche(id_oeuvre)
    if fiche is None:
        abort(404, description="Œuvre introuvable.")
    return render_template(
        "ajouter_realisateur.html",
        oeuvre=fiche.oeuvre,
        saisons=fiche.saisons,
        personnes=personne_queries.lister(),
    )


@bp.route("/personnes/<int:id_personne>/photo/ajouter", methods=["GET", "POST"])
@connexion_requise
def ajouter_photo_personne(id_personne):
    url_retour = url_for("personnes.fiche", id_personne=id_personne)
    if request.method == "POST":
        chemin = fichiers_utils.enregistrer_image(
            request.files.get("fichier"), "personnes"
        )
        if chemin is None:
            flash("Choisissez une image JPEG, PNG ou WebP.", "danger")
        else:
            photo_queries.ajouter(
                request.form.get("libelle", "").strip() or None,
                chemin,
                request.form.get("est_couverture") == "on",
                id_personne=id_personne,
            )
            flash("Photo ajoutée.", "success")
            return redirect(url_retour)
    return render_template("ajouter_photo.html", url_retour=url_retour)
