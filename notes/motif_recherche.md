# motif_recherche (utils/recherche_utils.py)

- Partagée par la recherche d'œuvres, la recherche de personnes (sur « prénom nom ») et la recherche d'utilisateurs du panneau super admin.
- Elle transforme le texte tapé dans la barre de recherche en motif pour `ILIKE`, de façon à chercher ce texte tel quel, n'importe où dans le titre.
- Elle entoure le texte de `%` : `'iron'` devient `'%iron%'`. Dans un `LIKE`, `%` veut dire « n'importe quelle suite de caractères », donc la recherche trouve les titres qui contiennent le texte.
- Elle neutralise les caractères spéciaux du `LIKE` en mettant un `\` devant : `%` (n'importe quelle suite), `_` (n'importe quel caractère) et `\` lui-même. Sans ça, chercher `%` ou `_` renvoie toutes les œuvres, car ils sont pris pour des jokers (28 résultats sans l'échappement, 0 avec).
- Ce n'est pas une protection contre l'injection SQL : elle vient des paramètres `%s` de `cur.execute`. Les deux sont nécessaires, pour des raisons différentes.
