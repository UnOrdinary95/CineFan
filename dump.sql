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
   date_parution DATE NOT NULL,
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
INSERT INTO Utilisateur (pseudo, email, mot_de_passe, est_moderateur, est_banni) VALUES
('alice', 'alice@cinefan.fr', '$2b$12$6EM9xEjoY4k77ucLz9SfXu1CB2l5At63TkkfxVibhM3VMBtbXyI46', TRUE, FALSE),
('john', 'john@cinefan.fr', '$2b$12$I5J7wAYO71XaNCULqI9BY.nSPjSIl/HfybDYcQ8uNjnUfFssRSLrS', FALSE, TRUE),
('chloe', 'chloe@cinefan.fr', '$2b$12$AT96bBFnbY33SZdV94gaJOIYxdrMKPMCjjBrEACBC12IwRUt5ttPy', FALSE, FALSE);

INSERT INTO Genre (id_genre, libelle) VALUES
(1, 'Action'),
(2, 'Aventure'),
(3, 'Science-fiction'),
(4, 'Super-héros'),
(5, 'Fantastique'),
(6, 'Drame'),
(7, 'Comédie'),
(8, 'Animation'),
(9, 'Crime'),
(10, 'Thriller'),
(11, 'Horreur');

INSERT INTO Personne (id_personne, nom, prenom, naissance) VALUES
(1, 'Downey Jr.', 'Robert', '1965-04-04'),
(2, 'Evans', 'Chris', '1981-06-13'),
(3, 'Hemsworth', 'Chris', '1983-08-11'),
(4, 'Johansson', 'Scarlett', '1984-11-22'),
(5, 'Ruffalo', 'Mark', '1967-11-22'),
(6, 'Cumberbatch', 'Benedict', '1976-07-19'),
(7, 'Holland', 'Tom', '1996-06-01'),
(8, 'Boseman', 'Chadwick', '1976-11-29'),
(9, 'Brolin', 'Josh', '1968-02-12'),
(10, 'Larson', 'Brie', '1989-10-01'),
(11, 'Pratt', 'Chris', '1979-06-21'),
(12, 'Favreau', 'Jon', '1966-10-19'),
(13, 'Atwell', 'Hayley', '1982-04-05'),
(14, 'Jackson', 'Samuel L.', '1948-12-21'),
(15, 'Wright', 'Jeffrey', '1965-12-07'),
(16, 'Waititi', 'Taika', '1975-08-16'),
(17, 'Russo', 'Anthony', '1970-02-03'),
(18, 'Russo', 'Joe', '1971-07-08'),
(19, 'Branagh', 'Kenneth', '1960-12-10'),
(20, 'Johnston', 'Joe', '1950-05-13'),
(21, 'Whedon', 'Joss', '1964-06-23'),
(22, 'Black', 'Shane', '1961-12-16'),
(23, 'Gunn', 'James', '1966-08-05'),
(24, 'Reed', 'Peyton', '1964-07-03'),
(25, 'Derrickson', 'Scott', '1966-07-16'),
(26, 'Watts', 'Jon', '1981-06-28'),
(27, 'Coogler', 'Ryan', '1986-05-23'),
(28, 'Gilligan', 'Vince', '1967-02-10'),
(29, 'Cranston', 'Bryan', '1956-03-07'),
(30, 'Paul', 'Aaron', '1979-08-27'),
(31, 'Odenkirk', 'Bob', '1962-10-22'),
(32, 'Banks', 'Jonathan', '1947-01-31'),
(33, 'Astier', 'Alexandre', '1974-06-16'),
(34, 'Hanks', 'Tom', '1956-07-09'),
(35, 'Allen', 'Tim', '1953-06-13'),
(36, 'Lasseter', 'John', '1957-01-12');

INSERT INTO Personnage (id_personnage, nom_personnage) VALUES
(1, 'Tony Stark / Iron Man'),
(2, 'Steve Rogers / Captain America'),
(3, 'Thor'),
(4, 'Natasha Romanoff / Black Widow'),
(5, 'Bruce Banner / Hulk'),
(6, 'Stephen Strange / Doctor Strange'),
(7, 'Peter Parker / Spider-Man'),
(8, 'T''Challa / Black Panther'),
(9, 'Thanos'),
(10, 'Carol Danvers / Captain Marvel'),
(11, 'Peter Quill / Star-Lord'),
(12, 'Happy Hogan'),
(13, 'Korg'),
(14, 'Peggy Carter'),
(15, 'Nick Fury'),
(16, 'Peggy Carter / Captain Carter'),
(17, 'T''Challa / Star-Lord'),
(18, 'Uatu, le Gardien'),
(19, 'Woody'),
(20, 'Buzz l''Éclair'),
(21, 'Walter White'),
(22, 'Jesse Pinkman'),
(23, 'Saul Goodman'),
(24, 'Jimmy McGill / Saul Goodman'),
(25, 'Mike Ehrmantraut'),
(26, 'Arthur Pendragon');

