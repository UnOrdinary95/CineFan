from flask import Blueprint, render_template

bp = Blueprint("accueil", __name__)


@bp.route("/")
def accueil():
    return render_template("accueil.html")
