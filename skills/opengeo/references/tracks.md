# Checks for each type of business

Read the section for `type` in `brand.json`. A brand can match two (a SaaS with a services arm, a shop with a physical store): do both.

## ecommerce

Buyers ask AI for products with constraints ("waterproof hiking boots for wide feet under 150 euros"), and AI shopping answers list products with prices, ratings and where to buy.

- **Product facts as text** on each product page: name, price, availability, size, material, compatibility, delivery time and cost, returns. Check two or three product pages with `page_score.py`.
- **Product schema on every product page:** `Product` with `brand`, `sku` or `gtin`, `offers` (price, currency, availability) and, if real, `aggregateRating`. One product per page, matching what the page shows. `make_fixes.py` gives a template.
- **Merchant listings:** is the catalogue in Google Merchant Center (free listings) and Bing Merchant Center? Those feeds power Google's and Copilot's shopping results. Ask the user; you can't check it from outside.
- **Marketplaces and reviews:** which marketplaces and review sites the answers cite (Amazon, the country's marketplaces, Trustpilot, the category's review sites). Is the brand there, with current products and recent reviews?
- **Category and guide pages:** "how to choose" pages that answer buyer questions and point to products get cited far more than bare category grids.

## local

Buyers ask "near me", a neighbourhood, a city, opening hours, booking. Local answers lean on map listings and reviews more than on websites.

- **Name, address and phone, identical everywhere:** the site's footer and contact page, the `LocalBusiness` schema, Google Business Profile, Apple Business Connect (Apple Maps), Bing Places, the country's directories, and the review sites of the trade. Put them side by side and list every difference, down to abbreviations and phone formats.
- **Google Business Profile:** right categories, opening hours (including holidays), services or menu, photos, recent reviews and the owner's replies. Ask the user to check it, or to paste its details.
- **One page per location** for brands with several, each with its address, hours, map, services and directions, and its own `LocalBusiness` schema.
- **Reviews:** count, rating and recency on the sites the answers cite, against the competitors named. A steady flow of recent reviews matters more than a high rating from years ago.
- **Local sources:** the city's guides, local press, associations, "best <trade> in <city>" lists. Add them to the mention gap.

## saas

Buyers ask for tools by job, team size, stack, budget and constraints (GDPR, SSO, data location).

- **Pricing page** with every plan, price and limit as text, and what each plan includes. If prices are "on request", say who it's for and give a starting price or range if the business can.
- **Comparison and alternatives pages** for the competitors that win answers (see `fixes.md`).
- **Integrations:** one page per major integration, and listings in the marketplaces of the tools it integrates with. Answers often name tools by what they plug into.
- **Review sites of the category** (G2, Capterra, the market's equivalents): profile complete, category right, recent reviews.
- **Security and compliance facts as text:** certifications, data location, GDPR. Never claim a certification the brand doesn't have.

## services

Agencies, consultants, firms, freelancers. Buyers ask for a provider by need, sector, size, city and budget.

- **One page per service** and, where it's true, per sector served, each answering "who is it for, what's included, how long, how much (or a range), how it works".
- **Proof as text:** case studies with the client's agreement, results with their context, the team's names and roles.
- **Directories and rankings** of the profession and the country (agency directories, professional bodies, "best <service> in <city>" lists): add them to the mention gap.
- **Founder and team presence:** talks, interviews, guest articles and podcasts get cited for expertise questions.

## devtool

Developers ask coding agents, and agents pick tools by what they read in docs.

- **Docs an agent can follow:** a quickstart that works top to bottom without jumping between pages, install and auth steps as copyable text, the current package name and version in every example, and Markdown versions of docs pages.
- **Test it.** With the user's permission, start a fresh agent in an empty temporary folder and give it only: "Using only <docs URL>, set up <product> in a new <language> project and <smallest real task>. Report every step that failed." Record whether it finished and where it got stuck. Never use the user's production keys; stop at the auth step without a test key.
- **What agents write from memory:** in a fresh agent told not to search, ask for the code for the smallest real task and compare it with the current docs (package name, imports, methods, versions). What's wrong comes from old docs, posts and answers: fix or mark them as outdated.
- **Registries and repositories:** package registry pages (npm, PyPI, crates.io...), the GitHub README, and any directories of the ecosystem (plugin or extension directories, MCP registries) say the same thing as the docs.
