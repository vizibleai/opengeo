# Suivre dans le temps

Un audit est une photo. Sa valeur vient du deuxième : les mêmes questions, posées de la même façon, après la mise en ligne des corrections.

## Le nouvel audit

- **Quand :** 2 à 4 semaines après la mise en ligne des premières corrections, pour les réponses issues d'une recherche ; puis à nouveau après 2 à 3 mois, pour les changements plus lents.
- **Comment :** collectez les réponses dans un dossier daté (`geo/answers-2027-01-15/`), calculez le score, remplissez à la main les mêmes champs, puis lancez `compare_runs.py geo`.
- **Ce qui ne change pas :** les questions, les moteurs, les conversations privées ou temporaires, le pays, le nombre d'échantillons. Ajoutez de nouvelles questions dans une liste à part si besoin ; ne les mélangez pas à la comparaison.

## Tenir un journal de ce qui a été mis en ligne

`geo/fixes/shipped.md`, une ligne par changement avec sa date et son URL. Sans ce journal, personne ne peut dire quel changement est venu avant quel résultat, et les mises à jour des moteurs eux-mêmes sont prises pour vos victoires.

## Ce qu'il faut surveiller

- **Les questions gagnées et perdues,** pas seulement le taux global.
- **Les sources :** les nouvelles pages citées, celles qui ne le sont plus. Une de vos nouvelles pages de comparaison qui apparaît comme source est le premier signe qu'elle fonctionne, souvent avant que la marque soit recommandée.
- **Les autres marques :** si les chiffres de toutes les marques ont bougé, c'est le moteur qui a changé.
- **Les chiffres de l'activité :** les visites venues des IA, les réponses à « comment nous avez-vous connus ? », les inscriptions ou les ventes venues des IA (voir `skills/opengeo/references/measure.md`).

## Quand arrêter de mesurer à la main

Refaire l'audit à la main toutes les quelques semaines, pour quelques dizaines de questions, ça va. Les marques qui ont besoin de centaines de questions, sur tous les moteurs, chaque jour, avec l'historique sur plusieurs mois, utilisent un outil de suivi pour la collecte et gardent la méthode de ce dépôt pour les décisions.
