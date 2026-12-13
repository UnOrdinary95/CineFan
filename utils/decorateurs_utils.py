from functools import wraps

from flask import flash, redirect, session, url_for

from queries import utilisateur_queries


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
        droits = utilisateur_queries.trouver_droits(session["id_utilisateur"])
        if droits is None or droits.est_banni:
            session.clear()
            flash("Ce compte est suspendu.", "danger")
            return redirect(url_for("auth.connexion"))
        if not droits.est_moderateur:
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
