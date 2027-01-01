# dahrouj.com

Real estate website (Right at Home Realty, Brokerage), hosted on GitHub Pages from `master`. There is no header bar (the menu lists What’s my home worth?, Selling, Buying, Ottawa Market, Moving to Ottawa and Contact; the footer lists Neighbourhoods, Cottages, Calculators and Privacy): each page opens with the Dahrouj house logo standing in for the “D” of “dahrouj.com” (`assets/img/dahrouj-logo.png`, drawn in the site colour) and a Menu button. The brokerage logo is in the footer.

## Files

- `index.html` (home), `selling.html` and `buying.html` (guides; their market numbers come from `data/stats.json`), `neighbourhoods.html` (map, comparison table and nine areas), `market.html` (Ottawa Market: monthly report), `404.html` (shown for missing pages), `home-value.html` (free home value request: just the address), `calculators.html` (land transfer tax, mortgage payment with CMHC insurance, affordability, shown one at a time in tabs), `moving-to-ottawa.html` (relocation, newcomers to Canada, military postings), `cottages.html` (buying a cottage near Ottawa), `contact.html` (consultation form; `contact.html#search` and `#cottage` open it as a custom search request and a simplified office map drawn from OpenStreetMap data, `assets/img/office-map.svg`), `fairfee.html` (FairFee™ fees page, paused: it redirects to the home page and is left out of the menu, home page and sitemap until `SHOW_FAIRFEE` in `scripts/build_pages.py` is set back to `True`), `privacy.html` (privacy policy, linked from the footer and under each form)
- `assets/css/site.css`, `assets/js/site.js` — shared styles and script.
- `scripts/build_pages.py` — writes every page (shared header, footer, text and the market numbers from `data/stats.json`). Edit the text there and run `python3 scripts/build_pages.py`; the monthly stats workflow runs it too.
- `scripts/guide_pages.py` — text for the selling, buying and neighbourhood guides, plus the Ottawa map. Program limits (FHSA, Home Buyers’ Plan, HST rebates, minimum down payment) and O-Train status (`TRAIN`, `AREAS`) are typed there, so check them when rules change or a line opens.
- `assets/fonts/` — Schibsted Grotesk and Poppins, self-hosted (SIL Open Font License, licence files included) so no visitor data goes to Google Fonts.
- `data/fees.json` — FairFee terms (kept while the page is paused): 1.5% listing brokerage, 2% buyer's brokerage, and buyer cash back prorated at $1,000 per $400,000 of purchase price (shown only in the calculator), and the $2,500 closing-cost estimate used in the buying estimate (`closingCostsEstimate`).
- Calculator rules (Ontario land transfer tax brackets, CMHC premiums, the 5.25% stress-test floor, 39%/44% debt limits) live in `assets/js/site.js`; check them when governments change the rules.
- `data/rates.json` — interest rates on the calculators page. The Bank of Canada rate, its last ten changes and the banks' prime rate update themselves: the workflow below checks the Bank's data feed several times every weekday, and a new rate shows there within about a day of taking effect. New rates go live by themselves; set `PUBLISH_RATES` in the workflow to `"false"` to have them wait in a pull request instead. The mortgage rates (`default`, `low`, `high`, `asOf`) are typed in by hand: refresh them with every monthly stats update, before merging it. Low = best advertised insured 5-year fixed, high = big-bank average, default = the middle. Add each new year's announcement dates to `decisionDates`.
- `data/stats.json` — Ottawa market numbers. Updated by the monthly workflow below.

## Home page photo

`assets/img/hero-canal*.webp`: the Rideau Canal from Laurier Avenue by Dylan Phair, from Unsplash (free under the Unsplash License; no credit required). `hero-canal.webp` and `hero-canal-1400.webp` are wide crops for computers, and `hero-canal-tall.webp` is a portrait crop for phones. Each has a smaller `.avif` copy that most browsers load instead.

## Lake outlines

The Cottages page draws Big Rideau Lake, Mississippi Lake, Calabogie Lake and White Lake from OpenStreetMap shorelines (`assets/img/lakes.json`, simplified SVG paths; © OpenStreetMap contributors).

## Link previews

When a page is shared (text message, Facebook, LinkedIn, WhatsApp), the preview shows a 1200×630 image from `assets/img/share/`, one per page, set in the page script's `SHARE` list. To change the wording or add a page, edit `scripts/make_share_images.py` and run it. The Parliament photos (`ottawa.jpeg`, `ottawa2.jpg`) come from the previous version of the site.

## Search engines and AI assistants

Every page has its own title, description and canonical link. The home page carries `RealEstateAgent` structured data (services, areas served, topics), pages with common questions carry `FAQPage` data, and every inner page has breadcrumbs. Titles and descriptions are in the `PAGES` list in `scripts/build_pages.py`; the market page’s title and description pick up the new month by themselves. `sitemap.xml` (a page’s date moves only when its title or main content changes, not the shared menu or footer) and `robots.txt` are generated with the pages, and `llms.txt` gives AI assistants a plain summary of the business. Keep the name, address and phone identical here, on Google Business Profile and on the brokerage roster.

## Contact and home value forms

The forms send through [Web3Forms](https://web3forms.com), which works on static hosts like GitHub Pages. The access key (for mohamed@dahrouj.com) is set in `WEB3FORMS_KEY` at the top of `assets/js/site.js`. Web3Forms keys are meant to sit in public page code; one key covers every form, and each message's subject line says which form it came from. To change where messages go, create a new key at web3forms.com and replace it there. If you change form or address providers, update `privacy.html` (generated from the `PRIVACY` text in the page script) to name them.

## Address suggestions (home-value.html)

The address box suggests real addresses as people type, using Geoapify's free plan (3,000 lookups a day; the key is in `ADDRESS_LOOKUP.key` in `assets/js/site.js`). The free plan requires a "Powered by Geoapify" and OpenStreetMap credit, which shows at the bottom of the suggestion list. Restrict the key to `dahrouj.com` under the key's allowed origins in the Geoapify dashboard so others can't use your quota. Google Places (`provider: "google"`) and Canada Post AddressComplete (`provider: "canadapost"`) are also wired in if you'd rather use one of those. With no key, the box works as a normal text field.

## Monthly market stats

`.github/workflows/monthly-stats.yml` runs on the 6th, 9th and 13th of each month. It downloads the Ottawa Real Estate Board's monthly market update PDF, extracts the headline numbers with `scripts/update_stats.py`, and opens a pull request that changes `data/stats.json`. Check the numbers against the PDF and merge to publish.

To run it by hand: Actions tab → Monthly market stats → Run workflow (optionally enter a month like `2026-09`).

One-time setting: Settings → Actions → General → Workflow permissions → allow GitHub Actions to create pull requests.

The browser and Google icon is the D logo in purple on a transparent background: `assets/img/icon.svg` is the master, with `icon-48.png`, `icon-96.png`, `icon-192.png` and `favicon.ico` made from it. It uses a lighter purple (#7A4FE0) than the site so it shows on dark browser tabs. `apple-touch-icon.png` keeps a solid background because iPhones show transparency as black.
