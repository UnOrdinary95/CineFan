from functools import wraps

from flask import flash, g, redirect, session, url_for


def connexion_requise(fonction):
    @wraps(fonction)
    def enveloppe(*args, **kwargs):
        if "id_utilisateur" not in session:
            flash("Vous devez être connecté pour effectuer cette action.", "danger")
            return redirect(url_for("auth.connexion"))
        return fonction(*args, **kwargs)

    return enveloppe


def moderateur_requis(fonction):
    @wraps(fonction)
    def enveloppe(*args, **kwargs):
        if "id_utilisateur" not in session:
            flash("Vous devez être connecté pour effectuer cette action.", "danger")
            return redirect(url_for("auth.connexion"))
        if not g.est_moderateur:
            flash("Accès réservé aux modérateurs.", "danger")
            return redirect(url_for("main.index"))
        return fonction(*args, **kwargs)

    return enveloppe


def super_admin_requis(fonction):
    @wraps(fonction)
    def enveloppe(*args, **kwargs):
        if not session.get("super_admin"):
            flash("Accès réservé au super admin.", "danger")
            return redirect(url_for("main.index"))
        return fonction(*args, **kwargs)

    return enveloppe
