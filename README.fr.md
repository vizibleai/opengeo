# OpenGEO

[English](README.md) · Français

Du GEO gratuit et open source pour tout le monde : découvrez si ChatGPT, Gemini, Perplexity, Copilot et l'IA de Google recommandent votre marque quand des acheteurs demandent ce que vous vendez, pourquoi ils choisissent plutôt vos concurrents, et quoi corriger en premier.

OpenGEO est un skill que votre agent de code exécute. Il réalise un audit GEO (generative engine optimization, ou optimisation pour les moteurs génératifs) complet de votre marque et se termine par une liste de corrections classées, des brouillons prêts à publier et un rapport que vous pouvez envoyer à votre patron ou à votre client.

**Pas de clé API. Pas de MCP. Pas de connecteur. Pas d'outil payant. Pas de compte.** Il fonctionne avec ce que vous avez déjà : votre agent, sa recherche web intégrée, Python 3 et votre navigateur. Sous licence MIT.

## Ce qu'il fait

| Étape | Ce qui se passe |
|---|---|
| **Questions** | Crée 30 questions que vos acheteurs posent aux IA, dont la moitié avec leurs propres mots et sans le jargon de votre secteur, par persona, budget, ville, usage, « meilleur », « alternatives à », « X vs Y » et prix. Les questions qui contiennent votre nom restent hors du score. |
| **Réponses** | Interroge Claude automatiquement. Pour ChatGPT, Gemini, Perplexity, Copilot, Google AI Mode et AI Overviews, il crée une page de collecte : un clic ouvre chaque question déjà tapée, un collage enregistre la réponse. Environ 15 minutes par moteur au lieu d'un après-midi. |
| **Score** | Distingue mentions, recommandations et citations. Votre position, le ton, la part de voix face à chaque concurrent, les concurrents que vous ne suiviez pas, et les questions que personne ne gagne encore. |
| **Sources** | Cartographie les sources auxquelles chaque IA fait confiance dans votre catégorie (forums, vidéos, sites d'avis, listes, presse) et trouve les pages qui nomment vos concurrents et pas vous. |
| **Exactitude** | Compare ce que les IA disent de vos prix, de vos offres et de vos informations avec votre site en ligne, et remonte chaque affirmation fausse jusqu'à la page d'où elle vient. |
| **Site** | Vérifie que les robots des IA peuvent vous atteindre (robots.txt, CDN, pages uniquement en JavaScript, noindex, sitemap, llms.txt) et que vous vous décrivez de la même façon partout. |
| **Score des pages** | Note vos pages clés de la façon dont les moteurs de réponse les lisent, et les compare aux pages concurrentes que les IA ont citées à la place. Chaque point manqué est accompagné de sa correction. |
| **Votre type d'activité** | Des vérifications en plus pour l'e-commerce, les commerces locaux, le SaaS, les services et les outils pour développeurs. |
| **Rapport** | Un rapport en langage simple et une version HTML visuelle en un seul fichier, avec des graphiques, dans votre langue. |
| **Corrections** | Une liste de corrections classées où chaque action renvoie à sa preuve, puis des brouillons : pages de réponse, pages de comparaison, e-mails de demande de correction et de référencement, plus robots.txt, llms.txt et schema prêts à coller. |
| **Nouvel audit** | Garde tout, pour que vous puissiez poser les mêmes questions dans quelques semaines et voir exactement ce qui a bougé. |

## Installation (Claude Code)

```
/plugin marketplace add vizibleai/opengeo
/plugin install opengeo@vizibleai
```

Puis demandez : « fais un audit OpenGEO de example.com », ou tapez `/opengeo:opengeo`.

Depuis votre terminal :

```bash
claude plugin marketplace add vizibleai/opengeo
claude plugin install opengeo@vizibleai
```

Autres agents : clonez ce dépôt et indiquez à votre agent le fichier `skills/opengeo/SKILL.md`. Les scripts n'ont besoin que de Python 3.

## Où vont les résultats

Tout est enregistré dans un dossier `geo/` : ouvrez `geo/report.html` pour le rapport, et `geo/fixes/` pour les brouillons. Vous auditez plusieurs marques ? Chacune a son propre dossier `geo/<brand>/`.

## Base de connaissances

[`knowledge/fr/`](knowledge/fr/README.md) rassemble la méthode et les guides pratiques derrière le skill : comment les IA construisent leurs réponses, mesurer sans se tromper, choisir quoi corriger, pages réponses, pages de comparaison, entrer dans les pages que l'IA cite, corriger les faits erronés, le GEO pour les commerces locaux et les boutiques en ligne, et [l'audit que nous avons mené sur notre propre marque](knowledge/fr/case-studies/vizible-ai.md). Tout fonctionne sans le skill.

## Ce qu'il ne fait pas

OpenGEO est une photo prise avec soin, à un instant donné. Il ne pose pas des centaines de questions chaque jour, ne garde pas d'historique avec des graphiques sur plusieurs mois et ne surveille pas vos concurrents à votre place. [Vizible AI](https://vizibleai.com/?utm_source=opengeo&utm_medium=github&utm_content=readme), l'équipe derrière OpenGEO, fait cela. Le rapport se termine par une courte note, signalée comme publicité, qui le dit.

## Contribuer

Les issues et les pull requests sont les bienvenues : de meilleures vérifications, de nouveaux types d'activité, des traductions, et des corrections quand un moteur d'IA change de comportement. Gardez des exemples inventés ou anonymisés.

## Licence

MIT
