# Vizible AI passe son propre audit

Nous avons lancé OpenGEO sur notre propre marque avant de le publier. Le résultat est un cas fréquent : un site techniquement propre que les assistants IA ne recommandent presque jamais, parce que la chaîne casse avant même qu'ils le voient. Il montre aussi un piège à connaître quand on teste sa propre marque.

## Le dispositif

- **Marque :** Vizible AI, un logiciel de GEO, qui vend aux équipes marketing et aux agences en France et en Europe.
- **Questions :** 30 questions d'acheteur en français, sans le nom de la marque (15 avec les mots de la catégorie, 15 avec ceux de l'acheteur), plus 5 avec le nom, laissées hors du score.
- **Moteurs :** Claude (Claude Code avec recherche web, depuis un dossier vide) sur les 30 questions, avec 3 échantillons pour les 10 plus proches de l'achat : 50 réponses. ChatGPT, Perplexity, Gemini, Google AI Mode et AI Overviews sur 3 questions « meilleur outil », collectées à la main : 15 réponses. Copilot n'a pas été collecté.
- **Date :** 2 décembre 2026. Un pays, un jour, peu d'échantillons en dehors de Claude : lisez les chiffres comme une tendance, pas comme une part de marché.

## Le verdict

**Recommandé dans 2 réponses sur 65, les deux fois par ChatGPT.** Claude n'a jamais recommandé, nommé ni cité Vizible AI en 50 réponses. Sur les 3 questions posées aux six moteurs, ChatGPT l'a recommandé deux fois ; Perplexity, Gemini, AI Mode et AI Overviews, jamais. Deux outils, Otterly.AI et Peec AI, arrivaient en tête presque partout.

## Là où la chaîne a cassé

| Maillon | Réponses qui y ont cassé | Ce que nous avons vu |
|---|---|---|
| 1. Lire | 0 | aucun robot bloqué dans le robots.txt ni par le CDN, 1 827 mots lisibles sans JavaScript, des prix en texte, un sitemap avec des dates vraies |
| 2. Trouver / 3. Citer | 58 | les pages de la marque et les pages qui la nomment manquaient dans ce que les moteurs ont cherché et gardé |
| 4. Reprendre | 0 | |
| 5. Recommander | 0 | |
| Personne n'est recommandé | 5 | les réponses de Claude aux questions « comment faire », par exemple comment faire recommander une entreprise par ChatGPT |

Cette campagne a eu lieu avant qu'OpenGEO enregistre le parcours de recherche de Claude : nous ne pouvons donc pas dire, réponse par réponse, si les pages de la marque n'ont jamais été renvoyées (maillon 2) ou si elles ont été renvoyées puis écartées (maillon 3). Tout ce que nous avons pu vérifier désigne le maillon 2 :

- **Pas dans le rayon.** Pour deux des questions les plus proches de l'achat, aucune page de vizibleai.com n'était dans les 15 premiers résultats web, alors que plusieurs petits concurrents y étaient, avec leur propre page.
- **Pas dans les listes non plus.** Sur les 17 pages les plus citées par Claude, une seule nommait Vizible AI. La plus citée, le comparatif « outils GEO » d'un annuaire de logiciels français (24 réponses sur 50), liste 12 outils, et pas Vizible AI, alors que Vizible AI a un profil sur ce même site.
- **La qualité n'était pas le problème.** Les pages comparatives de Vizible AI ont obtenu 100 au score de page ; les pages citées à leur place ont obtenu de 75 à 89.

**Et quand la chaîne a tenu, elle a marché.** Dans les deux réponses où ChatGPT a recommandé Vizible AI, il venait de lire la liste d'un consultant français qui la nomme, ou vizibleai.com lui-même. Aucune réponse n'a cité la page de la marque, ou nommé la marque, pour ensuite en recommander une autre : rien n'a cassé aux maillons 4 ou 5. Le problème se situe en amont.

## Ce que disaient les moteurs quand on les interrogeait sur la marque

Interrogé directement sur Vizible AI, Claude a décrit le site correctement quand il l'a lu, et s'est trompé quand il a lu des profils tiers :

- les moteurs suivis, listés comme « Claude, DeepSeek, Mistral » (profils de sites d'avis, périmés) ;
- « à partir de 45 dollars », sans aucune autre offre trouvée (un annuaire qui n'affichait qu'une seule offre) ;
- « basé à Paris » (c'est Suresnes), et une base de données d'entreprises avec une faute de frappe dans le nom de domaine ;
- pour les agences, « choisissez un concurrent », avec la marque blanche présentée comme le point fort de ce seul concurrent ; Vizible AI la propose aussi.

L'objection qui revenait à chaque fois : « pas d'avis sur G2 », « un outil récent ».

## Le piège : un assistant qui sait qui pose la question

Notre première collecte était faussée. Bien que lancées depuis des dossiers vides, les sessions Claude héritaient des skills, de la mémoire et des e-mails de la session : six réponses s'adressaient directement au fondateur et ne mentionnaient la marque que pour cette raison. Un inconnu posant les mêmes questions ne l'aurait jamais vue.

Nous avons jeté ces réponses et modifié le script de collecte : chaque session démarre désormais sans skills, sans serveurs MCP, sans mémoire automatique ni contexte hérité, et une question test (« sais-tu qui je suis ? ») passe en premier. Si Claude nomme la marque avant toute question, la collecte s'arrête. Toute personne dont la mémoire, les instructions ou les skills Claude mentionnent son entreprise doit s'attendre au même biais dans tout test de sa propre marque, avec n'importe quel outil.

## Ce que nous corrigeons, maillon par maillon

1. **Maillon 2, les listes :** demander aux pages comparatives que les moteurs consultent le plus d'inclure Vizible AI, en commençant par l'annuaire où nous avons déjà un profil ; des corrections et des faits, pas des argumentaires commerciaux.
2. **Maillon 2, nos pages :** vérifier que nos pages comparatives et « alternatives » peuvent être trouvées par les requêtes des moteurs (indexation, liens internes, formulation des requêtes).
3. **Maillon 5, les faits erronés :** corriger les profils sur les sites d'avis et les annuaires (moteurs suivis, offres et prix, adresse, domaine), et demander aux clients des avis honnêtes.
4. **Les questions que personne ne gagne :** une page qui répond directement à « comment faire recommander mon entreprise par ChatGPT », et de même pour les autres questions « comment faire ».

Une fois ces corrections en ligne, nous referons l'audit avec les mêmes questions, de la même façon, avec le parcours de recherche activé, et nous publierons ce qui a bougé, y compris si rien n'a bougé.

## À retenir pour toute marque

- Une vérification technique sans erreur dit que le maillon 1 tient, rien de plus. Mesurez les réponses.
- Dans les catégories pleines de pages « meilleurs X », c'est le maillon 2 qui décide : si les listes où cherchent les moteurs ne vous nomment pas, aucune de vos pages ne sera lue.
- Les profils d'annuaires et de sites d'avis sont ce que les moteurs citent sur vous quand on les interroge sur votre nom. Gardez-les aussi à jour que votre propre site.
- Testez comme un inconnu : assurez-vous que l'assistant avec lequel vous testez ne sait pas qui vous êtes.
