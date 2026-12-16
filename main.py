import os
import secrets

from flask import (
    Flask,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.exceptions import NotFound

from queries import utilisateur_queries
from routes.admin_route import bp as bp_admin
from routes.auth_route import bp as bp_auth
from routes.genre_route import bp as bp_genres
from routes.main_route import bp as bp_main
from routes.moderation_route import bp as bp_moderation
from routes.oeuvre_route import bp as bp_oeuvres
from routes.personne_route import bp as bp_personnes
from routes.profil_route import bp as bp_profils
from routes.stats_route import bp as bp_stats

try:
    from dotenv import load_dotenv
except ImportError:
    pass
else:
    load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(32))
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

app.register_blueprint(bp_admin)
app.register_blueprint(bp_moderation)
app.register_blueprint(bp_main)
app.register_blueprint(bp_auth)
app.register_blueprint(bp_genres)
app.register_blueprint(bp_oeuvres)
app.register_blueprint(bp_stats)
app.register_blueprint(bp_personnes)
app.register_blueprint(bp_profils)


POINTS_ENTREE_SUPER_ADMIN = {"admin.panneau", "admin.promouvoir", "admin.retrograder"}
POINTS_ENTREE_COMMUNS = {"auth.deconnexion", "static"}


@app.before_request
def enfermer_super_admin():
    if not session.get("super_admin"):
        return None
    if request.endpoint in POINTS_ENTREE_SUPER_ADMIN | POINTS_ENTREE_COMMUNS:
        return None
    return redirect(url_for("admin.panneau"))


@app.before_request
def verifier_compte():
    g.est_moderateur = False
    if request.endpoint == "static" or "id_utilisateur" not in session:
        return None
    droits = utilisateur_queries.trouver_droits(session["id_utilisateur"])
    if droits is None or droits.est_banni:
        session.clear()
        flash("Ce compte est suspendu.", "danger")
        return redirect(url_for("auth.connexion"))
    g.est_moderateur = droits.est_moderateur
    return None


@app.errorhandler(413)
def fichier_trop_volumineux(erreur):
    return render_template(
        "404.html", message="Fichier trop volumineux (5 Mo maximum)."
    ), 413


@app.errorhandler(404)
def page_introuvable(erreur):
    message = erreur.description
    if message == NotFound.description:
        message = "Page introuvable."
    return render_template("404.html", message=message), 404


if __name__ == "__main__":
    app.run()