INSERT INTO Saga (id_saga, titre) VALUES
(1, 'Marvel Cinematic Universe');

INSERT INTO Oeuvre (id_oeuvre, titre, date_parution, synopsis, id_utilisateur) VALUES
(1, 'Iron Man', '2008-04-30', 'Tony Stark devient Iron Man.', 1),
(2, 'Iron Man 2', '2010-04-28', 'Tony Stark fait face à Whiplash.', 1),
(3, 'Thor', '2011-04-27', 'Thor est banni sur Terre.', 1),
(4, 'Captain America: The First Avenger', '2011-08-17', 'Steve Rogers devient Captain America.', 1),
(5, 'Avengers', '2012-04-25', 'Les héros s''unissent pour la première fois.', 1),
(6, 'Iron Man 3', '2013-04-24', 'Tony Stark affronte le Mandarien.', 1),
(7, 'Thor: The Dark World', '2013-10-30', 'Thor affronte les Elfes Noirs.', 1),
(8, 'Captain America: The Winter Soldier', '2014-03-26', 'Steve Rogers découvre l''Hydra.', 1),
(9, 'Les Gardiens de la Galaxie', '2014-08-13', 'Star-Lord et sa bande sauvent la galaxie.', 1),
(10, 'Avengers: Age of Ultron', '2015-04-22', 'Ultron veut détruire l''humanité.', 1),
(11, 'Ant-Man', '2015-07-14', 'Scott Lang devient Ant-Man.', 1),
(12, 'Captain America: Civil War', '2016-04-27', 'Les Avengers se déchirent.', 1),
(13, 'Doctor Strange', '2016-10-26', 'Stephen Strange découvre la magie.', 1),
(14, 'Spider-Man: Homecoming', '2017-07-05', 'Peter Parker retourne au lycée.', 1),
(15, 'Thor: Ragnarok', '2017-10-25', 'Thor doit sauver Asgard.', 1),
(16, 'Black Panther', '2018-02-14', 'T''Challa devient roi du Wakanda.', 1),
(17, 'Avengers: Infinity War', '2018-04-25', 'Thanos veut les pierres d''infinité.', 1),
(18, 'Ant-Man et la Guêpe', '2018-07-18', 'Hope et Scott s''allient.', 1),
(19, 'Captain Marvel', '2019-03-06', 'Carol Danvers découvre ses pouvoirs.', 1),
(20, 'Avengers: Endgame', '2019-04-24', 'Les Avengers tentent de réparer le blip.', 1),
(21, 'Spider-Man: Far From Home', '2019-07-03', 'Peter Parker voyage en Europe.', 1),
(22, 'Toy Story', '1995-11-22', 'Les jouets d''Andy prennent vie dès que les humains ont le dos tourné. Le cow-boy Woody voit sa place de jouet préféré menacée par l''arrivée de Buzz l''Éclair.', 3),
(23, 'El Camino : un film Breaking Bad', '2019-10-11', 'Après sa fuite, Jesse Pinkman tente de repartir de zéro et d''échapper à la police.', 2),
(24, 'Breaking Bad', '2008-01-20', 'Un professeur de chimie atteint d''un cancer se lance dans la fabrication de méthamphétamine pour assurer l''avenir de sa famille.', 1),
(25, 'Better Call Saul', '2015-02-08', 'Avant de devenir Saul Goodman, l''avocat Jimmy McGill tente de se faire un nom à Albuquerque.', 1),
(26, 'The Walking Dead', '2010-10-31', 'Après une apocalypse zombie, un adjoint du shérif se réveille dans un monde dévasté et tente de survivre avec un groupe de rescapés.', 3),
(27, 'Kaamelott', '2005-01-03', 'Série humoristique qui revisite la légende arthurienne : le roi Arthur peine à gouverner Kaamelott et à trouver le Graal.', 3),
(28, 'What If...?', '2021-08-11', 'Série d''animation de l''univers Marvel qui imagine des versions alternatives d''événements du MCU, racontées par le Gardien.', 1);

