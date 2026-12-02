<p align="center">
  <img src="assets/banner-fr.jpg" alt="OpenGEO par Vizible AI : découvrez si les IA vous recommandent, et quoi corriger en premier. Un audit GEO gratuit et open source, lancé par votre agent. Sans clé API, sans MCP, sans connecteur, licence MIT." width="100%">
</p>

<p align="center">
  <a href="README.md">English</a> · <b>Français</b> · <a href="knowledge/fr/README.md">Base de connaissances</a> · <a href="knowledge/fr/case-studies/vizible-ai.md">Étude de cas</a>
</p>

# OpenGEO

Du GEO gratuit et open source pour tout le monde : découvrez si ChatGPT, Gemini, Perplexity, Copilot et l'IA de Google recommandent votre marque quand des acheteurs demandent ce que vous vendez, pourquoi ils choisissent plutôt vos concurrents, et quoi corriger en premier.

OpenGEO est un skill que votre agent de code exécute. Il réalise un audit GEO (generative engine optimization, ou optimisation pour les moteurs génératifs) complet de votre marque et se termine par une liste de corrections classées, des brouillons prêts à publier et un rapport que vous pouvez envoyer à votre patron ou à votre client.

**Pas de clé API. Pas de MCP. Pas de connecteur. Pas d'outil payant. Pas de compte.** Il fonctionne avec ce que vous avez déjà : votre agent, sa recherche web intégrée, Python 3 et votre navigateur. Sous licence MIT.

## Démarrage rapide

Dans Claude Code :

```
/plugin marketplace add vizibleai/opengeo
/plugin install opengeo@vizibleai
```

Puis demandez : **« fais un audit OpenGEO de example.com »**. L'agent vous montre les questions et vous demande un seul « oui ». Ensuite, il fait tout seul : il interroge Claude, fait ses recherches pendant que les réponses arrivent, et vous explique le résultat dans le chat.

Il vous faut Claude Code, Python 3.9 ou plus récent et un navigateur. Rien d'autre.

## Ce qu'il fait

