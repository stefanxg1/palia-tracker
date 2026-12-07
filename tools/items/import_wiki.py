"""Turn a Palia wiki item list into tools/items/wiki_items.json for build_catalog.py.

    python tools/items/import_wiki.py <wikiItems.json>

The input is the wiki-derived catalog from VPKSoft's Palia Storage Viewer
(https://github.com/VPKSoft/palia_storage_viewer, src/data/wikiItems.json: name, category, group,
subcategories, description and the wiki image URL of every item page on palia.wiki.gg).
That data comes from the Palia Wiki and is CC BY-SA 4.0, and so is wiki_items.json.

Each item gets the storage chest tab it sorts into. Things that never sit in storage
(stickers, nameplates, tools, ranch animals, house add-ons, currencies, plot landscapes) are left out.
"""
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent / "wiki_items.json"

SKIP_CATS = {"Sticker", "Nameplate", "Tool", "Creature", "Animal", "Currency", "Housing Add-ons", ""}
CAT_TAB = {
    "Bug": "Bugs", "Fish": "Fish",
    "Consumable": "Cooking", "consumable": "Cooking", "Product": "Cooking", "Ingredient": "Cooking",
    "Crop": "Crops", "Fruit": "Crops", "Vegetable": "Crops", "Seed": "Crops", "Fertilizer": "Crops",
    "Equipment": "Equipment", "Crafter": "Equipment", "Storage": "Equipment",
    "Gatherable": "Gatherables", "Gatherables": "Gatherables", "Junk": "Gatherables",
    "Material": "Materials", "Tint": "Tints", "Treat": "Treats",
    "Wallpaper": "Surfaces", "Floor": "Surfaces", "Flooring": "Surfaces", "Roof": "Surfaces",
    "Decor": "Decor", "Customization": "Decor", "Landscaping": "Decor", "Artifact": "Decor",
    "Quest Item": "Quest Items", "Quest": "Quest Items", "Book": "Other", "Item": "Other",
}
# Decor subcategories that have their own storage tab (patch 0.206)
SUB_TAB = [
    ({"Plush"}, "Plushes"),
    ({"Light", "Candle Decor"}, "Lights"),
    ({"Bed", "Chair", "Couch", "Seating"}, "Sittables"),
    ({"Growable Furniture", "Decorative Flowers", "Flowers", "Trees"}, "Growables"),
    ({"Roofing", "Flooring", "Starstone Wallpapers"}, "Surfaces"),
    ({"Bottles and Jars", "Book", "Dish Decor", "Document Decor", "Drinkware", "Food Decor", "Tool Decor", "Clothing Decor"}, "Knickknacks"),
]
GROWABLE_GROUPS = {"Decorative Flowers", "Trees", "Flowers"}
# decor sets that are only sold during a limited-time event
EVENT_SETS = {"Winter Decor": "Winterlights", "Spring Fever Decor": "Spring Fever"}


def tab_of(it):
    cat = it.get("category") or ""
    subs = {s[0] for s in it.get("subcategories") or [] if s}
    if it.get("group") in GROWABLE_GROUPS:
        return "Growables"
    if cat in ("Decor", "Customization", "Landscaping"):
        for names, tab in SUB_TAB:
            if subs & names:
                return tab
    return CAT_TAB.get(cat)


def event_of(it):
    for s in it.get("subcategories") or []:
        if len(s) > 1 and s[0] == "Decor Set" and s[1] in EVENT_SETS:
            return EVENT_SETS[s[1]]
    if re.search(r"\b(1st|2nd|3rd|\d+th) Anniversary\b", it["name"]):
        return "Anniversary"
    return ""


def main(src):
    data = json.loads(Path(src).read_text(encoding="utf-8"))
    items = data.values() if isinstance(data, dict) else data
    out, skipped = [], 0
    for it in items:
        name = (it.get("name") or "").strip()
        if not name or it.get("category") in SKIP_CATS or name.endswith(" Landscape") or "(Ranching)" in name:
            skipped += 1
            continue
        tab = tab_of(it)
        if not tab:
            skipped += 1
            continue
        e = {"name": name, "cat": tab}
        if it.get("description"):
            e["desc"] = it["description"].strip()
        if it.get("image"):
            e["img"] = it["image"]
        ev = event_of(it)
        if ev:
            e["event"] = ev
        out.append(e)
    out.sort(key=lambda e: e["name"].lower())
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    by = {}
    for e in out:
        by[e["cat"]] = by.get(e["cat"], 0) + 1
    print(len(out), "items kept,", skipped, "left out:", by)


if __name__ == "__main__":
    main(sys.argv[1])
