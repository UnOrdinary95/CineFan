from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from queries import utilisateur_queries
from utils import securite_utils

bp = Blueprint("auth", __name__)

PSEUDO_MAX = 30
EMAIL_MAX = 254


@bp.route("/inscription", methods=["GET", "POST"])
def inscription():
    if request.method == "GET":
        return render_template("inscription.html")

    pseudo = request.form.get("pseudo", "").strip()
    email = request.form.get("email", "").strip()
    mot_de_passe = request.form.get("mot_de_passe", "")

    if not pseudo or not email or not mot_de_passe:
        flash("Tous les champs sont obligatoires.", "danger")
    elif len(pseudo) > PSEUDO_MAX or len(email) > EMAIL_MAX:
        flash("Pseudo ou email trop long.", "danger")
    elif len(mot_de_passe.encode()) > securite_utils.MOT_DE_PASSE_MAX_OCTETS:
        flash("Mot de passe trop long.", "danger")
    elif pseudo == securite_utils.pseudo_super_admin():
        flash("Ce pseudo est réservé.", "danger")
    elif utilisateur_queries.creer(pseudo, email, securite_utils.hacher(mot_de_passe)):
        flash("Inscription réussie, vous pouvez vous connecter.", "success")
        return redirect(url_for("auth.connexion"))
    else:
        flash("Ce pseudo ou cet email est déjà utilisé.", "danger")

    return render_template("inscription.html", pseudo=pseudo, email=email)


@bp.route("/connexion", methods=["GET", "POST"])
def connexion():
    if request.method == "GET":
        return render_template("connexion.html")

    pseudo = request.form.get("pseudo", "").strip()
    mot_de_passe = request.form.get("mot_de_passe", "")

    if securite_utils.est_super_admin(pseudo, mot_de_passe):
        session.clear()
        session["super_admin"] = True
        session["pseudo"] = pseudo
        return redirect(url_for("admin.panneau"))

    utilisateur = utilisateur_queries.trouver_par_pseudo(pseudo)

    if utilisateur is None or not securite_utils.verifier(
        mot_de_passe, utilisateur.mot_de_passe
    ):
        flash("Identifiants incorrects.", "danger")
    elif utilisateur.est_banni:
        flash("Ce compte est suspendu.", "danger")
    else:
        session.clear()
        session["id_utilisateur"] = utilisateur.id_utilisateur
        session["pseudo"] = utilisateur.pseudo
        return redirect(url_for("main.index"))

    return render_template("connexion.html", pseudo=pseudo)


@bp.route("/deconnexion", methods=["POST"])
def deconnexion():
    session.clear()
    flash("Vous êtes déconnecté.", "success")
    return redirect(url_for("main.index"))
