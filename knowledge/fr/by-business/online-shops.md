# La chaîne pour les boutiques en ligne

Les clients demandent des produits avec des contraintes : « chaussures de running pour pieds plats à moins de 120 euros », « un moulin à café silencieux pour une petite cuisine ». Les réponses shopping des IA affichent des produits avec leurs prix, leurs notes et l'endroit où les acheter. Chaque maillon de la chaîne a sa version boutique.

## Maillon 1, Lire : des fiches produits qu'un robot peut exploiter

Le prix, le stock et les options sont souvent chargés en JavaScript. Vérifiez une fiche produit avec JavaScript désactivé : si le prix ou la mention « en stock » n'y est pas, la plupart des robots IA ne les voient pas non plus.

## Maillon 2, Trouver : flux et marketplaces

- **Flux marchands.** Google Merchant Center (fiches gratuites) et Bing Merchant Center alimentent les résultats shopping des surfaces IA de Google et de Copilot. Gardez le flux complet et synchronisé avec le site : quand le flux et la page ne sont pas d'accord sur le prix ou le stock, les produits sont écartés.
- **Marketplaces.** Les moteurs les citent souvent. Vérifiez où vos produits sont listés, et sous quel titre, quelle description et quel prix. Un produit vendu sous un titre vague est invisible pour les questions qui le décrivent précisément.
- **Guides.** Les moteurs cherchent « meilleur <produit> pour <usage> » ; les grilles de catégories correspondent rarement à ces recherches, les guides d'achat, si.

## Maillon 3, Citer : des guides, pas des grilles

Les pages « comment choisir » qui répondent à une question d'acheteur et renvoient vers quelques produits sont bien plus citées que les pages catégories. Écrivez-les pour vos principales catégories, avec les mots des clients, et un tableau comparatif. Les avis indépendants et les vidéos de vos produits comptent pour la même raison.

## Maillon 4, Reprendre : des faits en texte

Sur chaque fiche produit : nom, prix, disponibilité, tailles, matières, dimensions, compatibilité, contenu de la boîte, délai et coût de livraison, retours. Un produit par page, et un schema `Product` avec `brand`, `sku` ou `gtin`, `offers` (prix, devise, disponibilité) et uniquement de vraies notes, conformes à ce qu'affiche la page. Répondez aux questions que les acheteurs se posent sur le produit, de façon visible sur la page.

## Maillon 5, Recommander : notes et raisons

Les moteurs choisissent les produits dont les avis mentionnent la contrainte du client (« silencieux », « pour pieds plats »). Demandez aux acheteurs des avis qui disent comment ils utilisent le produit. Quand une réponse écarte votre produit, la raison est en général un prix, une gamme de tailles ou un délai de livraison : vérifiez si elle est vraie, et toujours d'actualité, sur chaque page qui l'affirme.

## Questions pour l'audit

Des questions produit avec un budget, une contrainte, un usage, une taille ou une compatibilité ; « meilleur <produit> pour <usage> » ; « <produit A> ou <produit B> » ; « où acheter <produit> en <pays> ».
