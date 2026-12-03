# Refaire l'audit

Un audit, c'est une photo. Sa valeur vient du deuxième : les mêmes questions, posées de la même façon, après la mise en ligne des corrections.

## Quand et comment

- **Quand :** 2 à 4 semaines après la mise en ligne des premières corrections, pour les réponses avec recherche ; puis de nouveau après 2 à 3 mois, pour les changements plus lents.
- **Comment :** collectez dans un dossier daté (`geo/answers-2027-01-15/`), calculez les scores, remplissez à la main les mêmes champs, puis lancez `compare_runs.py geo`.
- **Ce qui ne change pas :** les questions, les moteurs, les conversations privées ou temporaires, le pays, le nombre d'échantillons. Les nouvelles questions vont dans une liste à part ; ne les mélangez pas à la comparaison.

## Tenir un journal de ce qui est en ligne

`geo/fixes/shipped.md`, une ligne par changement, avec sa date, son maillon et son URL. Sans ce journal, personne ne peut dire quel changement est venu avant quel résultat, et les mises à jour des moteurs passent pour vos victoires.

## Regarder la chaîne bouger

Être recommandé est la dernière chose qui change. Les maillons d'avant bougent en premier, et ils vous disent si vous êtes sur la bonne voie :

- **Les casses avancent dans la chaîne.** Les réponses qui cassaient à `found` cassent maintenant à `cited` ou à `lifted` : les moteurs voient désormais la marque, et la prochaine correction est une meilleure page, pas plus de prospection. `compare_runs.py` montre les casses avant et après.
- **Le parcours de recherche.** Dans le parcours de recherche de Claude, le domaine de la marque ou des pages qui la nomment commencent à apparaître dans les résultats.
- **La part de citations.** Le domaine de la marque, ou les pages qui la nomment, gagnent des parts parmi les citations, moteur par moteur.
- **Les autres marques.** Si les chiffres de toutes les marques ont bougé, c'est le moteur qui a changé, pas vous.
- **Les chiffres business.** Les visites venues de l'IA, les réponses à « comment nous avez-vous connus », les inscriptions ou les ventes venues de l'IA (voir `skills/opengeo/references/measure.md`).

## Quand le faire à la main n'a plus de sens

Refaire l'audit à la main convient toutes les quelques semaines, pour quelques dizaines de questions. Les marques qui ont besoin de centaines de questions, de tous les moteurs, tous les jours, et de mois d'historique utilisent un outil de suivi pour la collecte, et gardent la méthode décrite ici pour les décisions.
