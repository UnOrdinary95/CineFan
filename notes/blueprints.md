# Blueprints Flask

- Mettre toutes les routes dans `main.py` donnerait un gros fichier difficile à relire sur le long terme.
- On sépare donc les routes par fonctionnalité (`auth`, plus tard `oeuvres`, `personnes`...), chacune dans son fichier de `routes/`. Dans Flask, ce sont des blueprints.
- Un blueprint se déclare avec `bp = Blueprint("auth", __name__)` et ses routes avec `@bp.route(...)`, comme `@app.route(...)` mais sans dépendre de l'application.
- `main.py` les rassemble avec `app.register_blueprint(bp)`.
- Le nom du blueprint préfixe celui de la route : `url_for("auth.inscription")`.
- Les blueprints ne sont pas dans le cours (`flask_cm.pdf` met les routes sur `app`) : c'est un écart justifié par la lisibilité
