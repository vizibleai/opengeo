<p align="center">
  <img src="assets/banner-fr.jpg" alt="OpenGEO par Vizible AI : découvrez si les IA vous recommandent, et quoi corriger en premier. Un audit GEO gratuit et open source, lancé par votre agent. Sans clé API, sans MCP, sans connecteur, licence MIT." width="100%">
</p>

<p align="center">
  <a href="README.md">English</a> · <b>Français</b> · <a href="knowledge/fr/README.md">Base de connaissances</a> · <a href="knowledge/fr/case-studies/vizible-ai.md">Étude de cas</a>
</p>

# OpenGEO

Du GEO gratuit et open source pour tout le monde. Quand un acheteur demande à ChatGPT, Gemini, Perplexity, Copilot ou à l'IA de Google ce que vous vendez, le moteur cherche sur le web, garde quelques sources, en reprend des passages et écrit sa recommandation. OpenGEO suit cette chaîne pour votre marque, question par question, et montre le maillon où vous disparaissez. Puis il corrige ce maillon en premier.

OpenGEO est un skill que votre agent de code exécute. Il se termine par un diagnostic par question, un plan de corrections dans l'ordre de la chaîne, des brouillons prêts à publier et un rapport que vous pouvez envoyer à votre patron ou à votre client.

**Pas de clé API. Pas de MCP. Pas de connecteur. Pas d'outil payant. Pas de compte.** Il fonctionne avec ce que vous avez déjà : votre agent, sa recherche web intégrée, Python 3 et votre navigateur. Sous licence MIT.

## Démarrage rapide

Dans Claude Code :

```
/plugin marketplace add vizibleai/opengeo
/plugin install opengeo@vizibleai
```

Puis demandez : **« fais un audit OpenGEO de example.com »**. L'agent vous montre les questions et vous demande un seul « oui ». Ensuite, il fait tout seul : il interroge Claude, teste chaque maillon pendant que les réponses arrivent, et vous explique le résultat dans le chat.

Il vous faut Claude Code, Python 3.9 ou plus récent et un navigateur. Rien d'autre.

## La chaîne GEO

| | Maillon | Ce qu'OpenGEO vérifie |
|---|---|---|
| 1 | **Lire** | Les robots de chaque moteur peuvent-ils récupérer votre site et voir son texte ? robots.txt robot par robot, blocages du CDN, pages vides sans JavaScript, noindex. Une casse ici vous retire de toutes les réponses que ce moteur construit. |
| 2 | **Trouver** | Les recherches web du moteur font-elles remonter des pages qui parlent de vous ? OpenGEO enregistre les recherches que Claude lance derrière chaque réponse, leurs résultats et les pages qu'il ouvre : vous voyez les requêtes du moteur, pas seulement sa réponse. |
| 3 | **Citer** | Le moteur garde-t-il ces pages comme sources ? Part des citations par domaine et par moteur, pages trouvées mais écartées, et les listes, forums, vidéos et sites d'avis qui se partagent les citations de votre catégorie. |
| 4 | **Reprendre** | Le passage repris dit-il pourquoi vous convenez ? Vos pages clés sont notées comme les moteurs les citent, à côté des pages concurrentes citées à leur place. |
| 5 | **Recommander** | La réponse vous met-elle en avant, avec les bons faits ? Recommandé ou simplement nommé, position, ton, raisons données pour choisir quelqu'un d'autre, et faits erronés retrouvés jusqu'à la page d'où ils viennent. |

Chaque question perdue reçoit un diagnostic : le premier maillon qui casse. Corriger un maillon ne sert à rien pour une réponse qui casse plus tôt, donc le plan de corrections commence là.

## Ce que vous obtenez

**Un audit complet sans rien faire à la main.** Claude est interrogé automatiquement, plusieurs fois sur les questions les plus proches de l'achat, depuis une session vierge qui ne sait pas qui vous êtes. L'agent explique le résultat dans le chat, et le rapport s'ouvre à côté de la conversation.

**Les autres IA, si vous le souhaitez.** Une page de collecte ouvre chaque question dans ChatGPT, Perplexity, Google AI Mode ou AI Overviews, déjà tapée (ChatGPT en discussion temporaire). Un seul collage enregistre la réponse directement dans l'audit, liens vers les sources compris. Pour Gemini et Copilot, on colle la question. La page est servie par votre propre ordinateur, et rien ne part ailleurs.