-- Liens de suite et de spin-off entre oeuvres
UPDATE Oeuvre SET id_oeuvre_origine = 1, type_lien = 'suite' WHERE id_oeuvre = 2;
UPDATE Oeuvre SET id_oeuvre_origine = 2, type_lien = 'suite' WHERE id_oeuvre = 6;
UPDATE Oeuvre SET id_oeuvre_origine = 3, type_lien = 'suite' WHERE id_oeuvre = 7;
UPDATE Oeuvre SET id_oeuvre_origine = 4, type_lien = 'suite' WHERE id_oeuvre = 8;
UPDATE Oeuvre SET id_oeuvre_origine = 8, type_lien = 'suite' WHERE id_oeuvre = 12;
UPDATE Oeuvre SET id_oeuvre_origine = 5, type_lien = 'suite' WHERE id_oeuvre = 10;
UPDATE Oeuvre SET id_oeuvre_origine = 10, type_lien = 'suite' WHERE id_oeuvre = 17;
UPDATE Oeuvre SET id_oeuvre_origine = 17, type_lien = 'suite' WHERE id_oeuvre = 20;
UPDATE Oeuvre SET id_oeuvre_origine = 11, type_lien = 'suite' WHERE id_oeuvre = 18;
UPDATE Oeuvre SET id_oeuvre_origine = 14, type_lien = 'suite' WHERE id_oeuvre = 21;
UPDATE Oeuvre SET id_oeuvre_origine = 24, type_lien = 'spin-off' WHERE id_oeuvre = 25;
UPDATE Oeuvre SET id_oeuvre_origine = 24, type_lien = 'suite' WHERE id_oeuvre = 23;

INSERT INTO Film (id_film, id_saga) VALUES
(1, 1),
(2, 1),
(3, 1),
(4, 1),
(5, 1),
(6, 1),
(7, 1),
(8, 1),
(9, 1),
(10, 1),
(11, 1),
(12, 1),
(13, 1),
(14, 1),
(15, 1),
(16, 1),
(17, 1),
(18, 1),
(19, 1),
(20, 1),
(21, 1),
(22, NULL),
(23, NULL);

INSERT INTO Serie (id_serie) VALUES
(24),
(25),
(26),
(27),
(28);

INSERT INTO Saison (id_saison, numero, date_premiere_episode, id_serie) VALUES
(1, 1, '2008-01-20', 24),
(2, 2, '2009-03-08', 24),
(3, 3, '2010-03-21', 24),
(4, 4, '2011-07-17', 24),
(5, 5, '2012-07-15', 24),
(6, 1, '2015-02-08', 25),
(7, 2, '2016-02-15', 25),
(8, 3, '2017-04-10', 25),
(9, 4, '2018-08-06', 25),
(10, 5, '2020-02-23', 25),
(11, 6, '2022-04-18', 25),
(12, 1, '2010-10-31', 26),
(13, 2, '2011-10-16', 26),
(14, 3, '2012-10-14', 26),
(15, 1, '2005-01-03', 27),
(16, 2, NULL, 27),
(17, 1, '2021-08-11', 28),
(18, 2, '2023-12-22', 28),
(19, 3, '2024-12-22', 28);

INSERT INTO Classer (id_oeuvre, id_genre) VALUES
(1, 1),
(1, 2),
(1, 3),
(1, 4),
(2, 1),
(2, 2),
(2, 3),
(2, 4),
(3, 1),
(3, 2),
(3, 3),
(3, 4),
(3, 5),
(4, 1),
(4, 2),
(4, 3),
(4, 4),
(5, 1),
(5, 2),
(5, 3),
(5, 4),
(6, 1),
(6, 2),
(6, 3),
(6, 4),
(7, 1),
(7, 2),
(7, 3),
(7, 4),
(7, 5),
(8, 1),
(8, 2),
(8, 3),
(8, 4),
(9, 1),
(9, 2),
(9, 3),
(9, 4),
(9, 7),
(10, 1),
(10, 2),
(10, 3),
(10, 4),
(11, 1),
(11, 2),
(11, 3),
(11, 4),
(11, 7),
(12, 1),
(12, 2),
(12, 3),
(12, 4),
(13, 1),
(13, 2),
(13, 3),
(13, 4),
(13, 5),
(14, 1),
(14, 2),
(14, 3),
(14, 4),
(14, 7),
(15, 1),
(15, 2),
(15, 3),
(15, 4),
(15, 7),
(16, 1),
(16, 2),
(16, 3),
(16, 4),
(17, 1),
(17, 2),
(17, 3),
(17, 4),
(18, 1),
(18, 2),
(18, 3),
(18, 4),
(18, 7),
(19, 1),
(19, 2),
(19, 3),
(19, 4),
(20, 1),
(20, 2),
(20, 3),
(20, 4),
(21, 1),
(21, 2),
(21, 3),
(21, 4),
(21, 7),
(22, 8),
(22, 7),
(22, 2),
(23, 6),
(23, 9),
(23, 10),
(24, 6),
(24, 9),
(24, 10),
(25, 6),
(25, 9),
(26, 6),
(26, 11),
(26, 10),
(27, 7),
(27, 5),
(28, 8),
(28, 4),
(28, 3);

