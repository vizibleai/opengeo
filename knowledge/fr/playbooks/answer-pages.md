# Des pages qui répondent à une question d'acheteur

La plupart des pages que citent les assistants IA répondent bien à une question. La plupart des sites de marque ont des pages d'accueil et des pages de fonctionnalités qui ne répondent à aucune.

## Quand en écrire une

Pour chaque question de découverte de l'audit qui est `open_ground` (personne n'a été recommandé) ou `absent` (vous n'avez pas été nommé), qui est proche de l'achat, et à laquelle vous êtes vraiment une bonne réponse.

## La structure

1. **Le titre :** la question, avec les mots de l'acheteur. « Comment choisir son café en grains pour une cafetière italienne », pas « Notre sélection de grains premium ».
2. **Les deux premières phrases :** la réponse. Directe, précise, sans introduction. Ne nommez votre marque ici que si elle fait partie de la réponse.
3. **Pour qui c'est, et pour qui ça ne l'est pas.** Les moteurs comme les acheteurs font confiance aux pages qui disent les deux.
4. **Le détail :** critères, étapes, options, limites, prix, écrits en texte. Une liste pour les étapes et les options, un tableau pour les comparaisons.
5. **Les preuves :** vos propres données, tests, exemples, cas clients (vrais et validés par le client), une source pour chaque affirmation.
6. **L'étape suivante :** quoi faire maintenant, avec votre produit là où il a sa place.
7. **La date et l'auteur :** une date de mise à jour visible et un auteur ou une équipe nommés.

## Exemple (marque inventée)

> **Comment choisir son café en grains pour une cafetière italienne**
>
> Pour une cafetière italienne, choisissez une torréfaction moyenne à foncée, moulue un peu plus gros que pour un espresso, avec des grains torréfiés il y a 1 à 4 semaines : ils donnent une tasse douce et ronde, sans l'amertume des torréfactions très foncées.
>
> *Quelle torréfaction choisir ? Quelle finesse de mouture ? Peut-on utiliser des grains pour espresso ?* — chacune a sa courte section, puis vient un tableau de trois choix testés, avec leur torréfaction et leur prix.
>
> Par Camille Durand, responsable de la torréfaction chez Nordlys · Mis à jour le 15 octobre 2026

Notez le brouillon avant de le publier : `page_score.py draft.html --question "comment choisir son café en grains pour une cafetière italienne" --brand "Nordlys"`.

## Les erreurs

- Répondre après 300 mots d'introduction.
- Une seule page qui essaie de répondre à dix questions.
- Des affirmations génériques (« la meilleure qualité ») sans aucun fait derrière.
- La même page dupliquée pour 50 villes, avec seulement le nom qui change.
- Des blocs FAQ de questions que personne ne pose, écrits pour le schema.
