# Palia Tracker

A tracker for Palia bundles, artifacts, relics and weekly villager gifts, for Stefan and Rajko.

Live site: https://stefanxg1.github.io/palia-tracker/ (GitHub Pages, deployed from `main`)

- `index.html` — the page itself
- `items.json` — the shared item list (bundle items, artifacts, relics, villagers)
- `progress/stefan.json`, `progress/rajko.json` — each person's starting progress, copied from the old claude.ai artifacts
- `villagers.json`, `weekly.json`, `gifts.json`, `ingredients.json`, `maplinks.json`, `catalog.json`, `details.json` — reference data the page loads
- `icons/` — item icons from the Palia wiki (palia.wiki.gg), named by item id
- `manifest.webmanifest`, `sw.js`, `app-icon-*.png`, `favicon-*.png` — let Chrome install the site as an app and open it offline
- `tools/` — scripts that rebuild the reference data

## Progress

On first visit the page asks who's tracking. Check-offs are saved in that browser (localStorage), separately for each person. The first time someone is picked in a browser, their progress starts from `progress/<name>.json`.

Use **Export** in the sidebar to download a backup, and **Import** to load it in another browser or PC. Clearing the browser's site data erases the progress saved there, so export first.

## Making changes

Work on a branch and open a pull request. Merging into `main` publishes the site.