INSERT INTO Realiser (id_personne, id_film, id_saison) VALUES
(12, 1, NULL),
(12, 2, NULL),
(19, 3, NULL),
(20, 4, NULL),
(21, 5, NULL),
(22, 6, NULL),
(17, 8, NULL),
(18, 8, NULL),
(23, 9, NULL),
(21, 10, NULL),
(24, 11, NULL),
(17, 12, NULL),
(18, 12, NULL),
(25, 13, NULL),
(26, 14, NULL),
(16, 15, NULL),
(27, 16, NULL),
(17, 17, NULL),
(18, 17, NULL),
(24, 18, NULL),
(17, 20, NULL),
(18, 20, NULL),
(26, 21, NULL),
(36, 22, NULL),
(28, 23, NULL),
(28, NULL, 1),
(28, NULL, 4),
(28, NULL, 5),
(28, NULL, 6),
(33, NULL, 15),
(33, NULL, 16);

INSERT INTO Jouer (id_personne, id_personnage, id_film, id_saison, type_role) VALUES
(1, 1, 1, NULL, 'interpretation'),
(1, 1, 2, NULL, 'interpretation'),
(1, 1, 5, NULL, 'interpretation'),
(1, 1, 6, NULL, 'interpretation'),
(1, 1, 10, NULL, 'interpretation'),
(1, 1, 12, NULL, 'interpretation'),
(1, 1, 17, NULL, 'interpretation'),
(1, 1, 20, NULL, 'interpretation'),
(2, 2, 4, NULL, 'interpretation'),
(2, 2, 5, NULL, 'interpretation'),
(2, 2, 8, NULL, 'interpretation'),
(2, 2, 10, NULL, 'interpretation'),
(2, 2, 12, NULL, 'interpretation'),
(2, 2, 17, NULL, 'interpretation'),
(2, 2, 20, NULL, 'interpretation'),
(3, 3, 3, NULL, 'interpretation'),
(3, 3, 5, NULL, 'interpretation'),
(3, 3, 7, NULL, 'interpretation'),
(3, 3, 10, NULL, 'interpretation'),
(3, 3, 15, NULL, 'interpretation'),
(3, 3, 17, NULL, 'interpretation'),
(3, 3, 20, NULL, 'interpretation'),
(4, 4, 2, NULL, 'interpretation'),
(4, 4, 5, NULL, 'interpretation'),
(4, 4, 8, NULL, 'interpretation'),
(4, 4, 10, NULL, 'interpretation'),
(4, 4, 12, NULL, 'interpretation'),
(4, 4, 17, NULL, 'interpretation'),
(4, 4, 20, NULL, 'interpretation'),
(5, 5, 5, NULL, 'interpretation'),
(5, 5, 10, NULL, 'interpretation'),
(5, 5, 15, NULL, 'interpretation'),
(5, 5, 17, NULL, 'interpretation'),
(5, 5, 20, NULL, 'interpretation'),
(6, 6, 13, NULL, 'interpretation'),
(6, 6, 15, NULL, 'interpretation'),
(6, 6, 17, NULL, 'interpretation'),
(6, 6, 20, NULL, 'interpretation'),
(7, 7, 12, NULL, 'interpretation'),
(7, 7, 14, NULL, 'interpretation'),
(7, 7, 17, NULL, 'interpretation'),
(7, 7, 20, NULL, 'interpretation'),
(7, 7, 21, NULL, 'interpretation'),
(8, 8, 12, NULL, 'interpretation'),
(8, 8, 16, NULL, 'interpretation'),
(8, 8, 17, NULL, 'interpretation'),
(8, 8, 20, NULL, 'interpretation'),
(9, 9, 17, NULL, 'interpretation'),
(9, 9, 20, NULL, 'interpretation'),
(10, 10, 19, NULL, 'interpretation'),
(10, 10, 20, NULL, 'interpretation'),
(11, 11, 9, NULL, 'interpretation'),
(11, 11, 17, NULL, 'interpretation'),
(11, 11, 20, NULL, 'interpretation'),
(12, 12, 1, NULL, 'interpretation'),
(12, 12, 2, NULL, 'interpretation'),
(12, 12, 6, NULL, 'interpretation'),
(12, 12, 14, NULL, 'interpretation'),
(12, 12, 21, NULL, 'interpretation'),
(16, 13, 15, NULL, 'interpretation'),
(13, 14, 4, NULL, 'interpretation'),
(13, 14, 8, NULL, 'interpretation'),
(14, 15, 5, NULL, 'interpretation'),
(14, 15, 8, NULL, 'interpretation'),
(14, 15, 10, NULL, 'interpretation'),
(14, 15, 19, NULL, 'interpretation'),
(30, 22, 23, NULL, 'interpretation'),
(29, 21, 23, NULL, 'interpretation'),
(32, 25, 23, NULL, 'interpretation'),
(34, 19, 22, NULL, 'doublage'),
(35, 20, 22, NULL, 'doublage'),
(29, 21, NULL, 1, 'interpretation'),
(29, 21, NULL, 2, 'interpretation'),
(29, 21, NULL, 3, 'interpretation'),
(29, 21, NULL, 4, 'interpretation'),
(29, 21, NULL, 5, 'interpretation'),
(29, 21, NULL, 11, 'interpretation'),
(30, 22, NULL, 1, 'interpretation'),
(30, 22, NULL, 2, 'interpretation'),
(30, 22, NULL, 3, 'interpretation'),
(30, 22, NULL, 4, 'interpretation'),
(30, 22, NULL, 5, 'interpretation'),
(30, 22, NULL, 11, 'interpretation'),
(31, 23, NULL, 2, 'interpretation'),
(31, 23, NULL, 3, 'interpretation'),
(31, 23, NULL, 4, 'interpretation'),
(31, 23, NULL, 5, 'interpretation'),
(31, 24, NULL, 6, 'interpretation'),
(31, 24, NULL, 7, 'interpretation'),
(31, 24, NULL, 8, 'interpretation'),
(31, 24, NULL, 9, 'interpretation'),
(31, 24, NULL, 10, 'interpretation'),
(31, 24, NULL, 11, 'interpretation'),
(32, 25, NULL, 2, 'interpretation'),
(32, 25, NULL, 3, 'interpretation'),
(32, 25, NULL, 4, 'interpretation'),
(32, 25, NULL, 5, 'interpretation'),
(32, 25, NULL, 6, 'interpretation'),
(32, 25, NULL, 7, 'interpretation'),
(32, 25, NULL, 8, 'interpretation'),
(32, 25, NULL, 9, 'interpretation'),
(32, 25, NULL, 10, 'interpretation'),
(32, 25, NULL, 11, 'interpretation'),
(33, 26, NULL, 15, 'interpretation'),
(33, 26, NULL, 16, 'interpretation'),
(3, 3, NULL, 17, 'doublage'),
(8, 17, NULL, 17, 'doublage'),
(13, 16, NULL, 17, 'doublage'),
(14, 15, NULL, 17, 'doublage'),
(15, 18, NULL, 17, 'doublage'),
(15, 18, NULL, 18, 'doublage'),
(15, 18, NULL, 19, 'doublage');

