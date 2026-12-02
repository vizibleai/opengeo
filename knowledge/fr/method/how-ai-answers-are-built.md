# Comment se construisent les réponses des IA

Pour changer ce qu'un assistant IA dit d'une marque, il est utile de savoir d'où vient la réponse. Il y a deux sources, et la plupart des réponses mélangent les deux.

## Mémoire et recherche

**De mémoire.** Le modèle répond à partir de ce qu'il a appris pendant son entraînement : une image compressée de la façon dont le web décrivait la marque, sa catégorie et ses concurrents, jusqu'à sa date d'entraînement. Les réponses de mémoire n'ont pas de liens, ou des liens ajoutés après coup. Elles changent lentement : seule une nouvelle version du modèle, entraînée sur des textes plus récents, les fait bouger.

**Par la recherche.** L'assistant lance une ou plusieurs recherches web, lit une poignée de pages et rédige sa réponse à partir d'elles. Ces réponses citent leurs sources, et elles changent dès que les pages lues changent. C'est la partie du GEO que vous pouvez faire bouger en quelques semaines.

Comment les distinguer dans un audit : une réponse avec des liens cités a probablement fait une recherche ; une réponse sans liens, probablement pas. Le même moteur peut faire les deux, selon la question (les questions sur les prix, « meilleur X en 2026 » ou tout sujet récent déclenchent plus souvent une recherche).

## L'index qu'utilise chaque moteur

| Assistant | Cherche surtout avec | Ce que ça implique |
|---|---|---|
| Google AI Overviews et AI Mode | l'index de Google | être bien indexé et bien classé sur Google est le ticket d'entrée |
| Gemini | l'index de Google | pareil ; `Google-Extended` dans robots.txt contrôle l'usage que Gemini fait du site |
| Copilot | l'index de Bing | Bing Webmaster Tools, un sitemap soumis et IndexNow comptent |
| ChatGPT | son propre robot (OAI-SearchBot) et des partenaires de recherche | le robot doit être autorisé ; les pages tierces pèsent lourd |
| Perplexity | son propre robot et son propre index | PerplexityBot doit être autorisé ; il cite de nombreuses sources par réponse |
| Claude | la recherche web via ses propres outils (Claude-SearchBot, Claude-User) | les robots doivent être autorisés |

Tout cela change. En cas de doute, consultez la documentation de chaque éditeur sur ses robots, et fiez-vous à ce que montre votre propre audit : les domaines que chaque moteur cite réellement dans votre catégorie.

## De quoi est faite une réponse issue d'une recherche

1. **Les recherches.** L'assistant reformule la question en une ou plusieurs requêtes, souvent plus génériques que la question, parfois en anglais même quand la question ne l'est pas.
2. **Les pages qu'il lit.** Quelques-uns des résultats, choisis pour leur pertinence et la confiance qu'ils inspirent. Les listes (« meilleurs X »), les discussions de forum, les sites d'avis, les médias et les pages des marques elles-mêmes se disputent ces places.
3. **Les passages qu'il garde.** De chaque page, il garde de courts passages qui répondent directement à la question. Une page qui répond dès ses premières phrases, avec des faits écrits en texte, donne au moteur de quoi garder. Une page qui l'oblige à faire défiler du discours marketing, non.
4. **La réponse.** L'assistant combine les passages, nomme les marques que ces passages nomment, et suit en général le consensus : une marque nommée sur plusieurs des pages qu'il a lues a plus de chances d'être recommandée qu'une marque nommée sur une seule.

## Ce que ça implique pour le GEO

- **Soyez sur les pages que lisent les moteurs,** pas seulement sur votre propre site : les listes, discussions, vidéos et sites d'avis cités dans votre catégorie.
- **Rendez vos propres pages faciles à citer :** une réponse directe en haut, les faits et les prix écrits en texte, une question par page, une structure qui se découpe en morceaux.
- **Dites la même chose partout :** une phrase claire sur ce qu'est la marque, pour qui, où, sur le site et sur chaque profil. C'est par la cohérence que le côté mémoire change, lentement.
- **Laissez entrer les robots :** un robot bloqué ou une page qui ne s'affiche qu'en JavaScript vous retire de toutes les réponses que construit ce moteur.
- **Mesurez au lieu de deviner :** l'audit montre quelles sources chaque moteur utilise pour vos questions ; elles varient selon la catégorie, le pays et la langue.
