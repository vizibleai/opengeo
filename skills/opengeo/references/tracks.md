# Business-type checks

Read the section for `type` in `brand.json`; a brand that is two types (a SaaS with services, a shop with a store) gets both. Every check is tagged with the link of the chain it belongs to: report it in that part of the report.

## ecommerce

Buyers ask for products under constraints ("waterproof hiking boots for wide feet under 150 euros"), and shopping answers list products with a price, a rating and where to buy.

- **Product facts as text** (links 1 and 4): name, price, stock, sizes, materials, compatibility, delivery time and cost, returns, on each product page. Run `page_score.py` on two or three of them.
- **Product schema** (link 4): `Product` with `brand`, `sku` or `gtin`, `offers` (price, currency, availability) and `aggregateRating` only if the ratings are real, one product per page, matching the page. `make_fixes.py` gives a template.
- **Shopping feeds** (link 2): is the catalogue in Google Merchant Center (free listings) and Bing Merchant Center? Google's and Copilot's shopping results draw on them. Ask the user: it can't be seen from outside.
- **Marketplaces and review sites** (links 2 and 3): the ones the answers cite (Amazon, the country's marketplaces, Trustpilot, the category's review sites). Is the brand there, with current products and recent reviews, under titles that match how buyers describe the product?
- **Buying guides** (link 2): "how to choose" pages that answer a buyer's question and point to a few products get cited far more than category grids.

## local

Buyers ask for a place: near me, a district, a city, open now, booking. Local answers lean on map listings and reviews more than on websites.

- **Name, address and phone, character for character** (link 3): footer and contact page, `LocalBusiness` schema, Google Business Profile, Apple Business Connect, Bing Places, the country's directories, the trade's review sites. Line them up and list every difference, abbreviations and phone formats included.
- **Google Business Profile** (links 2 and 5): the right primary category, hours including holidays, services or menu, photos, recent reviews and the owner's replies. Ask the user to check it or paste it.
- **One page per location** (links 1 and 4), each with address, hours, map, services and access, and its own `LocalBusiness` schema.
- **Reviews** (link 5): count, rating and how recent, on the sites the answers cite, against the competitors named. A steady stream of recent reviews counts more than a high rating from years ago.
- **Local sources** (link 2): city guides, local press, associations, "best <trade> in <city>" lists. Add them to the citation gap.

## saas

Buyers look for a tool by job, team size, the tools they use, budget and constraints (GDPR, SSO, where data is stored).

- **Pricing page** (link 4): every plan, price and limit as text, with what each includes. Prices "on request": say for whom, and give a starting price or a range if the business can.
- **Comparison and alternatives pages** (link 5) for the competitors the answers recommend (`fixes.md`).
- **Integrations** (link 2): one page per major integration, and a listing in the marketplace of each tool it connects to. Answers often pick tools by what they plug into.
- **The category's review sites** (link 3): G2, Capterra and the market's equivalents, with a complete profile, the right category and recent reviews.
- **Security and compliance as text** (link 4): certifications, data location, GDPR. Never a certification the brand doesn't hold.

## services

Agencies, consultants, firms, freelancers. Buyers ask for a provider by need, sector, size, city and budget.

- **One page per service** (links 2 and 4) and, where it is true, per sector, each saying who it's for, what's included, how long it takes, the price or a range, and how it works.
- **Proof as text** (link 5): case studies the clients agreed to, results with their context, the team's names and roles.
- **The profession's directories and rankings** (link 2): agency directories, professional bodies, "best <service> in <city>" lists. Add them to the citation gap.
- **The founders' and team's voice** (link 3): talks, interviews, guest articles and podcasts are cited for expertise questions.

## devtool

Developers ask coding agents, and the agents choose tools from what they read.

- **Docs an agent can follow** (links 1 and 4): a quickstart that works from top to bottom on one page, install and auth steps as copyable text, the current package name and version in every example, Markdown versions of the docs pages.
- **An agent's first try** (link 5). With the user's agreement, start a fresh agent in an empty temporary folder with one brief: build the smallest real task with the product in a new project, reading only the public docs at <docs URL>, and list every step that failed. Record whether it finished and where it stopped. Never use the user's production keys: stop at authentication without a test key.
- **What agents write from memory** (link 5): in a fresh agent told not to search, ask for the code of the same task, and compare package name, imports, methods and versions with the current docs. The mistakes come from old docs, posts and answers: fix them or mark them outdated.
- **Registries and repositories** (link 2): the package registry pages (npm, PyPI, crates.io…), the README and the ecosystem's directories (plugin, extension and MCP registries) say the same as the docs.