INSERT INTO Commentaire (texte, id_utilisateur, id_saison, id_film, date_publication) VALUES
('Le film qui a lancé tout l''univers Marvel, toujours aussi efficace.', 1, NULL, 1, CURRENT_TIMESTAMP - INTERVAL '14 days 2 hours'),
('Un final à la hauteur de dix ans de films.', 1, NULL, 20, CURRENT_TIMESTAMP - INTERVAL '13 days 5 hours'),
('Robert Downey Jr. est parfait dans ce rôle.', 3, NULL, 1, CURRENT_TIMESTAMP - INTERVAL '12 days 9 hours'),
('Beaucoup d''humour, c''est mon Thor préféré.', 3, NULL, 15, CURRENT_TIMESTAMP - INTERVAL '10 days 20 hours'),
('Un classique de l''animation, on ne s''en lasse pas.', 3, NULL, 22, CURRENT_TIMESTAMP - INTERVAL '9 days 1 hour'),
('Les voix originales sont excellentes.', 2, NULL, 22, CURRENT_TIMESTAMP - INTERVAL '9 days 14 hours'),
('Une belle conclusion pour Jesse, à voir après la série.', 2, NULL, 23, CURRENT_TIMESTAMP - INTERVAL '7 days 6 hours'),
('Une première saison qui pose tout : le ton, les personnages, la tension.', 1, 1, NULL, CURRENT_TIMESTAMP - INTERVAL '6 days 11 hours'),
('On comprend vite pourquoi la série est devenue culte.', 3, 1, NULL, CURRENT_TIMESTAMP - INTERVAL '5 days 22 hours'),
('Une dernière saison époustouflante.', 3, 5, NULL, CURRENT_TIMESTAMP - INTERVAL '4 days 8 hours'),
('Plus lent que Breaking Bad, mais très bien écrit.', 1, 6, NULL, CURRENT_TIMESTAMP - INTERVAL '3 days 16 hours'),
('Des dialogues cultes, à regarder épisode par épisode.', 2, 15, NULL, CURRENT_TIMESTAMP - INTERVAL '2 days 4 hours'),
('Un concept original, surtout l''épisode avec Captain Carter.', 3, 17, NULL, CURRENT_TIMESTAMP - INTERVAL '1 day 7 hours');

