# Gift details

`gifts.json` holds the item card for every villager gift (type, rarity, where, time, bait, how to get), and
`maplinks.json` gets View on Map spots for gifts you can gather, catch or hunt.

```
python tools/gifts/build_gifts.py <work dir> .
```

- `<work dir>/en.json` (optional): https://cdn.th.gl/palia/dicts/en.json (the villagers work dir already has it); without it no new map spots are added
- `<work dir>/nodes/*.raw` (optional): palia.th.gl map node files, `https://cdn.th.gl/palia/nodes/<Map>.<hash>.raw`;
  the current hashes are in the HTML of https://palia.th.gl/maps/Kilima%20Village. Without them no new map spots are added.
- Wiki pages are cached in `<work dir>/gifts_wikitext.json`; delete it to fetch them again.

Items already in `ingredients.json` (hand-written) and existing `maplinks.json` entries are kept as they are, and so are gifts from
earlier weeks that no villager asks for now. The wiki parsing (infobox, How to Obtain text, recipes) is in `tools/wiki.py`.
`thgl_nodes.py` decodes the node files (packed CBOR) into spawn counts per map.

## Pictures

Gift pictures are files in `icons/<slug>.png` (128px, from the wiki's File:<Name>.png) and are listed in `icons/index.json`.
They used to be packed into `icons/pack.json` as small compressed images because claude.ai artifacts limited the file count; that file is gone.
