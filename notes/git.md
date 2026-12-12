# Travailler avec Git et les pull requests

`main` est protégée : on ne peut pas y pousser directement. Le travail passe par une branche et une **PR** (*Pull Request*, une demande de fusion de la branche dans `main`) que UnOrdinary relit, retouche puis fusionne.

## Le cycle d'une branche

```bash
git switch main && git pull           # repartir de la dernière version
git switch -c fiche-personne          # créer sa branche (un nom court pour la tâche)
# ... modifier le code ...
git add .
git commit -m "Fiche d'une personne"  # autant de commits que l'on veut
git push -u origin fiche-personne     # envoyer la branche
gh pr create                          # ou le bouton « Compare & pull request » sur GitHub
```

Après la fusion de la PR : `git switch main && git pull`, puis on recommence avec une nouvelle branche.

## Avec VS Code, sans ligne de commande

VS Code a une vue **Source Control** (Ctrl+Maj+G) qui fait la même chose que les commandes ci-dessus :

- Elle liste les fichiers modifiés. On choisit ceux à inclure (le `+` à côté du fichier), on écrit un message, puis on valide avec **Commit**.
- La barre d'état, en bas, affiche la branche actuelle et donne accès aux actions push, pull et sync.
- Les commandes pour créer et changer de branche sont aussi accessibles depuis l'interface.
- Pour créer ou relire une PR depuis l'éditeur, il faut l'extension **GitHub Pull Requests and Issues** ; sans elle, on peut utiliser `gh pr create` ou le site de GitHub.

Documentation : https://code.visualstudio.com/docs/sourcecontrol/overview

## Quand ouvrir une PR

- L'idéal est une PR par tâche du TODO, mais ce n'est pas une obligation : on peut regrouper plusieurs tâches, ou ouvrir la PR quand on sent que le travail est suffisant.
- Une PR doit contenir une ou plusieurs fonctionnalités complètes (qui marchent de bout en bout), pas quelques lignes isolées.

## Si j'ai fait mes commits sur `main` par erreur

Le signe : `git push` échoue avec un message qui parle de « protected branch » (branche protégée). Ce n'est pas grave : ton travail n'est pas perdu, il est toujours sur ton ordinateur.

Il suffit de le mettre dans une branche et d'ouvrir une PR :

```bash
git switch -c ma-branche          # crée une branche qui contient ton travail
git push -u origin ma-branche     # l'envoie sur GitHub
gh pr create                      # ouvre la PR
```

Ensuite, ne touche pas à ta `main` locale et demande à UnOrdinary avant de la remettre à jour : la commande `git reset --hard` supprime du travail non envoyé.
