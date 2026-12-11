from flask import Flask, render_template
from werkzeug.exceptions import NotFound

from routes.accueil import bp as bp_main

app = Flask(__name__)
app.register_blueprint(bp_main)


@app.errorhandler(404)
def page_introuvable(erreur):
    message = erreur.description
    if message == NotFound.description:
        message = "Page introuvable."
    return render_template("404.html", message=message), 404


if __name__ == "__main__":
    app.run()
