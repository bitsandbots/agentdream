# site

`site/` is the static agentdream.dev page. `site/page.html` is the source. `site/index.html` is built from it by `scripts/build_site.py`.

## Sub-features

- `site-serve` serves `site/index.html` over HTTP.
- `site-playwright` opens the page in Playwright and checks the title and headline.
- `site-build` rebuilds `index.html` from `page.html`. A test fails if they drift.

## How to get to it (user POV)

- Open https://agentdream.dev
- Or open `site/index.html` locally.

## Driving it with agentdream CLI

This feature uses Playwright, not the CLI.

Preconditions:

- `python3 -m http.server 8765 --directory site` is running.
- Record `VERIFY_HTTP_PID` for cleanup.
- Playwright is available. If it is not installed, report the path as unreachable and do not claim it verified.

- **Open page.** Navigate to `http://127.0.0.1:8765/`. The document title is `agentdream`.
- **Headline.** The page shows the product headline from `site/page.html`.
- **Proof.** Save a screenshot and the page title under the evidence directory.
- **Stop server.** Kill the HTTP PID this run started.

## Gotchas

- Edit `site/page.html`, then run `python scripts/build_site.py`. Do not hand-edit `index.html`.
- A push to `main` that touches `site/` deploys the site. Factory agents never push to `main`.
- Issue #17 will add a review page. Until that lands, Playwright is only for `site/`.
