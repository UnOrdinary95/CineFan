from functools import wraps

from flask import flash, redirect, session, url_for


def connexion_requise(fonction):
    @wraps(fonction)
    def enveloppe(*args, **kwargs):
        if "id_utilisateur" not in session:
            flash("Vous devez être connecté pour effectuer cette action.", "danger")
            return redirect(url_for("auth.connexion"))
        return fonction(*args, **kwargs)

    return enveloppe
