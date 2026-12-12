# Formulaires : lecture des champs et réaffichage après erreur

## `request.form.get("pseudo", "").strip()`

- Si le champ est absent de la requête, `.get` renvoie la valeur par défaut `""`.
- La valeur par défaut est `""` et pas `None` : `None.strip()` plante.
- `""` est falsy en Python, donc `if not pseudo` attrape aussi le champ vide.
- `.strip()` enlève les espaces au début et à la fin. Sans lui, un pseudo composé d'espaces passe le test, et `"bob "` et `"bob"` seraient deux comptes différents.

## Tailles et contrôles côté serveur

- Les tailles sont limitées par le HTML (`maxlength`, `min`, `max`, `required`, `type="date"`) : un utilisateur qui passe par les pages du site ne peut pas les dépasser.
- Le code du navigateur n'est pas fiable (il peut être contourné ou modifié) : l'inscription (`routes/auth_route.py`) revérifie donc les longueurs du pseudo (30), de l'email (254) et du mot de passe (72 octets, voir `mot_de_passe.md`). C'est l'exemple de ce principe dans le projet.
- Ailleurs, les routes ne revérifient pas les limites du HTML : une requête envoyée à la main (curl, outils du navigateur) n'est pas un cas traité, elle provoque simplement une erreur.
- Le serveur contrôle surtout ce que le HTML ne peut pas empêcher : champ rempli d'espaces, aucun genre coché, doublons.
- La protection contre l'injection SQL reste obligatoire : toutes les requêtes sont paramétrées (`%s`), comme le demande le cours (`psycopg_cm.pdf`, diapo 10/12).

## Réafficher le formulaire avec `pseudo` et `email`

- En cas d'erreur, la route fait `render_template("inscription.html", pseudo=pseudo, email=email)` pour pré-remplir les champs (`value="{{ pseudo or '' }}"`) : l'utilisateur ne retape pas tout.
