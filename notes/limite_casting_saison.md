# Limite du modèle : casting et réalisation par saison

## Problème

Dans le schéma validé, `Jouer` et `Realiser` référencent seulement `Oeuvre` (`id_oeuvre`).
Pour une série, impossible de dire dans quelle saison un acteur joue ou un réalisateur intervient.

Le sujet demande pourtant :

- un acteur dont le personnage disparaît dans une saison peut réapparaître sous un autre personnage dans une autre saison ;
- une saison peut avoir plusieurs réalisateurs (exemple cité : The Walking Dead saison 3, 11 réalisateurs).

## Solution retenue

Même schéma que `Commentaire` (OU exclusif) : `Jouer` et `Realiser` remplacent `id_oeuvre` par `id_film` (référence `Film`) et gagnent une colonne `id_saison`.

- Film : `id_film` renseigné, `id_saison` à `NULL`.
- Saison d'une série : `id_saison` renseigné, `id_film` à `NULL`.
- `CHECK ((id_film IS NULL) != (id_saison IS NULL))` impose exactement un des deux.
- Deux `UNIQUE` (un par colonne) remplacent l'ancienne clé primaire, car une colonne nullable ne peut pas en faire partie.

## SQL

```sql
CREATE TABLE Realiser(
   id_personne INT NOT NULL REFERENCES Personne(id_personne) ON DELETE CASCADE,
   id_film INT REFERENCES Film(id_film) ON DELETE CASCADE,
   id_saison INT REFERENCES Saison(id_saison) ON DELETE CASCADE,
   CHECK ((id_film IS NULL) != (id_saison IS NULL)),
   UNIQUE (id_personne, id_film),
   UNIQUE (id_personne, id_saison)
);

CREATE TABLE Jouer(
   id_personne INT NOT NULL REFERENCES Personne(id_personne) ON DELETE CASCADE,
   id_personnage INT NOT NULL REFERENCES Personnage(id_personnage) ON DELETE CASCADE,
   id_film INT REFERENCES Film(id_film) ON DELETE CASCADE,
   id_saison INT REFERENCES Saison(id_saison) ON DELETE CASCADE,
   type_role VARCHAR(20) NOT NULL CHECK (type_role IN ('interpretation', 'doublage')),
   CHECK ((id_film IS NULL) != (id_saison IS NULL)),
   UNIQUE (id_personne, id_personnage, id_film),
   UNIQUE (id_personne, id_personnage, id_saison)
);
```

## Appliqué dans `dump.sql`

- `Realiser` et `Jouer` placées après `Film` et `Saison` (sinon `relation "saison" does not exist`).
- Vue `nb_films_par_acteur_genre` réécrite avec `id_film` (plus de jointure sur `Film`) et sans `ORDER BY` : le tri se fait dans la requête du site.
- Les deux autres vues sont inchangées.
- `INSERT` avec colonnes explicites : films en `id_film`, série 2 en `id_saison`, plus une ligne en saison 2 (changement de personnage).
- Ancienne version conservée dans `dump.sql.bak`.
- Migration du prototype : `j.id_oeuvre` devient `j.id_film` dans la fiche œuvre.

## Vérifié

Testé sur une copie du dump, dans un conteneur jetable : chargement sans erreur, vues inchangées,
OU exclusif refusé dans les deux cas invalides, doublon refusé, `id_film` vers une série refusé par la clé étrangère,
vue de l'indicateur 1 identique à celle de l'ancien dump.

## Compromis

Un acteur présent dans toutes les saisons d'une série demande une ligne par saison.

## Autres limites connues

- Rien n'empêche une même `Oeuvre` d'être à la fois dans `Film` et `Serie` (pas de trigger).
- `UNIQUE (id_utilisateur, id_film)` et `UNIQUE (id_utilisateur, id_saison)` limitent chaque utilisateur à un commentaire par volet. Le sujet ne le demande pas : c'est un choix.
