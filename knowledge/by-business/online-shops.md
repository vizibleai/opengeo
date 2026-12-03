# The chain for online shops

Shoppers ask for products with constraints: "running shoes for flat feet under 120 euros", "a quiet coffee grinder for a small kitchen". AI shopping answers show products with prices, ratings and where to buy them. Each link of the chain has its shop version.

## Link 1, Read: product pages a crawler can use

Price, stock and options are often loaded by JavaScript. Check a product page with JavaScript off: if the price or the "in stock" isn't there, most AI crawlers don't see it either.

## Link 2, Found: feeds and marketplaces

- **Merchant feeds.** Google Merchant Center (free listings) and Bing Merchant Center feed the shopping results of Google's AI surfaces and Copilot. Keep the feed complete and in sync with the site: when the feed and the page disagree on price or stock, products get dropped.
- **Marketplaces.** Engines often cite them. Check where your products are listed, under which title, description and price. A product sold under a vague title is invisible to the questions that describe it precisely.
- **Guides.** Engines search "best <product> for <use>"; category grids rarely match those searches, buying guides do.

## Link 3, Cited: guides, not grids

"How to choose" pages that answer a buyer question and point to a few products are cited far more than category pages. Write them for your top categories, in the shopper's words, with a comparison table. Independent reviews and videos of your products count for the same reason.

## Link 4, Lifted: facts as text

On every product page: name, price, availability, sizes, materials, dimensions, compatibility, what's in the box, delivery time and cost, returns. One product per page, and `Product` schema with `brand`, `sku` or `gtin`, `offers` (price, currency, availability) and real ratings only, matching what the page shows. Answer the questions buyers ask about the product, visibly on the page.

## Link 5, Recommended: ratings and reasons

Engines pick products whose reviews mention the shopper's constraint ("quiet", "for flat feet"). Ask buyers for reviews that say how they use the product. When an answer sets your product aside, the reason is usually a price, a size range or a delivery delay: check whether it's true, and current, on every page that says it.

## Questions for the audit

Product questions with a budget, a constraint, a use, a size or a compatibility; "best <product> for <use>"; "<product A> or <product B>"; "where to buy <product> in <country>".