INSERT INTO Apprecier (id_oeuvre, id_utilisateur) VALUES
(1, 1),
(24, 1),
(22, 1),
(27, 2),
(23, 2),
(25, 3),
(15, 3),
(28, 3);

INSERT INTO Photo (libelle, chemin, est_couverture, id_personne, id_oeuvre) VALUES
('Affiche de Iron Man', 'img/oeuvres/iron_man.jpg', TRUE, NULL, 1),
('Affiche de Iron Man 2', 'img/oeuvres/iron_man_2.jpg', TRUE, NULL, 2),
('Affiche de Thor', 'img/oeuvres/thor.jpg', TRUE, NULL, 3),
('Affiche de Captain America: The First Avenger', 'img/oeuvres/captain_america_first_avenger.jpg', TRUE, NULL, 4),
('Affiche de Avengers', 'img/oeuvres/avengers.jpg', TRUE, NULL, 5),
('Affiche de Iron Man 3', 'img/oeuvres/iron_man_3.jpg', TRUE, NULL, 6),
('Affiche de Thor: The Dark World', 'img/oeuvres/thor_dark_world.jpg', TRUE, NULL, 7),
('Affiche de Captain America: The Winter Soldier', 'img/oeuvres/captain_america_winter_soldier.jpg', TRUE, NULL, 8),
('Affiche de Les Gardiens de la Galaxie', 'img/oeuvres/guardians_of_the_galaxy.jpg', TRUE, NULL, 9),
('Affiche de Avengers: Age of Ultron', 'img/oeuvres/avengers_age_of_ultron.jpg', TRUE, NULL, 10),
('Affiche de Ant-Man', 'img/oeuvres/ant_man.jpg', TRUE, NULL, 11),
('Affiche de Captain America: Civil War', 'img/oeuvres/captain_america_civil_war.jpg', TRUE, NULL, 12),
('Affiche de Doctor Strange', 'img/oeuvres/doctor_strange.jpg', TRUE, NULL, 13),
('Affiche de Spider-Man: Homecoming', 'img/oeuvres/spider_man_homecoming.jpg', TRUE, NULL, 14),
('Affiche de Thor: Ragnarok', 'img/oeuvres/thor_ragnarok.jpg', TRUE, NULL, 15),
('Affiche de Black Panther', 'img/oeuvres/black_panther.jpg', TRUE, NULL, 16),
('Affiche de Avengers: Infinity War', 'img/oeuvres/avengers_infinity_war.jpg', TRUE, NULL, 17),
('Affiche de Ant-Man et la Guêpe', 'img/oeuvres/ant_man_and_the_wasp.jpg', TRUE, NULL, 18),
('Affiche de Captain Marvel', 'img/oeuvres/captain_marvel.jpg', TRUE, NULL, 19),
('Affiche de Avengers: Endgame', 'img/oeuvres/avengers_endgame.jpg', TRUE, NULL, 20),
('Affiche de Spider-Man: Far From Home', 'img/oeuvres/spider_man_far_from_home.jpg', TRUE, NULL, 21),
('Affiche de Toy Story', 'img/oeuvres/toy_story.jpg', TRUE, NULL, 22),
('Affiche de El Camino : un film Breaking Bad', 'img/oeuvres/el_camino.jpg', TRUE, NULL, 23),
('Affiche de Breaking Bad', 'img/oeuvres/breaking_bad.jpg', TRUE, NULL, 24),
('Affiche de Better Call Saul', 'img/oeuvres/better_call_saul.jpg', TRUE, NULL, 25),
('Affiche de The Walking Dead', 'img/oeuvres/the_walking_dead.jpg', TRUE, NULL, 26),
('Affiche de Kaamelott', 'img/oeuvres/kaamelott.jpg', TRUE, NULL, 27),
('Affiche de What If...?', 'img/oeuvres/what_if.jpg', TRUE, NULL, 28),
('Portrait de Robert Downey Jr.', 'img/personnes/robert_downey_jr.jpg', TRUE, 1, NULL),
('Portrait de Chris Evans', 'img/personnes/chris_evans.jpg', TRUE, 2, NULL),
('Portrait de Chris Hemsworth', 'img/personnes/chris_hemsworth.jpg', TRUE, 3, NULL),
('Portrait de Scarlett Johansson', 'img/personnes/scarlett_johansson.jpg', TRUE, 4, NULL),
('Portrait de Benedict Cumberbatch', 'img/personnes/benedict_cumberbatch.jpg', TRUE, 6, NULL),
('Portrait de Tom Holland', 'img/personnes/tom_holland.jpg', TRUE, 7, NULL),
('Portrait de Chadwick Boseman', 'img/personnes/chadwick_boseman.jpg', TRUE, 8, NULL),
('Portrait de Vince Gilligan', 'img/personnes/vince_gilligan.jpg', TRUE, 28, NULL),
('Portrait de Bryan Cranston', 'img/personnes/bryan_cranston.jpg', TRUE, 29, NULL),
('Portrait de Aaron Paul', 'img/personnes/aaron_paul.jpg', TRUE, 30, NULL),
('Portrait de Bob Odenkirk', 'img/personnes/bob_odenkirk.jpg', TRUE, 31, NULL),
('Portrait de Alexandre Astier', 'img/personnes/alexandre_astier.jpg', TRUE, 33, NULL),
('Portrait de Tom Hanks', 'img/personnes/tom_hanks.jpg', TRUE, 34, NULL),
('Portrait de Jonathan Banks', 'img/personnes/jonathan_banks.jpg', TRUE, 32, NULL),
('Portrait de Jon Favreau', 'img/personnes/jon_favreau.jpg', TRUE, 12, NULL),
('Portrait de Mark Ruffalo', 'img/personnes/mark_ruffalo.jpg', TRUE, 5, NULL),
('Portrait de Samuel L. Jackson', 'img/personnes/samuel_l_jackson.jpg', TRUE, 14, NULL),
('Portrait de Hayley Atwell', 'img/personnes/hayley_atwell.jpg', TRUE, 13, NULL),
('Portrait de Chris Pratt', 'img/personnes/chris_pratt.jpg', TRUE, 11, NULL),
('Portrait de Jeffrey Wright', 'img/personnes/jeffrey_wright.jpg', TRUE, 15, NULL),
('Portrait de Tim Allen', 'img/personnes/tim_allen.jpg', TRUE, 35, NULL),
('Portrait de Josh Brolin', 'img/personnes/josh_brolin.jpg', TRUE, 9, NULL),
('Portrait de Brie Larson', 'img/personnes/brie_larson.jpg', TRUE, 10, NULL),
('Portrait de Taika Waititi', 'img/personnes/taika_waititi.jpg', TRUE, 16, NULL),
('Portrait de Joe Johnston', 'img/personnes/joe_johnston.jpg', TRUE, 20, NULL),
('Portrait de Joss Whedon', 'img/personnes/joss_whedon.jpg', TRUE, 21, NULL),
('Portrait de Shane Black', 'img/personnes/shane_black.jpg', TRUE, 22, NULL),
('Portrait de James Gunn', 'img/personnes/james_gunn.jpg', TRUE, 23, NULL),
('Portrait de Peyton Reed', 'img/personnes/peyton_reed.jpg', TRUE, 24, NULL),
('Portrait de Scott Derrickson', 'img/personnes/scott_derrickson.jpg', TRUE, 25, NULL),
('Portrait de Jon Watts', 'img/personnes/jon_watts.jpg', TRUE, 26, NULL),
('Portrait de Ryan Coogler', 'img/personnes/ryan_coogler.jpg', TRUE, 27, NULL),
('Portrait de Kenneth Branagh', 'img/personnes/kenneth_branagh.jpg', TRUE, 19, NULL),
('Portrait de Joe Russo', 'img/personnes/joe_russo.jpg', TRUE, 18, NULL),
('Portrait de John Lasseter', 'img/personnes/john_lasseter.jpg', TRUE, 36, NULL),
('Portrait de Anthony Russo', 'img/personnes/anthony_russo.jpg', TRUE, 17, NULL),
('Robert Downey Jr. au Comic-Con 2014', 'img/personnes/robert_downey_jr_2.jpg', FALSE, 1, NULL),
('Chris Evans lors d''une conférence de presse de Captain America', 'img/personnes/chris_evans_2.jpg', FALSE, 2, NULL),
('Chris Hemsworth au Comic-Con', 'img/personnes/chris_hemsworth_2.jpg', FALSE, 3, NULL),
('Scarlett Johansson au Comic-Con 2013', 'img/personnes/scarlett_johansson_2.jpg', FALSE, 4, NULL),
('Bryan Cranston au Comic-Con', 'img/personnes/bryan_cranston_2.jpg', FALSE, 29, NULL),
('Alexandre Astier', 'img/personnes/alexandre_astier_2.jpg', FALSE, 33, NULL),
('Robert Downey Jr. en 2008', 'img/oeuvres/iron_man_photo_2.jpg', FALSE, NULL, 1),
('L''équipe du film au Comic-Con 2010', 'img/oeuvres/avengers_photo_2.jpg', FALSE, NULL, 5),
('Décor du tournage à Park Avenue, à New York', 'img/oeuvres/avengers_photo_3.jpg', FALSE, NULL, 5),
('Panel du film au Comic-Con', 'img/oeuvres/thor_ragnarok_photo_2.jpg', FALSE, NULL, 15),
('Tournage à Brisbane', 'img/oeuvres/thor_ragnarok_photo_3.jpg', FALSE, NULL, 15),
('Woody et Buzz l''Éclair dans la chambre d''Andy', 'img/oeuvres/toy_story_photo_2.jpg', FALSE, NULL, 22),
('Les jouets d''Andy réunis', 'img/oeuvres/toy_story_photo_3.jpg', FALSE, NULL, 22),
('Woody et Buzz sur la voiture télécommandée', 'img/oeuvres/toy_story_photo_4.jpg', FALSE, NULL, 22),
('Woody sur une étagère de la chambre d''Andy', 'img/oeuvres/toy_story_photo_5.jpg', FALSE, NULL, 22),
('Woody et la Bergère', 'img/oeuvres/toy_story_photo_6.jpg', FALSE, NULL, 22),
('Aaron Paul, Vince Gilligan et Bryan Cranston', 'img/oeuvres/breaking_bad_photo_2.jpg', FALSE, NULL, 24),
('Le lavage auto de la série, à Albuquerque', 'img/oeuvres/breaking_bad_photo_3.jpg', FALSE, NULL, 24),
('Combinaison de protection jaune de la série', 'img/oeuvres/breaking_bad_photo_4.jpg', FALSE, NULL, 24),
('Le casting au Comic-Con', 'img/oeuvres/better_call_saul_photo_2.jpg', FALSE, NULL, 25),
('Le centre commercial Cottonwood Mall, à Albuquerque', 'img/oeuvres/better_call_saul_photo_3.jpg', FALSE, NULL, 25),
('Conférence de presse Kaamelott à la Fnac (2007)', 'img/oeuvres/kaamelott_photo_2.jpg', FALSE, NULL, 27),
('Le rocher Excalibur, aux Estables', 'img/oeuvres/kaamelott_photo_3.jpg', FALSE, NULL, 27);

