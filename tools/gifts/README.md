# Gift details

`gifts.json` holds the item card for every villager gift (type, rarity, where, time, bait, how to get), and
`maplinks.json` gets View on Map spots for gifts you can gather, catch or hunt.

```
python tools/gifts/build_gifts.py <work dir> .
```

- `<work dir>/en.json`: https://cdn.th.gl/palia/dicts/en.json (the villagers work dir already has it)
- `<work dir>/nodes/*.raw` (optional): palia.th.gl map node files, `https://cdn.th.gl/palia/nodes/<Map>.<hash>.raw`;
  the current hashes are in the HTML of https://palia.th.gl/maps/Kilima%20Village. Without them no new map spots are added.
- Wiki pages are cached in `<work dir>/gifts_wikitext.json`; delete it to fetch them again.

Items already in `ingredients.json` (hand-written) and existing `maplinks.json` entries are kept as they are.
`thgl_nodes.py` decodes the node files (packed CBOR) into spawn counts per map.

## Pictures

The artifact can hold at most 512 files, so gift pictures that aren't in `icons/` live in **`icons/pack.json`**
(`{slug: data URL}`): small th.gl WebP icons where they exist, otherwise the wiki picture resized to 96px.
The page loads it when the Weekly Gifts page opens. `tools/villagers/build.py` treats pack entries as present.
