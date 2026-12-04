# La chaîne GEO

L'optimisation pour les moteurs génératifs (GEO) part d'une seule question : comment un assistant IA en vient-il à recommander une marque ? Pour les réponses qui cherchent sur le web, c'est-à-dire la plupart des réponses commerciales sur la plupart des moteurs, le chemin passe toujours par les cinq mêmes maillons. Une marque qui décroche à l'un d'eux n'atteint jamais le suivant.

## Deux sortes de réponses

**Avec recherche.** L'assistant lance des recherches web, lit quelques pages et rédige à partir d'elles. Sa réponse cite des sources et change dès que ces pages changent. C'est là que le travail GEO paie en quelques semaines, et c'est là que la chaîne s'applique.

**De mémoire.** L'assistant répond avec ce que son modèle a appris pendant l'entraînement. Pas de recherche, donc pas de chaîne : la réponse reflète la façon dont le web décrivait la marque jusqu'à la date d'entraînement, et elle ne bouge qu'avec les nouveaux modèles. Les réponses sans aucune source viennent en général de la mémoire. Dans les données de Vizible AI, environ un quart des réponses de Gemini n'ont aucune source, contre aucune chez Perplexity.

Le même moteur fait les deux, selon la question : les prix, les « meilleur X cette année » et tout ce qui est récent déclenchent plus souvent une recherche.

## Les cinq maillons

**1. Lire.** Avant toute réponse, les robots du moteur ont récupéré les pages de la marque, et certains moteurs ouvrent des pages en direct pendant qu'ils répondent. Un robot bloqué dans le robots.txt ou par un réglage anti-bots du CDN, une page vide sans JavaScript, une balise noindex : la marque disparaît de toutes les réponses que ce moteur construit à partir du web.

**2. Trouver.** Le moteur transforme la question en une ou plusieurs recherches web, avec ses propres mots : souvent plus courtes, plus génériques, parfois en anglais, parfois avec l'année en plus. Seules les pages renvoyées par ces recherches peuvent servir. Une marque dont les pages ne correspondent pas aux requêtes du moteur, et qui est absente des pages qui y correspondent, n'est jamais dans la course.

**3. Citer.** Parmi les résultats, le moteur garde une poignée de sources : une dizaine par réponse pour Perplexity, deux ou trois pour Gemini et AI Mode. Il préfère les pages qui répondent à cette question précise, les pages récentes, et les types de sites auxquels il fait confiance dans la catégorie (listes, forums, vidéos, sites d'avis, médias). Une page de la marque peut ressortir dans les résultats et être quand même écartée au profit d'une page plus précise.

**4. Reprendre.** Le moteur ne recopie pas les pages, il en prend des passages : une phrase qui répond, une ligne de tableau, un prix. Si le passage qu'il reprend de la page de la marque ne dit pas à qui la marque s'adresse ni pourquoi elle convient, ou ne contient même pas son nom, la citation n'apporte rien à la réponse.

**5. Recommander.** Le moteur rédige la réponse et suit en général le poids de ses sources : une marque nommée sur plusieurs des pages qu'il a gardées a plus de chances d'être mise en avant qu'une marque nommée sur une seule. Il répète aussi ce que disent ces pages, vrai ou faux : un ancien prix, une fonctionnalité manquante, « pour les grandes entreprises ».

## L'index dans lequel cherche chaque moteur

| Assistant | Cherche surtout avec | Pour le maillon 1 |
|---|---|---|
| Google AI Overviews et AI Mode | l'index de Google | Googlebot ; être indexé et bien classé sur Google est le ticket d'entrée |
| Gemini | l'index de Google | Googlebot, et `Google-Extended` pour l'usage du site par Gemini |
| Copilot | l'index de Bing | Bingbot ; Bing Webmaster Tools, un sitemap soumis, IndexNow |
| ChatGPT | son propre robot et des partenaires de recherche | OAI-SearchBot et ChatGPT-User |
| Perplexity | son propre robot et son propre index | PerplexityBot et Perplexity-User |
| Claude | l'index de Brave Search (Anthropic cite Brave comme fournisseur de sa recherche web) | Claude-SearchBot et Claude-User ; Google Search Console et Bing Webmaster Tools ne l'atteignent pas, vérifiez les pages de la marque sur search.brave.com |

Tout cela évolue. En cas de doute, lisez la documentation de chaque éditeur sur ses robots, et fiez-vous à ce que montre votre propre audit.

## Pourquoi la chaîne est le bon cadre

- **Elle explique la perte, pas seulement le score.** « Recommandé dans 3 réponses sur 30 » dit à quel point c'est grave. « 26 des 27 réponses perdues n'ont jamais trouvé les pages de la marque » dit quoi faire.
- **Chaque correction appartient à un maillon.** Une meilleure page répare le maillon 4 et ne change rien pour une réponse qui casse au maillon 2. Une place dans une liste répare le maillon 2 et ne change rien pour un moteur qui ne peut pas lire le site.
- **Elle montre les progrès avant le résultat.** Une réponse qui passe de « pas trouvé » à « cité puis écarté » se rapproche du but, même si la marque n'est pas encore recommandée.
- **Une partie se voit.** Le parcours de recherche de Claude montre directement le maillon 2 : les requêtes qu'il a lancées et ce qu'elles ont renvoyé. Pour les autres moteurs, leurs citations montrent les maillons 3 à 5.

Les guides du dossier [`links/`](links/) prennent chaque maillon à tour de rôle : comment le tester à la main, ce qui le casse, comment le réparer.
