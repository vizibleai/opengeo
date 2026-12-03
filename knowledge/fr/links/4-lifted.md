# Maillon 4 : Reprendre

Le moteur a cité la page de la marque. Qu'en a-t-il repris ? Les moteurs construisent leurs réponses avec de courts passages, pas avec des pages entières. Une citation qui reprend une définition, une statistique ou un détail, pendant que la réponse recommande un concurrent, veut dire que la page était utile, mais que la raison de choisir la marque n'était pas dans un passage que le moteur pouvait reprendre. Parfois, le passage ne contient même pas le nom de la marque : la page est citée et la marque n'est jamais mentionnée.

## Ce qui rend un passage bon à reprendre

- **Il se suffit à lui-même.** Une ou deux phrases qui ont du sens hors contexte : pour qui, ce que ça fait, combien ça coûte, pourquoi ça convient.
- **Il vient en premier.** La réponse dans les premières phrases de la page ou de la section, pas après trois paragraphes d'introduction.
- **Il porte le nom.** « Nordlys livre partout en France des grains torréfiés la semaine même » survit à la reprise ; « Nous livrons des grains torréfiés la semaine même » ne parle de personne.
- **Il contient des faits.** Chiffres, prix, limites, lieux, dates, en texte. Les affirmations sans fait (« la meilleure qualité ») sont laissées de côté.
- **Il s'inscrit dans une structure.** Une section par question, avec la question en titre ; des listes pour les étapes et les options ; des tableaux pour les comparaisons. Les moteurs peuvent prendre une partie sans le reste.

## Une page faite pour être reprise

La forme qui marche pour une question d'acheteur :

1. **Titre :** la question, avec les mots de l'acheteur. « Comment choisir son café pour une cafetière italienne », pas « Notre sélection premium ».
2. **Les deux premières phrases :** la réponse, précise et directe, avec la marque nommée seulement là où elle fait vraiment partie de la réponse.
3. **Pour qui c'est, et pour qui ce n'est pas.** Les acheteurs comme les moteurs font confiance aux pages qui disent les deux.
4. **Le détail :** critères, étapes, options, limites, prix, en texte, avec un tableau pour les comparaisons.
5. **Les preuves :** vos propres données, tests, exemples, cas clients (vrais et validés par le client), une source pour chaque affirmation.
6. **Quoi faire ensuite,** avec le produit là où il a sa place.
7. **Une date et un auteur :** une date de mise à jour visible et une personne ou une équipe nommée.

Exemple (marque inventée) :

> **Comment choisir son café pour une cafetière italienne**
>
> Pour une cafetière italienne, choisissez une torréfaction moyenne à foncée, moulue un peu plus grossièrement que pour un expresso, avec des grains torréfiés il y a 1 à 4 semaines : ils donnent une tasse douce et ronde, sans l'amertume des torréfactions très foncées. Nordlys torréfie son mélange pour cafetière italienne chaque mardi à Lyon et l'expédie sous 48 heures.
>
> *Quelle torréfaction ? Quelle finesse de mouture ? Des grains pour expresso peuvent-ils convenir ?* — une courte section pour chaque question, puis un tableau de trois choix testés, avec la torréfaction et le prix au kilo.
>
> Par le torréfacteur en chef de Nordlys · Mis à jour le 15 octobre 2026

Notez un brouillon avant sa mise en ligne : `page_score.py draft.html --question "comment choisir son café pour une cafetière italienne" --brand "Nordlys"`.

## Erreurs

- La réponse après 300 mots d'introduction.
- Une seule page qui essaie de répondre à dix questions.
- Des affirmations sans aucun fait derrière.
- La même page dupliquée pour cinquante villes, où seul le nom change.
- Des blocs FAQ remplis de questions que personne ne pose, écrits pour le balisage schema.
- Un balisage schema qui dit quelque chose que la page ne dit pas.

## Comment savoir que ça a marché

Au prochain audit, les réponses qui citent la page nomment la marque, et certaines la recommandent. Les réponses qui cassaient à `lifted` passent à `recommended`, ou sont gagnées.
