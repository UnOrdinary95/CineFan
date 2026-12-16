import os
import secrets

from flask import current_app
from werkzeug.utils import secure_filename

EXTENSIONS_IMAGE = {".jpg", ".jpeg", ".png", ".webp"}


def enregistrer_image(fichier, sous_dossier):
    if fichier is None or not fichier.filename:
        return None
    extension = os.path.splitext(secure_filename(fichier.filename))[1].lower()
    if extension not in EXTENSIONS_IMAGE:
        return None
    nom = secrets.token_hex(8) + extension
    dossier_statique = current_app.static_folder
    if dossier_statique is None:
        raise RuntimeError("Le dossier statique de l'application n'est pas configuré.")
    dossier = os.path.join(dossier_statique, "img", sous_dossier)
    os.makedirs(dossier, exist_ok=True)
    fichier.save(os.path.join(dossier, nom))
    return f"img/{sous_dossier}/{nom}"
