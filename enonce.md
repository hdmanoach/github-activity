Activité des utilisateurs GitHub
Utilisez l'API GitHub pour récupérer l'activité des utilisateurs et l'afficher dans le terminal.

débutant
Langage de programmation
CLI
Consommation d'API
Détails du projet
Solutions communautaires
Activité des utilisateurs GitHub

Détails du projet
Solutions communautaires
Étape 2 sur 4

Soumettre la solution
Commencez à développer, soumettez votre solution et obtenez des commentaires de la communauté.
Commencé à travailler 
il y a 1 minute
. Suivre 
ces conseils
 pour en tirer le meilleur parti.

Arrêter de fonctionner
Commencé à travailler

Soumettre la solution
5 votes positifs
10 votes positifs
Dans ce projet, vous créerez une interface en ligne de commande (CLI) simple permettant de récupérer l'activité récente d'un utilisateur GitHub et de l'afficher dans le terminal. Ce projet vous permettra de mettre en pratique vos compétences en programmation, notamment l'utilisation d'API, la manipulation de données JSON et la création d'une application CLI simple.

Exigences
L'application doit s'exécuter en ligne de commande, accepter le nom d'utilisateur GitHub comme argument, récupérer l'activité récente de l'utilisateur via l'API GitHub et l'afficher dans le terminal. L'utilisateur doit pouvoir :

Fournissez le nom d'utilisateur GitHub comme argument lors de l'exécution de l'interface de ligne de commande.

bash

github-activity <username>
Récupérez l'activité récente de l'utilisateur GitHub spécifié à l'aide de l'API GitHub. Vous pouvez utiliser le point de terminaison suivant pour récupérer l'activité de l'utilisateur :

JavaScript

# https://api.github.com/users/<username>/events
# Example: https://api.github.com/users/kamranahmedse/events
Afficher l'activité récupérée dans le terminal.

JavaScript

Output:
- Pushed 3 commits to kamranahmedse/developer-roadmap
- Opened a new issue in kamranahmedse/developer-roadmap
- Starred kamranahmedse/developer-roadmap
- ...
Vous pouvez en apprendre davantage sur l'API GitHub ici .

Gérez les erreurs avec élégance, telles que les noms d'utilisateur invalides ou les défaillances d'API.

Utilisez le langage de programmation de votre choix pour réaliser ce projet.

N’utilisez aucune bibliothèque ou aucun framework externe pour récupérer l’activité GitHub.

Si vous souhaitez développer une version plus avancée de ce projet, vous pouvez envisager d'ajouter des fonctionnalités telles que le filtrage de l'activité par type d'événement, l'affichage de l'activité dans un format plus structuré ou la mise en cache des données récupérées afin d'améliorer les performances. Vous pouvez également explorer d'autres points de terminaison de l'API GitHub pour obtenir des informations supplémentaires sur l'utilisateur ou ses dépôts.