-- Les identifiants ont ete fournis explicitement, on resynchronise les sequences en partant du MAX
SELECT setval(pg_get_serial_sequence('Utilisateur', 'id_utilisateur'), (SELECT MAX(id_utilisateur) FROM Utilisateur));
SELECT setval(pg_get_serial_sequence('Personne', 'id_personne'), (SELECT MAX(id_personne) FROM Personne));
SELECT setval(pg_get_serial_sequence('Personnage', 'id_personnage'), (SELECT MAX(id_personnage) FROM Personnage));
SELECT setval(pg_get_serial_sequence('Oeuvre', 'id_oeuvre'), (SELECT MAX(id_oeuvre) FROM Oeuvre));
SELECT setval(pg_get_serial_sequence('Photo', 'id_photo'), (SELECT MAX(id_photo) FROM Photo));
SELECT setval(pg_get_serial_sequence('Genre', 'id_genre'), (SELECT MAX(id_genre) FROM Genre));
SELECT setval(pg_get_serial_sequence('Saga', 'id_saga'), (SELECT MAX(id_saga) FROM Saga));
SELECT setval(pg_get_serial_sequence('Saison', 'id_saison'), (SELECT MAX(id_saison) FROM Saison));
SELECT setval(pg_get_serial_sequence('Commentaire', 'id_commentaire'), (SELECT MAX(id_commentaire) FROM Commentaire));
