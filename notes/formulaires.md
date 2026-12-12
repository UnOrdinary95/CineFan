# Formulaires : lecture des champs et réaffichage après erreur

## `request.form.get("pseudo", "").strip()`

- Si le champ est absent de la requête, `.get` renvoie la valeur par défaut `""`.
- La valeur par défaut est `""` et pas `None` : `None.strip()` plante.
- `""` est falsy en Python, donc `if not pseudo` attrape aussi le champ vide.
- `.strip()` enlève les espaces au début et à la fin. Sans lui, un pseudo composé d'espaces passe le test, et `"bob "` et `"bob"` seraient deux comptes différents.

## Vérifier les tailles aussi côté serveur

- Les `maxlength` et `required` du HTML ne protègent que l'utilisateur honnête : on peut envoyer la requête sans passer par le formulaire.
- La route revérifie donc les longueurs (pseudo 30, email 254, mot de passe 72 octets). Sans ça, un pseudo trop long provoque une erreur 500 de la base.
- Principe du cours : « On ne fait JAMAIS confiance à une donnée rentrée par l'utilisateur » (`psycopg_cm.pdf`, page 15 du PDF, diapo 10/12).

## Réafficher le formulaire avec `pseudo` et `email`

- En cas d'erreur, la route fait `render_template("inscription.html", pseudo=pseudo, email=email)` pour pré-remplir les champs (`value="{{ pseudo or '' }}"`) : l'utilisateur ne retape pas tout.
