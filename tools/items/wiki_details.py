"""Details for every item on the Items page, from each item's Palia Wiki page:
rarity, a short "where" line, how to get it, and what it's made from (its recipe).

    python tools/items/wiki_details.py <work dir>
    python tools/items/build_catalog.py

Writes tools/items/wiki_details.json ({slug: {name, rarity, where, details, madeFrom}}), which build_catalog.py merges in.
The wiki pages are cached in <work dir>/items_wikitext.json; delete it to fetch them again (about 70 requests).
"Used In" comes from the recipes: the page lists every item whose recipe needs this one.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wiki import fetch, how, infobox, made_from, rarity, slug, where  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "wiki_details.json"


def main(work):
    names = [e["name"] for e in json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))["items"]]
    Path(work).mkdir(parents=True, exist_ok=True)
    wt = fetch(names, str(Path(work) / "items_wikitext.json"))
    out, nopage = {}, 0
    for n in names:
        t = wt.get(n, "")
        if not t:
            nopage += 1
            continue
        _, f = infobox(t)
        e = {"name": n, "rarity": rarity(f), "where": where(f), "details": how(t, f, limit=560, paras=3, name=n), "madeFrom": made_from(f)}
        e = {k: v for k, v in e.items() if v}
        if len(e) > 1:
            out[slug(n)] = e
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8")
    c = lambda f: sum(1 for e in out.values() if e.get(f))
    print(len(names), "items;", nopage, "without a wiki page;", "rarity", c("rarity"), "where", c("where"), "details", c("details"), "recipes", c("madeFrom"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".wiki-cache")
