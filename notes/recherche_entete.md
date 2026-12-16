# Barre de recherche de l'en-tête (templates/base.html)

- La barre est dans l'en-tête (`base.html`), donc présente sur toutes les pages qui affichent la navigation. Elle envoie `GET /?q=...` : l'accueil affiche les œuvres dont le titre correspond et les personnes dont « prénom nom » correspond (`ILIKE`, voir `motif_recherche.md`).
- Elle est dans un bloc Jinja `{% block recherche %}`, que la page d'un genre redéfinit : le formulaire envoie alors vers `/genres/<id>` et cherche seulement dans les œuvres du genre (une personne n'a pas de genre).
- Elle est masquée pour le super admin (enfermé sur son panneau) et absente des pages de connexion et d'inscription, qui vident le bloc `navigation` qui la contient.
- Accueil : les listes défilent horizontalement (`.rangee`) pour les personnes ; les boutons « Ajouter une œuvre » et « Ajouter une personne » sont à droite du titre de leur section (`.entete-section`).
