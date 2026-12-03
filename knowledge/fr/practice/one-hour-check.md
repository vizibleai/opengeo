# Le diagnostic en une heure

Ni skill, ni outils : un navigateur et une heure, un maillon de la chaîne à la fois. Vous n'aurez pas de chiffres, mais vous saurez à peu près où votre chaîne casse.

## Maillon 1, Lire (10 minutes)

1. **robots.txt.** Ouvrez `yoursite.com/robots.txt`. Tout `Disallow: /` sous `OAI-SearchBot`, `ChatGPT-User`, `PerplexityBot`, `Claude-SearchBot`, `Claude-User`, `Googlebot`, `Bingbot`, ou sous `*`, retire la marque des réponses de ce moteur.
2. **Le CDN.** Derrière Cloudflare ou un autre CDN, vérifiez que « block AI bots » ou un défi anti-bots n'est pas activé.
3. **Sans JavaScript.** Désactivez JavaScript dans les outils de développement de votre navigateur, puis rechargez la page d'accueil et la page des tarifs. Ce que vous voyez correspond à peu près à ce que lisent la plupart des robots IA.

## Maillon 2, Trouver (15 minutes)

4. **Trois questions d'acheteur,** sans votre nom, avec les mots d'un client (« où acheter du bon café en grains en ligne pour ma machine expresso »), dans ChatGPT, Gemini et Perplexity, chacune dans une conversation temporaire ou privée. Notez qui est nommé.
5. **Les recherches du moteur.** Pour les mêmes questions, cherchez la version courte sur Google et sur Bing (« meilleur café en grains machine expresso en ligne 2026 »). Votre site est-il dans les dix premiers résultats ? Êtes-vous dans les listes qui y sont ?
6. **Indexé ?** Cherchez `site:yoursite.com` sur Google et sur Bing. Les pages clés absentes ne peuvent pas alimenter AI Overviews, AI Mode ni Copilot.

## Maillon 3, Citer (10 minutes)

7. **Ouvrez les sources** des réponses qui ne vous ont pas nommé. Notez les listes, forums, vidéos et sites d'avis, et s'ils vous nomment.
8. **Comparez une page.** Mettez votre meilleure page pour une question perdue à côté de la page que le moteur a citée. Laquelle répond le plus directement à la question, avec le plus de faits ?

## Maillon 4, Reprendre (10 minutes)

9. **Les deux premières phrases** de cette page : répondent-elles à la question, avec le nom de votre marque dedans ?
10. **Les prix en texte** sur la page des tarifs, pas seulement dans des images ou des curseurs.

## Maillon 5, Recommander (15 minutes)

11. **« Qu'est-ce que <marque> ? » et « combien coûte <marque> ? »** dans chaque moteur. Est-ce juste ? Les mauvaises réponses viennent en général d'une ancienne page ou d'un profil tiers : ouvrez les liens cités.
12. **« Alternatives à <votre principal concurrent> ».** Êtes-vous dans la liste ? Si vous êtes nommé sans être choisi, notez la raison donnée.
13. **Vos profils** sur les deux ou trois sites d'avis ou annuaires de votre catégorie : même description que sur le site ? À jour ?

## Avant de fermer l'onglet

14. **« Comment nous avez-vous connus ? »** Ajoutez « ChatGPT ou un autre assistant IA » comme réponse possible.
15. **Notez tout :** les questions, qui était nommé, où ça semblait casser. C'est votre point de départ pour le mois prochain.

Pour la version complète, avec 30 questions, six moteurs, le parcours de recherche de Claude et un diagnostic par réponse, lancez le skill OpenGEO.
