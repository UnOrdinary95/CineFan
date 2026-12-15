# Personnes (acteurs / réalisateurs)

## Fiche personne
- Route : `/personnes/<int:id_personne>` (blueprint `personnes`).
- Requêtes :
  - Infos : `SELECT id_personne, nom, prenom, naissance FROM Personne WHERE id_personne = %s`
  - Photo : `SELECT * FROM Photo WHERE id_personne = %s AND est_couverture = TRUE`
  - Carrière acteur : jointure `Jouer` + `Oeuvre` + `Personnage`. Comme la table `Jouer` a `id_film` ou `id_saison` (pas `id_oeuvre`), on fait :
    `o.id_oeuvre = COALESCE(j.id_film, (SELECT id_serie FROM Saison WHERE id_saison = j.id_saison))`
  - Carrière réalisateur : idem avec `Realiser`.
- Template : `personne_fiche.html` (extends `base.html`).

## Création avec anti-doublon
- Route : `/personnes/creation` (GET/POST).
- Requête : `INSERT INTO Personne (nom, prenom, naissance) VALUES (%s, %s, %s) RETURNING id_personne`.
- Anti-doublon géré par la contrainte `UNIQUE(nom, prenom, naissance)` de la table `Personne` -> on capture `psycopg2.errors.UniqueViolation` dans un `try/except` et on affiche un message flash `danger`.
- Template : `personne_creation.html`.

## Ajout au casting
- Route : `/oeuvres/<int:id_oeuvre>/casting/ajouter` (GET/POST).
- Logique :
  1. Vérifier l'existence du personnage (`SELECT id_personnage FROM Personnage WHERE nom_personnage = %s`), sinon l'insérer avec `RETURNING id_personnage`.
  2. Vérifier si l'œuvre est une série (`SELECT id_serie FROM Serie WHERE id_serie = %s`).
  3. Film → `INSERT INTO Jouer (id_personne, id_personnage, id_film, type_role)`.
     Série → `INSERT INTO Jouer (id_personne, id_personnage, id_saison, type_role)` (première saison par défaut).
- `UniqueViolation` -> « Cet acteur joue déjà ce rôle dans ce film ».
- Templates : `ajouter_casting.html`.

## Ajout d'un réalisateur
- Route : `/oeuvres/<int:id_oeuvre>/realisateur/ajouter` (GET/POST).
- Même principe : film -> `INSERT INTO Realiser (id_personne, id_film)`, série → `INSERT INTO Realiser (id_personne, id_saison)`.
- Template : `ajouter_realisateur.html`.