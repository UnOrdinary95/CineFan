# Limites connues

## Modèle de données
- Rien n'empêche une même `Oeuvre` d'être à la fois dans `Film` et `Serie` (pas de trigger). Le site ne le crée jamais.
- Un acteur présent dans toutes les saisons d'une série demande une ligne `Jouer` par saison (idem pour `Realiser`).
- Un même acteur ne peut pas avoir le même personnage en interprétation et en doublage dans un même volet : `UNIQUE (id_personne, id_personnage, id_film)` ne contient pas `type_role`. Cas rare. (À l'inverse, un acteur peut jouer plusieurs personnages dans un même volet : c'est voulu.)
- Une œuvre doit avoir une date de parution (`date_parution` est `NOT NULL`), même si elle est inconnue ou approximative : choix de conception pour que `UNIQUE (titre, date_parution)` détecte les doublons (deux `NULL` seraient considérés comme différents). Le sujet ne l'impose pas.
- Un utilisateur ne peut écrire qu'un commentaire par volet (`UNIQUE (id_utilisateur, id_film)` et `(id_utilisateur, id_saison)`) : choix de conception, le sujet ne le demande pas.

## Unicité sans contrainte en base
- Sagas et personnages : vérifiés dans le code, sans tenir compte de la casse (`LOWER`), mais sans `UNIQUE` en base.
- Personnes et œuvres : le `UNIQUE` de la base compare avec la casse, donc le code ajoute une vérification préalable sans tenir compte de la casse (« Tom Hanks » et « tom hanks » sont refusés). Ni les accents ni les espaces en trop ne sont normalisés.
- Concurrence non traitée : deux créations simultanées (saga, personnage, ou personne et œuvre dont le doublon ne diffère que par la casse) ou deux ajouts de saison simultanés peuvent échouer ou provoquer une erreur 500. La contrainte `UNIQUE (id_serie, numero)` garantit quand même qu'il n'y a pas de doublon.

## Œuvres et personnes
- Le type film ou série d'une œuvre n'est pas modifiable (le casting, les saisons et les commentaires y sont rattachés).
- Supprimer une œuvre dont d'autres sont issues passe par un détachement fait par le code (le `CHECK` entre `id_oeuvre_origine` et `type_lien` empêche un `ON DELETE SET NULL`).
- Supprimer une personne laisse ses personnages dans la table `Personnage` (sans aucun rôle) ; ils restent proposés dans le champ du casting.
- Supprimer une œuvre laisse une saga devenue vide en base.
- Les séries créées avant l'ajout automatique de la saison 1 n'ont pas de saison (aucune dans le dump).

## Photos
- Seule l'extension du fichier envoyé est vérifiée, pas son contenu ; les images ne sont pas redimensionnées.
- Un fichier retiré de la base (suppression d'une œuvre ou d'une personne) reste sur le disque.
- Les images du jeu de données viennent de Wikipédia, Wikimedia Commons et de sites de captures : une partie n'est pas libre de droits (usage scolaire).

## Sécurité et robustesse
- Le mot de passe du super admin est en clair dans le `.env` (non versionné), et comparé avec `==`.
- Les routes ne se protègent pas contre les requêtes forgées à la main (curl, outils du navigateur) : seul ce qu'un utilisateur peut faire depuis les pages est validé. Exemple : la route de suppression d'un commentaire exige d'être connecté mais ne compare pas l'auteur côté serveur (le bouton n'apparaît que pour l'auteur ou un modérateur).
- La vérification du bannissement ajoute une requête SQL par page pour les utilisateurs connectés.

## Statistiques et jeu de données
- Le nombre moyen de messages par jour est calculé depuis le premier commentaire du site jusqu'à aujourd'hui, pour le global comme par utilisateur.
- Les dates des commentaires du `dump.sql` sont relatives au moment du chargement (`CURRENT_TIMESTAMP - INTERVAL ...`) : elles changent d'un chargement à l'autre.

## Hors périmètre (choix assumé)
Fonctionnalités que le sujet ne demande pas et qui ne sont donc volontairement pas faites :
- Modifier son pseudo, son e-mail ou son mot de passe.
- Supprimer un compte : le sujet demande au contraire de bannir un compte « sans détruire le compte ».
- Choisir comme couverture une photo déjà présente dans la galerie (on envoie une nouvelle photo en cochant « couverture »), modifier ou supprimer une photo ou sa légende.
- Modifier un commentaire (on peut seulement le supprimer).
- Retirer ou modifier un rôle du casting ou une réalisation une fois ajoutés (rôle, saison).
- Modifier ou supprimer une saga, un genre ou un personnage depuis le site.
