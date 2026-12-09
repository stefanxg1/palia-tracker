# Items page data

`catalog.json` is the list on the Items page: every item, the storage chest tab it sorts into, where to get it,
a picture, and the limited-time event when there is one. "Used In" is worked out by the page itself.

```
python tools/items/build_catalog.py
```

It merges, first source wins:

1. `items.json`, `ingredients.json`, `gifts.json` and the villagers' liked gifts (the app's own data, with "where to get" and icons in `icons/`)
2. `tools/items/wiki_items.json`: every other item from the Palia Wiki, with its description and the wiki's picture.
   Its storage tab replaces the one worked out from the app's data.

The weekly gifts workflow runs this too, so the catalog stays in step with new gift icons.

3. `tools/items/wiki_details.json`: rarity, a short "where" line and the recipe of every item, read from its own wiki page.
   It only fills gaps. Its "how to get" text goes to `details.json` (for items the app has no text for),
   which the page loads the first time an item card opens. "Used In" on the cards comes from these recipes too.

## New items before the wiki has pages

`tools/items/extra_items.json` holds items added by hand from patch notes, before the wiki has pages for them
(currently patch 0.209: Echo Expeditions rewards, rings and Reward Packs, the Snowy Chalet set, Frozen Ore, Snowpods and more).
`build_catalog.py` always reads it, so the weekly workflow keeps them. An item there only fills gaps: once the wiki
has a page and `wiki_items.json` / `wiki_details.json` know the item, their data wins.

## Updating the item details

```
python tools/items/wiki_details.py <work dir>
python tools/items/build_catalog.py
```

`wiki_details.py` fetches the wiki page of every item in `catalog.json` (about 70 requests, cached in
`<work dir>/items_wikitext.json`; delete that file to fetch again). The wiki parsing is shared with the gifts in `tools/wiki.py`.

## Updating the wiki items

`wiki_items.json` is made from the wiki-derived catalog in VPKSoft's
[Palia Storage Viewer](https://github.com/VPKSoft/palia_storage_viewer) (`src/data/wikiItems.json`):

```
git clone --depth 1 https://github.com/VPKSoft/palia_storage_viewer ../psv
python tools/items/import_wiki.py ../psv/src/data/wikiItems.json
python tools/items/build_catalog.py
```

`import_wiki.py` maps the wiki's item categories (and decor subcategories such as Plush, Light, Chair)
to the storage tabs, marks the Winter and Spring Fever decor sets as event items, and leaves out things that
never sit in storage (stickers, nameplates, tools, ranch animals, house add-ons, currencies, plot landscapes).

## License

The item names, descriptions and pictures from the wiki come from the [Palia Wiki](https://palia.wiki.gg) contributors
and are licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); so are `wiki_items.json`, `wiki_details.json`, `catalog.json` and `details.json`,
which adapt them. Pictures are loaded from palia.wiki.gg, not stored here. Game art © Singularity 6.
