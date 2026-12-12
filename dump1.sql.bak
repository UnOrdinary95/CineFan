DROP TABLE IF EXISTS
    Utilisateur,
    Personne,
    Personnage,
    Oeuvre,
    Photo,
    Realiser,
    Jouer,
    Apprecier,
    Genre,
    Classer,
    Serie,
    Saison,
    Saga,
    Film,
    Commentaire
CASCADE;

-----

CREATE TABLE Utilisateur(
   id_utilisateur SERIAL PRIMARY KEY,
   pseudo VARCHAR(30) NOT NULL UNIQUE,
   email VARCHAR(254) NOT NULL UNIQUE,
   mot_de_passe VARCHAR(255) NOT NULL,
   est_moderateur BOOLEAN NOT NULL DEFAULT FALSE,
   est_banni BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE Personne(
   id_personne SERIAL PRIMARY KEY,
   nom VARCHAR(50) NOT NULL,
   prenom VARCHAR(50) NOT NULL,
   naissance DATE NOT NULL,
   id_utilisateur INT REFERENCES Utilisateur(id_utilisateur) ON DELETE SET NULL,
   UNIQUE(nom, prenom, naissance)
);

CREATE TABLE Personnage(
   id_personnage SERIAL PRIMARY KEY,
   nom_personnage VARCHAR(50) NOT NULL
);

CREATE TABLE Oeuvre(
   id_oeuvre SERIAL PRIMARY KEY,
   titre VARCHAR(255) NOT NULL,
   date_parution DATE,
   synopsis TEXT,
   id_utilisateur INT REFERENCES Utilisateur(id_utilisateur) ON DELETE SET NULL,
   id_oeuvre_origine INT REFERENCES Oeuvre(id_oeuvre),
   type_lien VARCHAR(30),
   UNIQUE(titre, date_parution),
   CHECK ((id_oeuvre_origine IS NULL) = (type_lien IS NULL)),
   CHECK (id_oeuvre_origine != id_oeuvre)
);

CREATE TABLE Photo(
   id_photo SERIAL PRIMARY KEY,
   libelle VARCHAR(255),
   chemin VARCHAR(255) NOT NULL,
   est_couverture BOOLEAN NOT NULL DEFAULT FALSE,
   id_personne INT REFERENCES Personne(id_personne) ON DELETE CASCADE,
   id_oeuvre INT REFERENCES Oeuvre(id_oeuvre) ON DELETE CASCADE,
   CHECK ((id_personne IS NULL) != (id_oeuvre IS NULL))
);

CREATE TABLE Apprecier(
   id_oeuvre INT NOT NULL REFERENCES Oeuvre(id_oeuvre) ON DELETE CASCADE,
   id_utilisateur INT NOT NULL REFERENCES Utilisateur(id_utilisateur) ON DELETE CASCADE,
   PRIMARY KEY(id_oeuvre, id_utilisateur)
);

CREATE TABLE Genre(
   id_genre SERIAL PRIMARY KEY,
   libelle VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE Classer(
   id_oeuvre INT NOT NULL REFERENCES Oeuvre(id_oeuvre) ON DELETE CASCADE,
   id_genre INT NOT NULL REFERENCES Genre(id_genre) ON DELETE CASCADE,
   PRIMARY KEY(id_oeuvre, id_genre)
);

CREATE TABLE Serie (
    id_serie INT PRIMARY KEY REFERENCES Oeuvre(id_oeuvre) ON DELETE CASCADE
);

CREATE TABLE Saison(
   id_saison SERIAL PRIMARY KEY,
   numero INT NOT NULL,
   date_premiere_episode DATE,
   id_serie INT NOT NULL REFERENCES Serie(id_serie) ON DELETE CASCADE,
   UNIQUE (id_serie, numero)
);

CREATE TABLE Saga(
   id_saga SERIAL PRIMARY KEY,
   titre VARCHAR(255) NOT NULL
);

CREATE TABLE Film(
   id_film INT PRIMARY KEY REFERENCES Oeuvre(id_oeuvre) ON DELETE CASCADE,
   id_saga INT REFERENCES Saga(id_saga) ON DELETE SET NULL
);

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

CREATE TABLE Commentaire(
   id_commentaire SERIAL PRIMARY KEY,
   texte TEXT NOT NULL,
   date_publication TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
   id_utilisateur INT NOT NULL REFERENCES Utilisateur(id_utilisateur) ON DELETE CASCADE,
   id_saison INT REFERENCES Saison(id_saison) ON DELETE CASCADE,
   id_film INT REFERENCES Film(id_film) ON DELETE CASCADE,
   CHECK ((id_saison IS NULL) != (id_film IS NULL)),
   UNIQUE (id_utilisateur, id_film),
   UNIQUE (id_utilisateur, id_saison)
);

-----

-- Pour chaque acteur et pour chaque genre, le nombre de volets de type film dans lesquels
-- il a joué, avec un tri par nombre de films décroissant.
CREATE VIEW nb_films_par_acteur_genre AS (
    SELECT j.id_personne, cl.id_genre, COUNT(DISTINCT j.id_film) AS nb_films
    FROM Jouer j
    JOIN Classer cl ON cl.id_oeuvre = j.id_film
    WHERE j.id_film IS NOT NULL
    GROUP BY j.id_personne, cl.id_genre
);

-- Pour chaque utilisateur, le nombre de commentaires rédigés et le nombre d’œuvres
-- différentes ayant fait l’objet d’au moins un de ses commentaires
CREATE VIEW stats_commentaires_par_utilisateur AS (
    SELECT U.id_utilisateur, COUNT(id_commentaire) AS nb_commentaires, COUNT(F.id_film) + COUNT(DISTINCT S.id_serie) AS nb_oeuvres FROM Utilisateur U
    LEFT JOIN Commentaire C on U.id_utilisateur = C.id_utilisateur
    LEFT JOIN Film F on C.id_film = F.id_film
    LEFT JOIN Saison S on C.id_saison = S.id_saison
    GROUP BY U.id_utilisateur
);

-- pour chaque genre, le nombre moyen de commentaires rédigés par utilisateur, en ne
-- considérant que les utilisateurs ayant commenté au moins un volet d’une œuvre de ce
-- genre.
CREATE VIEW moy_commentaires_par_utilisateur_genre AS (
    SELECT id_genre, AVG(nb_commentaires) AS moy_commentaires FROM (
        SELECT CL.id_genre, COUNT(C.id_commentaire) AS nb_commentaires FROM Commentaire C
        LEFT JOIN Saison S ON C.id_saison = S.id_saison
        JOIN Classer CL ON (
            CL.id_oeuvre = C.id_film
            OR CL.id_oeuvre = S.id_serie
        )
        GROUP BY CL.id_genre, C.id_utilisateur
    ) AS sous_req
    GROUP BY id_genre
);

-----
INSERT INTO Utilisateur (pseudo, email, mot_de_passe, est_moderateur) VALUES
('alice', 'alice@cinefan.fr', 'hash_motdepasse1', TRUE);

INSERT INTO Utilisateur (pseudo, email, mot_de_passe, est_banni) VALUES
('john', 'john@cinefan.fr', 'hash_motdepasse2', TRUE);

INSERT INTO Utilisateur (pseudo, email, mot_de_passe) VALUES
('chloe', 'chloe@cinefan.fr', 'hash_motdepasse3');

INSERT INTO Personne (nom, prenom, naissance, id_utilisateur) VALUES
('Noiret', 'Camille', '1981-03-04', 1),
('Moreau', 'Sacha', '1993-08-16', 2),
('Martin', 'Lina', '1978-05-21', NULL);

INSERT INTO Personnage (nom_personnage) VALUES
('Capitaine Nova'),
('Robot Z'),
('Inspectrice Vega');

INSERT INTO Oeuvre (titre, date_parution, id_utilisateur) VALUES
('Échos de Mars', '2023-01-10', 1),
('Chroniques de Mars', '2024-03-02', 2);

INSERT INTO Oeuvre (titre, date_parution, id_utilisateur, id_oeuvre_origine, type_lien) VALUES
('Échos de Mars II', '2025-07-12', 1, 1, 'suite');

INSERT INTO Oeuvre (titre) VALUES ('Nuit blanche');

INSERT INTO Photo (libelle, chemin, est_couverture, id_personne) VALUES
('Portrait de Camille Noiret', 'photos/camille.jpg', TRUE, 1);

INSERT INTO Photo (libelle, chemin, est_couverture, id_oeuvre) VALUES
('Affiche officielle du film', 'photos/mars.jpg', TRUE, 1);

INSERT INTO Photo (chemin, id_oeuvre) VALUES
('photos/mars_coulisses.jpg', 1),
('photos/chroniques.jpg', 2);

INSERT INTO Genre (libelle) VALUES
('Science-fiction'),
('Aventure'),
('Thriller');

INSERT INTO Saga (titre) VALUES ('Cycle de Mars');

INSERT INTO Serie (id_serie) VALUES  (2);

INSERT INTO Saison (numero, date_premiere_episode, id_serie) VALUES
(1, '2024-03-02', 2),
(2, NULL, 2);

INSERT INTO Film (id_film, id_saga) VALUES
(1, 1),
(3, 1),
(4, NULL);

INSERT INTO Realiser (id_personne, id_film, id_saison) VALUES
(2, 1, NULL),
(2, 3, NULL),
(3, NULL, 1),
(1, 4, NULL);

INSERT INTO Jouer (id_personne, id_personnage, id_film, id_saison, type_role) VALUES
(1, 1, 1, NULL, 'interpretation'),
(1, 2, 1, NULL, 'doublage'),
(1, 1, 3, NULL, 'interpretation'),
(1, 1, 4, NULL, 'interpretation'),
(2, 3, 3, NULL, 'interpretation'),
(3, 3, NULL, 1, 'interpretation'),
(3, 1, NULL, 2, 'interpretation');

INSERT INTO Apprecier (id_oeuvre, id_utilisateur) VALUES
(1, 1),
(3, 2),
(2, 3);

INSERT INTO Classer (id_oeuvre, id_genre) VALUES
(1, 1),
(1, 2),
(2, 1),
(3, 1),
(3, 2),
(4, 3);

INSERT INTO Commentaire (texte, id_utilisateur, id_saison, id_film) VALUES
('Excellent film !', 1, NULL, 1),
('Très bonne première saison.', 1, 1, NULL),
('Une deuxième saison réussie.', 1, 2, NULL),
('Un film intéressant.', 2, NULL, 1),
('Une suite convaincante.', 2, NULL, 3),
('Bonne série', 2, 1, NULL);
