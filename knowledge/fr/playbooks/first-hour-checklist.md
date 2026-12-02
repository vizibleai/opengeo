# La première heure : 15 vérifications, sans outil

Si vous n'avez qu'une heure, faites celles-ci, dans cet ordre. Chacune ne demande qu'un navigateur.

## Les IA peuvent-elles vous lire ? (15 minutes)

1. **robots.txt.** Ouvrez `votresite.com/robots.txt`. Cherchez `Disallow: /` sous `OAI-SearchBot`, `ChatGPT-User`, `PerplexityBot`, `Claude-SearchBot`, `Claude-User`, `Googlebot`, `Bingbot`, ou sous `*`. Chacun de ces blocages empêche le moteur concerné de vous citer.
2. **Les réglages anti-robots du CDN.** Si le site passe par Cloudflare ou un autre CDN, vérifiez si une option du type « bloquer les robots IA » ou une vérification anti-robots est activée. Elle peut bloquer des robots que robots.txt autorise.
3. **Votre page sans JavaScript.** Dans Chrome, ouvrez les outils de développement, désactivez JavaScript, puis rechargez votre page d'accueil et votre page de tarifs. Ce que vous voyez correspond à peu près à ce que lisent la plupart des robots des IA.
4. **Indexé ?** Cherchez `site:votresite.com` sur Google et sur Bing. Les pages importantes qui manquent ne peuvent pas alimenter AI Overviews, AI Mode ou Copilot.

## Disent-elles les bonnes choses sur vous ? (20 minutes)

5. **Demandez « c'est quoi <marque> ? »** dans ChatGPT, Gemini et Perplexity, à chaque fois dans une conversation temporaire ou privée. Est-ce bien de vous qu'il s'agit ? Est-ce juste ?
6. **Demandez votre prix.** « Combien coûte <marque> ? » Comparez avec votre page de tarifs. Les mauvaises réponses viennent en général d'une ancienne page ou d'une page tierce : ouvrez les liens cités.
7. **Votre phrase.** Lisez le titre de votre page d'accueil, sa meta description et votre page « à propos ». Disent-ils ce que vous êtes, pour qui et où, en une phrase simple ? Disent-ils la même chose ?

## Êtes-vous choisi ? (20 minutes)

8. **Posez trois questions d'acheteur** sans votre nom, avec les mots qu'emploierait un client (« où acheter du bon café en grains en ligne pour ma machine à espresso »). Êtes-vous nommé ? Qui l'est ?
9. **Demandez « alternatives à <votre principal concurrent> ».** Êtes-vous dans la liste ?
10. **Ouvrez les sources.** Pour les réponses qui ne vous ont pas nommé, ouvrez les liens cités. Notez les listes, forums et sites d'avis qui nomment vos concurrents.

## Gains rapides (5 minutes chacun)

11. **Les prix en texte** sur la page de tarifs, pas seulement dans des images ou des curseurs.
12. **Une page répond à une question :** prenez la question d'acheteur perdue la plus proche de l'achat, et vérifiez que vous avez une page qui y répond dans ses deux premières phrases.
13. **Les profils :** votre description sur les deux ou trois sites d'avis ou annuaires qu'utilise votre catégorie. Même phrase que sur le site ? À jour ?
14. **« Comment nous avez-vous connus ? »** Ajoutez « ChatGPT ou un autre assistant IA » parmi les choix.
15. **Notez tout :** les questions posées et qui a été nommé. C'est votre point de référence pour le mois prochain.

Pour la version complète, avec 30 questions, six moteurs et un rapport chiffré, lancez le skill OpenGEO.
