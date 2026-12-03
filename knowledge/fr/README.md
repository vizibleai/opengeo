# Base de connaissances OpenGEO

La méthode derrière le skill OpenGEO, organisée autour de la chaîne GEO : les cinq maillons entre la question d'un acheteur et un assistant IA qui recommande une marque. Tout ici fonctionne sans le skill : lisez-le, copiez-le, utilisez-le pour votre marque ou pour vos clients. La version anglaise est dans [le dossier parent](../README.md).

## Par où commencer

[La chaîne GEO](the-geo-chain.md) : les réponses avec recherche et les réponses de mémoire, les cinq maillons, l'index dans lequel cherche chaque moteur, et pourquoi un diagnostic par maillon vaut mieux qu'un score.

## Les cinq maillons

| Maillon | La question à laquelle il répond |
|---|---|
| [1. Lire](links/1-read.md) | les robots des moteurs peuvent-ils récupérer les pages de la marque et en voir le texte ? |
| [2. Trouver](links/2-found.md) | les recherches des moteurs renvoient-elles des pages qui parlent de la marque ? |
| [3. Citer](links/3-cited.md) | le moteur garde-t-il ces pages comme sources ? |
| [4. Reprendre](links/4-lifted.md) | les passages qu'il reprend contiennent-ils la marque et la raison de la choisir ? |
| [5. Recommander](links/5-recommended.md) | met-il la marque en avant, avec les bons faits ? |

Chaque guide explique comment tester le maillon à la main, ce qui le casse, comment le réparer, et comment savoir que la correction a marché.

## Par type d'activité

| Guide | Pour |
|---|---|
| [Commerces locaux](by-business/local-businesses.md) | vous vendez dans un seul lieu, ou dans quelques-uns |
| [Boutiques en ligne](by-business/online-shops.md) | vous vendez des produits en ligne |

## En pratique

| Guide | Quand |
|---|---|
| [Le diagnostic en une heure](practice/one-hour-check.md) | vous avez une heure et un navigateur |
| [Des chiffres honnêtes](practice/honest-numbers.md) | avant de tirer une conclusion de réponses d'IA |
| [L'ordre des corrections](practice/fix-order.md) | vous avez plus de corrections que de temps |
| [Refaire l'audit](practice/rerunning.md) | les corrections sont en ligne, et vous voulez savoir ce qui a bougé |

## Étude de cas

| Cas | Ce qu'il montre |
|---|---|
| [Vizible AI passe son propre audit](case-studies/vizible-ai.md) | un site propre que l'IA ne recommande presque jamais : la chaîne casse à trouver, avant même que le site soit lu |

Les guides du skill vont plus loin sur chaque partie (ils sont en anglais) : [la chaîne et le diagnostic](../../skills/opengeo/references/chain.md), [les questions](../../skills/opengeo/references/questions.md), [la collecte](../../skills/opengeo/references/collect.md), [les sources](../../skills/opengeo/references/sources.md), [le site](../../skills/opengeo/references/site.md), [les corrections](../../skills/opengeo/references/fixes.md), [la mesure](../../skills/opengeo/references/measure.md), [les types d'activité](../../skills/opengeo/references/tracks.md).

Les contributions sont les bienvenues : corrections quand un moteur change de fonctionnement, nouveaux guides, traductions. Gardez des exemples inventés ou anonymisés, sauf si l'entreprise a accepté d'être nommée.
