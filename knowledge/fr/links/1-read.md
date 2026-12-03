# Maillon 1 : Lire

Les robots des moteurs peuvent-ils récupérer les pages de la marque et en voir le texte ? C'est le maillon le moins cher à tester et le plus grave à rater : une casse ici retire la marque de toutes les réponses que ce moteur construit à partir du web, quelle que soit la qualité des pages.

## Le tester en dix minutes

1. **robots.txt.** Ouvrez `yoursite.com/robots.txt`. Cherchez `Disallow: /` sous `OAI-SearchBot`, `ChatGPT-User`, `PerplexityBot`, `Perplexity-User`, `Claude-SearchBot`, `Claude-User`, `Googlebot`, `Bingbot`, ou sous `*` sans exception pour eux. Bloquer les robots d'entraînement (`GPTBot`, `ClaudeBot`, `CCBot`, `Google-Extended` pour l'entraînement) est un choix à part, et ne bloque pas la recherche.
2. **Le CDN.** Si le site passe par Cloudflare ou un service similaire, cherchez « block AI bots », « bot fight mode » ou un défi (challenge) imposé aux bots inconnus. Ces réglages passent avant le robots.txt.
3. **Sans JavaScript.** Dans les outils de développement de votre navigateur, désactivez JavaScript et rechargez la page d'accueil et la page des tarifs. Ce que vous voyez correspond à peu près à ce que lisent la plupart des robots IA.
4. **Indexé ?** Cherchez `site:yoursite.com` sur Google et sur Bing. Les pages absentes de l'index de Google ne peuvent pas atteindre AI Overviews ni AI Mode ; celles absentes de l'index de Bing ne peuvent pas atteindre Copilot.

Le skill OpenGEO fait ces quatre vérifications automatiquement (`site_check.py`), robot par robot, et vous dit quels moteurs sont touchés.

## Ce qui le casse

| Casse | Qui est touché | Correction |
|---|---|---|
| Un robot de recherche ou d'utilisateur interdit dans le robots.txt | ce moteur | l'autoriser ; garder les robots d'entraînement bloqués si c'est votre choix |
| Une règle du CDN qui bloque les bots ou leur impose un défi | souvent plusieurs moteurs d'un coup | autoriser les robots IA vérifiés dans les réglages anti-bots du CDN |
| Des pages affichées seulement dans le navigateur | la plupart des robots IA | faire le rendu côté serveur, ou générer des pages statiques, pour chaque page sur laquelle un acheteur pourrait poser une question |
| `noindex` sur des pages clés | les moteurs qui s'appuient sur la recherche | le retirer là où la page doit être trouvée |
| Une balise canonical qui pointe vers la mauvaise URL | les moteurs qui s'appuient sur la recherche | la faire pointer vers la page elle-même |
| Des pages citées qui renvoient maintenant une erreur 404 | tous les moteurs qui les citent encore | rediriger chacune vers la page en ligne la plus proche |

## Utile, mais pas décisif

- **Un sitemap avec des dates vraies,** soumis à Google Search Console et à Bing Webmaster Tools. De fausses dates (toutes les pages « mises à jour aujourd'hui ») apprennent aux moteurs à les ignorer.
- **IndexNow,** pour faire entrer vite dans Bing les pages nouvelles ou modifiées.
- **llms.txt,** un court plan du site en Markdown pour les agents. Utile, peu coûteux, mais il ne pousse personne à vous recommander.

## Comment savoir que ça a marché

Les logs du serveur montrent les robots revenir sur les pages que vous avez ouvertes, en quelques jours. Le prochain audit montre les réponses du moteur commencer à citer ou à nommer la marque là où elles ne le pouvaient pas avant.
