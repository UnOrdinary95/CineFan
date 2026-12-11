from flask import Flask

from routes.accueil import bp as bp_accueil

app = Flask(__name__)
app.register_blueprint(bp_accueil)

if __name__ == "__main__":
    app.run()
