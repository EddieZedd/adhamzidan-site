# Notes for Claude

This repository is Adham Zidan's website (adhamzidan.com). GitHub Pages publishes `site/` (workflow in `.github/workflows/pages.yml`, runs on every push to `main`). Netlify is no longer used. See README.md for the folders.

When Adham asks to "publish the site":
1. Read the current pages from the design canvas artifact "AdhamZidan.com" (`project/*.dc.html`) and copy them into `canvas/`.
   The Arabic pages (`project/*-ar.dc.html`) go into `canvas/ar/` the same way; the canvas copy is the source of truth, including any edits made directly on the "Current Arabic site" page.
2. If the canvas uses any `/_blob/…` image that is not in `tools/blobnames.json`, download it into `site/images/` under a readable name and add it to the map.
3. Run `python3 tools/build.py`, then `python3 tools/build_ar.py` for the Arabic site (canvas/ar/*-ar.dc.html → site/ar/, adhamzidan.com/ar/). Both must finish without errors and leave no `_blob`, `.dc.html` or `{{` in `site/`.
4. Commit with a short message, as Adham Zidan <eddie@adhamzidan.com>, and push to `main`.

House rules:
- Separators are `|`, never `·`.
- Discography overlay roles start with a lowercase letter. Credits copies the Discography wording with a capital first letter.
- No Spotify anywhere.
- Never ship font files. Futura comes from the visitor's own device, with Jost and Barlow Condensed from Google Fonts as fallbacks.
- The contact email is eddie@adhamzidan.com. No phone number or home address goes on the site.
