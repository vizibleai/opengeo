# L'ordre des corrections

Un audit trouve plus de corrections possibles qu'on ne peut en mettre en ligne. La chaîne donne l'ordre : **corrigez le premier maillon qui casse, pour le plus grand nombre de réponses, au plus près de l'achat.** Une correction sur un maillon plus loin dans la chaîne ne change rien pour une réponse qui casse avant.

## Partir des casses

Chaque réponse de découverte perdue a un seul `breaks_at` dans `results.json`. Comptez-les par maillon, puis par maillon et par moteur.

| La plupart des réponses cassent à | À corriger d'abord | À quelle vitesse les réponses peuvent bouger |
|---|---|---|
| `read` | le problème de robot, de CDN, d'affichage ou de noindex, pour les moteurs touchés | quelques jours, une fois les pages réexplorées |
| `found` | faire entrer la marque dans les pages où cherchent les moteurs (listes, discussions, vidéos, annuaires), et créer vos propres pages avec les mots des moteurs | de quelques semaines à quelques mois |
| `cited` | faire de la page de la marque la réponse la plus précise à la question ; améliorer les pages tierces qui nomment la marque | quelques semaines |
| `lifted` | réécrire les passages cités : la réponse d'abord, le nom de la marque dedans, pour qui c'est, des faits en texte | vite |
| `recommended` | répondre à la raison donnée : faits erronés corrigés à la source, pages de comparaison et d'alternatives, avis honnêtes | vite pour les faits erronés, quelques semaines pour le reste |
| `unclaimed` | publier la réponse la plus claire à la question avant tout le monde | quelques semaines |

Les réponses de mémoire, sans recherche, sont hors de la chaîne : elles bougent grâce à une description cohérente de la marque sur tout le web, sur plusieurs mois.

## Peser chaque correction

Pour chaque correction envisagée, trois chiffres :

- **Les réponses qu'elle peut faire bouger :** comptez-les dans `results.json`, en comptant double les questions les plus proches de l'achat (alternatives, comparatifs, prix).
- **L'effort :** en heures ou en jours, honnêtement.
- **La confiance :** y a-t-il des preuves que ça marche (le concurrent qui gagne a exactement cette page, la liste qui gagne est citée dans 20 réponses) ou est-ce un pari ?

Mettez d'abord en ligne les corrections qui font bouger le plus de réponses par jour d'effort. Dans les catégories où les citations vont aux listes et aux forums, gardez au moins une correction hors de votre site dans chaque lot : vos propres pages seules les font rarement bouger.

## À ne pas faire

- Peaufiner les pages (maillon 4) quand les réponses cassent au maillon 2.
- Produire en masse des pages presque identiques pour chaque ville ou chaque mot-clé.
- Publier des comparatifs qui ne font que des éloges, ou qui donnent des faits faux sur les concurrents.
- Acheter des avis, publier de faux messages sur les forums, poster depuis des comptes qui cachent qui vous êtes.
- Courir après tous les moteurs à la fois : corrigez ce qui fait bouger le plus de réponses sur les moteurs qu'utilisent vos acheteurs.