<p align="center"><img src="assets/collect.png" alt="La page de collecte d'OpenGEO : un bouton par question et par moteur, une zone pour coller chaque réponse, la progression par moteur." width="85%"></p>

**Un rapport que vous pouvez envoyer.** Un seul fichier HTML, hors ligne, dans votre langue : où la chaîne casse et pour combien de réponses, recommandé ou simplement nommé, part de voix face à chaque concurrent, résultats par moteur, à qui vont les citations, le score GEO de vos pages, puis le plan de corrections, chaque correction reliée à sa preuve.

<p align="center"><img src="assets/report.png" alt="Un exemple de rapport OpenGEO pour une marque inventée : chiffres clés, où la chaîne GEO casse, part de voix, résultats par moteur, à qui vont les citations." width="85%"></p>

<p align="center"><sub>Exemple pour une marque inventée. Les chiffres sont illustratifs.</sub></p>

**Des brouillons, maillon par maillon.** robots.txt et llms.txt prêts à coller, pages écrites pour être reprises, pages comparatives et « alternatives à », e-mails aux listes et annuaires que lisent les moteurs, corrections des faits erronés.

**Un nouvel audit.** Tout est conservé : vous pouvez reposer les mêmes questions dans quelques semaines et voir quelles réponses ont bougé, et jusqu'où dans la chaîne.

Chaque type d'activité a ses vérifications : e-commerce, commerces locaux, SaaS, services et outils pour développeurs.

## Installation

Dans Claude Code, `/plugin marketplace add vizibleai/opengeo` puis `/plugin install opengeo@vizibleai`, et demandez un audit ou tapez `/opengeo:opengeo`.

Depuis votre terminal :

```bash
claude plugin marketplace add vizibleai/opengeo
claude plugin install opengeo@vizibleai
```

Autres agents : clonez ce dépôt et indiquez à votre agent `skills/opengeo/SKILL.md`. Les scripts n'ont besoin que de Python 3.9 ou plus récent. Les recherches ne sont enregistrées que quand Claude Code répond ; pour les autres moteurs, les maillons 3 à 5 se lisent dans leurs citations.

## Où vont les résultats

Tout est enregistré dans un dossier `geo/` : ouvrez `geo/report.html` pour le rapport, et `geo/fixes/` pour les brouillons, un dossier par maillon. Vous auditez plusieurs marques ? Chacune a son dossier `geo/<marque>/`.

## Base de connaissances

[`knowledge/fr/`](knowledge/fr/README.md) explique la méthode sans le skill : [la chaîne GEO](knowledge/fr/the-geo-chain.md), un guide par maillon (comment le tester à la main, ce qui le casse, comment le réparer), les commerces locaux et les boutiques en ligne, une vérification en une heure avec un simple navigateur, des chiffres honnêtes, l'ordre des corrections, le nouvel audit, et [l'audit que nous avons fait sur notre propre marque](knowledge/fr/case-studies/vizible-ai.md). Version anglaise dans [`knowledge/`](knowledge/README.md).

## Ce qu'il ne fait pas

OpenGEO est une lecture soignée, à un moment donné. Il ne pose pas des centaines de questions chaque jour, ne garde pas des mois d'historique et ne surveille pas vos concurrents à votre place. [Vizible AI](https://vizibleai.com/?utm_source=opengeo&utm_medium=github&utm_content=readme), l'équipe derrière OpenGEO, le fait. Le rapport se termine par une ligne courte, signalée comme sponsorisée, qui le dit.

## Contribuer

Les issues et pull requests sont les bienvenues : de meilleures vérifications, de nouveaux types d'activité, des traductions, et des corrections quand un moteur d'IA change sa façon de fonctionner. Gardez des exemples inventés ou anonymisés.

## Licence

MIT, sauf les logos des produits d'IA dans `skills/opengeo/assets/engines/` : ce sont des marques de leurs propriétaires, utilisées seulement pour identifier chaque produit (voir le `NOTICE.md` à cet endroit).
