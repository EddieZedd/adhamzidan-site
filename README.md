# adhamzidan.com

Personal website of Adham Zidan (أدهم زيدان). Hosted on GitHub Pages, which publishes the `site/` folder whenever this repository changes.

## Folders

- `site/` is the live website (HTML, `style.css`, `site.js`, `images/`). GitHub Pages serves this folder.
- `canvas/` is a copy of the design pages (`*.dc.html`) from the Claude design canvas "AdhamZidan.com". This is the master copy of the content.
- `tools/` holds the build script and its pieces:
  - `build.py` turns `canvas/` into `site/`.
  - `extra.css` has the shared and mobile styles that get added to `style.css`.
  - `sync_credits.py` makes the Credits page wording follow the Discography wording.
  - `blobnames.json` maps canvas image IDs to the files in `site/images/`.

## Updating the site

1. Edit the design on the canvas.
2. Copy the changed canvas pages into `canvas/`. Upload any new images to `site/images/` and add them to `tools/blobnames.json`.
3. Run `python3 tools/build.py`.
4. Commit and push. GitHub Pages publishes it within a minute or two.

## Notes

- Fonts: the site doesn't ship any font files. Apple devices use the Futura and Futura Condensed Medium they already have installed. Other devices get Jost and Barlow Condensed from Google Fonts.
- Separators are shown as `|`. The build swaps any `·` for `|`.
- Discography overlays use lowercase; the Credits page uses the same wording with a capital first letter.
- No Spotify links or embeds anywhere.
