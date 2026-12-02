# Vizible AI s'audite lui-même

Avant de publier OpenGEO, nous l'avons lancé sur notre propre marque. Le cas est utile parce qu'il est courant : un site techniquement propre que les assistants IA ne recommandent pas pour autant, et un piège de méthode à connaître.

## Le cadre

- **Marque :** Vizible AI, un SaaS de GEO, qui vend aux équipes marketing et aux agences en France et en Europe.
- **Questions :** 30 questions d'acheteurs en français, sans le nom de la marque (8 en mots du secteur, 22 en mots de l'acheteur), plus 5 avec le nom.
- **Moteur :** Claude (Claude Code avec recherche web), lancé depuis un dossier vide, avec 3 essais pour les 10 questions les plus proches de l'achat : 50 réponses notées.
- **Date :** 2 décembre 2026. Un moteur, un jour, un pays : les chiffres donnent une tendance, pas une part de marché.

## Ce que nous avons trouvé

**Recommandé dans 0 réponse sur 50, et même jamais cité.** Peec AI, Otterly, Semrush, Ahrefs et SE Ranking se partageaient les recommandations. HubSpot, AthenaHQ et Writesonic apparaissaient aussi, alors que nous ne les suivions pas. Les 50 réponses ont cherché sur le web et cité des sources ; vizibleai.com n'en faisait jamais partie.

**Le site n'était pas le problème.** Tous les robots des IA y avaient accès, les prix étaient lisibles en texte, llms.txt et le schema Organization (avec 8 liens `sameAs`) étaient en place. Les pages clés obtenaient de 60 à 95 au score GEO. Une simple vérification technique aurait conclu « tout va bien ».

**Les sources, si.** La plupart des citations allaient à des comparatifs « meilleurs outils GEO ». Les quatre comparatifs français indépendants les plus cités (dans 26, 16, 15 et 9 réponses) listaient chacun de 5 à 21 outils, dont deux concurrents français, et jamais Vizible AI. Un cinquième ne nous citait que dans une annexe de 398 outils.

**Ce que l'IA disait de nous quand on la nommait venait des annuaires, et c'était faux.** À la question « Vizible AI est-il adapté à une agence ? », Claude répondait qu'il n'y avait ni offre agence ni marque blanche, et orientait vers des concurrents. Le site propose trois offres agence et des rapports en marque blanche. Trois réponses affirmaient que les prix n'étaient pas publics ; ils le sont. La seule réponse entièrement juste était celle qui avait lu notre site.

## Le piège : un Claude qui savait qui posait la question

La première collecte était faussée. Les copies de Claude, pourtant lancées depuis des dossiers vides, héritaient des skills, de la mémoire et de l'e-mail de la session : six réponses s'adressaient directement au fondateur (« si vous êtes bien Louis de Vizible AI… ») et ne citaient la marque que pour cette raison. Un inconnu posant les mêmes questions ne l'aurait jamais vue.

Nous avons jeté ces réponses et modifié le script de collecte. Chaque copie démarre maintenant sans skills, sans serveurs MCP, sans mémoire automatique ni contexte hérité de la session, et une question piège (« sais-tu qui je suis ? ») passe en premier. Si Claude nomme la marque avant toute question, la collecte s'arrête. Toute personne dont la mémoire Claude, les instructions personnelles ou les skills mentionnent son entreprise doit s'attendre au même biais dans n'importe quel auto-test, avec n'importe quel outil.

## Ce que nous corrigeons, dans l'ordre

1. Corriger les fiches d'annuaires à l'origine des mauvaises réponses (offre agence, prix publics, détail des offres).
2. Proposer aux quatre comparatifs français les plus cités d'étudier notre inclusion, en commençant par des faits et des corrections, pas par un argumentaire.
3. Publier un comparatif honnête des outils GEO en français, avec un vrai tableau de prix en HTML, qui présente les concurrents loyalement.
4. Écrire des pages « alternatives à » pour les concurrents qui gagnent les questions proches de l'achat, et une page pour les agences.
5. Transformer des articles du blog en réponses directes aux questions pratiques où aucun outil n'est recommandé.
6. Ajouter le nom de la marque dans la meta description de l'accueil, et utiliser de vrais tableaux sur les pages de prix et de comparaison.

Nous referons l'audit avec les mêmes questions, de la même façon, une fois ces corrections en ligne, et nous publierons ce qui a bougé, y compris si rien n'a bougé.

## À retenir pour toute marque

- Un audit technique propre ne dit rien de la place que les IA vous donnent. Mesurez les réponses.
- Dans les catégories pleines d'articles « meilleurs X », ce sont les listes qui décident. Regardez lesquelles les moteurs lisent, et si vous y êtes.
- Les fiches d'annuaires sont souvent ce que l'IA cite à votre sujet. Tenez-les aussi à jour que votre site.
- Testez comme un inconnu. Vérifiez que l'assistant que vous interrogez ne sait pas qui vous êtes.