| Étape | Ce qui se passe |
|---|---|
| **Questions** | Crée 30 questions que vos acheteurs posent aux IA, dont la moitié avec leurs propres mots et sans le jargon de votre secteur, par persona, budget, ville, usage, « meilleur », « alternatives à », « X vs Y » et prix. Les questions qui contiennent votre nom restent hors du score. |
| **Réponses** | Interroge Claude automatiquement, plusieurs fois sur les questions proches de l'achat. Si vous voulez aussi ChatGPT, Gemini, Perplexity, Copilot, Google AI Mode et AI Overviews, une page de collecte ouvre chaque question déjà tapée et enregistre chaque réponse collée directement dans l'audit. C'est en option : l'audit ne l'attend pas. |
| **Recherche** | Pendant que Claude répond, l'agent cherche votre marque comme le ferait un acheteur, lit les classements, Reddit, YouTube et les annuaires de votre catégorie, et relève ce que vos fiches (G2, Capterra, Google…) disent de faux. |
| **Score** | Distingue mentions, recommandations et citations. Votre position, le ton, la part de voix face à chaque concurrent, les concurrents que vous ne suiviez pas, et les questions que personne ne gagne encore. |
| **Sources** | Cartographie les sources auxquelles chaque IA fait confiance dans votre catégorie (forums, vidéos, sites d'avis, listes, presse) et trouve les pages qui nomment vos concurrents et pas vous. |
| **Exactitude** | Compare ce que les IA disent de vos prix, de vos offres et de vos informations avec votre site en ligne, et remonte chaque affirmation fausse jusqu'à la page d'où elle vient. |
| **Site** | Vérifie que les robots des IA peuvent vous atteindre (robots.txt, CDN, pages uniquement en JavaScript, noindex, sitemap, llms.txt) et que vous vous décrivez de la même façon partout. |
| **Score des pages** | Note vos pages clés de la façon dont les moteurs de réponse les lisent, et les compare aux pages concurrentes que les IA ont citées à la place. Chaque point manqué est accompagné de sa correction. |
| **Votre type d'activité** | Des vérifications en plus pour l'e-commerce, les commerces locaux, le SaaS, les services et les outils pour développeurs. |
| **Rapport** | Un rapport en langage simple et une version HTML visuelle en un seul fichier, avec des graphiques, dans votre langue. |
| **Corrections** | Une liste de corrections classées où chaque action renvoie à sa preuve, puis des brouillons : pages de réponse, pages de comparaison, e-mails de demande de correction et de référencement, plus robots.txt, llms.txt et schema prêts à coller. |
| **Nouvel audit** | Garde tout, pour que vous puissiez poser les mêmes questions dans quelques semaines et voir exactement ce qui a bougé. |

## Ce que vous obtenez

**Un audit complet sans rien faire à la main.** Claude est interrogé automatiquement, et l'agent vous explique le résultat dans le chat. Le rapport s'ouvre à côté de la conversation.

**Les autres IA, si vous le voulez.** Une page de collecte ouvre chaque question dans ChatGPT, Perplexity, Google AI Mode ou AI Overviews, déjà tapée (ChatGPT en chat temporaire). Un collage enregistre la réponse directement dans l'audit, liens vers les sources compris : rien à télécharger. Pour Gemini et Copilot, on colle la question. La page est servie par votre propre ordinateur, et rien ne part ailleurs.

<p align="center"><img src="assets/collect.png" alt="La page de collecte d'OpenGEO : un bouton par question et par IA, une case pour coller chaque réponse, la progression par IA." width="85%"></p>

**Un rapport que vous pouvez envoyer.** Un seul fichier HTML, lisible hors ligne, avec les chiffres qui comptent : recommandé ou simplement cité, premier choix, part de voix face à chaque concurrent, résultats par IA, écart entre les mots du secteur et ceux de l'acheteur, sources auxquelles l'IA fait confiance, et score GEO de vos pages. Puis la liste des corrections, classées, chacune reliée à sa preuve.

<p align="center"><img src="assets/report.png" alt="Un exemple de rapport OpenGEO pour une marque inventée : chiffres clés, part de voix, résultats par IA, mots du secteur et de l'acheteur, sources par type." width="85%"></p>

<p align="center"><sub>Exemple pour une marque inventée. Les chiffres sont fictifs. Le rapport est rédigé dans votre langue.</sub></p>

## Installation

Dans Claude Code, `/plugin marketplace add vizibleai/opengeo` puis `/plugin install opengeo@vizibleai`, et demandez un audit ou tapez `/opengeo:opengeo`.

Depuis votre terminal :

```bash
claude plugin marketplace add vizibleai/opengeo
claude plugin install opengeo@vizibleai
```

Autres agents : clonez ce dépôt et indiquez à votre agent le fichier `skills/opengeo/SKILL.md`. Les scripts n'ont besoin que de Python 3.9 ou plus récent.

## Où vont les résultats

Tout est enregistré dans un dossier `geo/` : ouvrez `geo/report.html` pour le rapport, et `geo/fixes/` pour les brouillons. Vous auditez plusieurs marques ? Chacune a son propre dossier `geo/<brand>/`.

## Base de connaissances

[`knowledge/fr/`](knowledge/fr/README.md) rassemble la méthode et les guides pratiques derrière le skill : comment les IA construisent leurs réponses, mesurer sans se tromper, choisir quoi corriger, pages réponses, pages de comparaison, entrer dans les pages que l'IA cite, corriger les faits erronés, le GEO pour les commerces locaux et les boutiques en ligne, et [l'audit que nous avons mené sur notre propre marque](knowledge/fr/case-studies/vizible-ai.md). Tout fonctionne sans le skill.

## Ce qu'il ne fait pas

OpenGEO est une photo prise avec soin, à un instant donné. Il ne pose pas des centaines de questions chaque jour, ne garde pas d'historique avec des graphiques sur plusieurs mois et ne surveille pas vos concurrents à votre place. [Vizible AI](https://vizibleai.com/?utm_source=opengeo&utm_medium=github&utm_content=readme), l'équipe derrière OpenGEO, fait cela. Le rapport se termine par une courte note, signalée comme publicité, qui le dit.

## Contribuer

Les issues et les pull requests sont les bienvenues : de meilleures vérifications, de nouveaux types d'activité, des traductions, et des corrections quand un moteur d'IA change de comportement. Gardez des exemples inventés ou anonymisés.

## Licence

MIT, sauf les logos des produits d'IA dans `skills/opengeo/assets/engines/` : ce sont des marques de leurs propriétaires, utilisées seulement pour désigner chaque produit (voir le `NOTICE.md` de ce dossier).
