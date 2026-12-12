import os
import secrets

from flask import Flask, render_template
from werkzeug.exceptions import NotFound

from routes.auth_route import bp as bp_auth
from routes.main_route import bp as bp_main

try:
    from dotenv import load_dotenv
except ImportError:
    pass
else:
    load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(32))

app.register_blueprint(bp_main)
app.register_blueprint(bp_auth)


@app.errorhandler(404)
def page_introuvable(erreur):
    message = erreur.description
    if message == NotFound.description:
        message = "Page introuvable."
    return render_template("404.html", message=message), 404


if __name__ == "__main__":
    app.run()
