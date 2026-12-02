# Décider quoi corriger

Un audit produit plus de corrections possibles que personne ne peut en mettre en ligne. Classez-les selon le nombre de questions d'acheteurs que chacune peut faire bouger, la proximité de ces questions avec l'achat, et le temps que prend la correction.

## Partir de la raison de chaque question perdue

Chaque question de découverte que la marque n'a pas gagnée a une raison (`lost_because` dans `results.json`). Le groupe le plus important est en général la première chose à corriger.

| Raison | Première correction | À quelle vitesse les réponses peuvent bouger |
|---|---|---|
| `wrong_facts` | corriger la page source (souvent la vôtre, parfois le comparatif d'un concurrent) | vite pour les réponses issues d'une recherche |
| problèmes d'exploration (relevés par la vérification du site) | débloquer les robots, afficher les pages côté serveur, corriger les noindex et les pages cassées | vite, une fois les pages réexplorées |
| `cited_not_picked` | réécrire la page citée : pour qui, la réponse d'abord, les prix, la comparaison | vite |
| `open_ground` | publier la page la plus claire pour cette question précise | quelques semaines |
| `absent` | apparaître sur les pages tierces citées, ou créer le type de page cité | de quelques semaines à quelques mois |
| `named_not_picked` | répondre à la raison donnée (prix, fonctionnalité manquante, « pour les grandes entreprises ») sur le site et sur les pages tierces | de quelques semaines à quelques mois |
| `bad_tone` | trouver la source de la critique ; corriger la cause ou y répondre publiquement | lentement |
| réponses de mémoire uniquement | une description cohérente sur tout le web, dans la durée | plusieurs mois |

## Noter chaque correction

Pour chaque correction envisagée, notez trois chiffres :

- **Les questions qu'elle peut faire bouger :** comptez-les dans `results.json`, en comptant double les questions proches de l'achat (alternatives, vs, prix).
- **L'effort :** en heures ou en jours, honnêtement.
- **La confiance :** avez-vous une preuve que ça marchera (le concurrent qui gagne a exactement cette page) ou est-ce un pari ?

Mettez d'abord en ligne les corrections qui font bouger le plus de questions par jour d'effort, et gardez au moins une correction qui agit sur les sources tierces : vos propres pages seules font rarement bouger une catégorie où les listes et les forums dominent les citations.

## Un ordre par défaut raisonnable

1. Les faits erronés, sur vos pages et sur les pages qui vous citent.
2. Les problèmes d'exploration et d'indexation.
3. Une phrase qui décrit la marque, utilisée partout (site, schema, llms.txt, profils).
4. Des pages pour les questions sans gagnant les plus proches de l'achat.
5. Des pages de comparaison et d'alternatives face aux concurrents qui gagnent.
6. Les listes, discussions et vidéos tierces : demandes de correction, demandes d'inclusion, contributions sincères.
7. Des données originales que les gens citeront.

## Ce qu'il ne faut pas faire

- Produire en masse des pages quasi identiques pour chaque ville ou chaque mot-clé.
- Publier des comparatifs qui ne font que vous mettre en valeur, ou qui contiennent des faits faux sur vos concurrents.
- Acheter des avis, publier de faux messages sur les forums ou poster depuis des comptes qui ne disent pas qui vous êtes.
- Courir après tous les moteurs à la fois : corrigez ce qui fait bouger le plus de questions sur les moteurs qu'utilisent vos acheteurs.
