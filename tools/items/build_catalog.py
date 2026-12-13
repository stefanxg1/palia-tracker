"""Build catalog.json: every item the app knows about, for the Items page.

    python tools/items/build_catalog.py [extra.json ...]

Sources, in order (the first one to name an item wins; later ones only fill gaps):
  items.json        bundle items, artifacts, relics
  ingredients.json  relic ingredients (hand-written)
  gifts.json        villager gifts
  villagers.json    names in the villagers' liked-gift lists
  tools/items/extra_items.json  items added by hand before the wiki has pages for them (always read)
  extra files       optional lists of {"name", "cat", "where", "event", ...} added by hand or from the wiki

Each entry gets a storage tab ("cat", the same tabs as the in-game storage chest),
a short "where" line and, for items you can only get during a limited-time event, "event".
tools/items/wiki_details.json  rarity, "where" and recipe of each item, from its wiki page (fills gaps only);
                  its "how to get" text goes to details.json for items the app has no text for.
"Where it's used" is worked out by the page itself from bundles, relics, recipes and villagers.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Storage chest tabs (General Storage, after patch 0.206). "Quest Items" only show under All in game.
TABS = ["Bugs", "Cooking", "Crops", "Decor", "Equipment", "Fish", "Gatherables", "Growables", "Knickknacks",
        "Lights", "Materials", "Plushes", "Sittables", "Surfaces", "Tints", "Treats", "Quest Items", "Other"]

TYPE_TAB = {
    "fish": "Fish", "bug": "Bugs", "crop": "Crops", "seed": "Crops", "food": "Cooking", "food recipe": "Cooking",
    "meat": "Cooking", "material": "Materials", "equipment": "Equipment", "gatherable": "Gatherables",
    # wiki item categories: relics are Equipment, medallions Quest Items; artifacts can be placed, so they sit with Decor
    "relic": "Equipment", "artifact": "Decor", "medallion": "Quest Items", "currency": "Other",
}
VILLAGER_TAB = {"Crops": "Crops", "Food": "Cooking", "Fish": "Fish", "Bugs": "Bugs", "Gatherables": "Gatherables",
                "Meat": "Cooking", "Materials": "Materials", "Equipment": "Equipment"}
# by name, where the type alone is wrong
NAME_TAB = {
    "Palium Bar": "Materials", "Box of Chocolates": "Cooking", "Heartdrop Lily": "Growables",
    "Pulsating \"Triangle\"": "Quest Items", "Zeki's Flyer": "Quest Items",
    "Drossweed": "Gatherables", "Knapweed": "Gatherables", "Piksiiweed": "Gatherables",
    "Ship Fragments": "Gatherables", "Wagon Wheel": "Gatherables", "Waterlogged Boot": "Gatherables",
    "Honey": "Cooking",
}
# planted on the housing plot: trees, bushes, garden flowers
GROWABLE = re.compile(r"^(Sapling|Young|Mature|Adult) .+ Tree$|Bush$|^Cypress Tree$|^Giant Mushroom$|^Elderwood (Cosmo|Fern|Lilac)$|^Fern$|^Golden Fern$| Flower$")
# foraged out in the world even though the name ends in "Flower"
NOT_GROWABLE = {"Datura Flower"}

# Limited-time seasonal events. Recurring world events (Flower Bloom, Maji Market, Piksii Blossom Bounce...) don't count.
SEASONAL = ["Luna New Year", "Winterlights", "Love Blooms", "Spring Fever", "Summer Solstice", "Fall's Faire",
            "Day of Gratitude", "Winter's Wonder", "Winter's Echo", "Harvest Festival", "Anniversary"]


WIKI_IMG = "https://palia.wiki.gg/images/"


def slug(n):
    n = str(n or "").lower()
    n = re.sub(r"['’]", "", n)
    return re.sub(r"[^a-z0-9]+", "-", n).strip("-")


def event_of(text, where):
    """Name of the seasonal event an item is limited to, or ''.
    Only when every listed source is that event (the item can't be found any other way)."""
    for ev in SEASONAL:
        alias = ev.replace("Luna", "Lunar") if ev.startswith("Luna") else ev
        if ev.lower() not in text.lower() and alias.lower() not in text.lower():
            continue
        parts = [p.strip() for p in re.split(r",", where or "") if p.strip()]
        eventy = re.compile(r"Maji Market Fireworks|Winterlights|Stamp Card|Luna New Year|Lucky|Sandy Paws|Store$|Quest$|" + re.escape(ev), re.I)
        if parts and all(eventy.search(p) for p in parts):
            return ev
        # dishes whose recipe is only sold during the event
        if re.search(r"recipe can be purchased[^.]*during the " + re.escape(ev), text, re.I):
            return ev
    return ""


def short_where(it):
    loc = (it.get("location") or "").strip()
    if it.get("page") == "artifacts":
        return (it.get("region") or "Elderwood") + " – Rummage Piles"
    if loc and loc.lower() not in ("not specified", "-", "—"):
        return loc
    return it.get("region") or ""


def main(extras):
    items = json.loads((ROOT / "items.json").read_text(encoding="utf-8"))
    ings = json.loads((ROOT / "ingredients.json").read_text(encoding="utf-8"))
    gifts = json.loads((ROOT / "gifts.json").read_text(encoding="utf-8"))
    vil = json.loads((ROOT / "villagers.json").read_text(encoding="utf-8"))
    icons = set(json.loads((ROOT / "icons" / "index.json").read_text(encoding="utf-8")))

    out = {}

    def tab_for(name, typ, fallback=""):
        if name in NAME_TAB:
            return NAME_TAB[name]
        if name not in NOT_GROWABLE and GROWABLE.search(name):
            return "Growables"
        if re.search(r"Fertilizer$", name):
            return "Crops"
        return TYPE_TAB.get(str(typ or "").lower()) or fallback or "Other"

    def add(key, entry):
        k = slug(entry["name"])
        if k in out:
            for f, v in entry.items():  # fill gaps only
                if v and not out[k].get(f):
                    out[k][f] = v
            return
        out[k] = entry

    for it in items:
        if it.get("page") == "villagers":
            continue
        typ = "Artifact" if it.get("page") == "artifacts" else it.get("type")
        text = " ".join([it.get("details") or "", it.get("location") or ""])
        add(it["id"], {"name": it["name"], "cat": tab_for(it["name"], typ), "type": typ or "", "rarity": it.get("rarity", "Rare" if it.get("page") == "artifacts" else ""),
                       "where": short_where(it), "event": event_of(text, short_where(it)), "open": "item:" + it["id"]})
    for src, label in ((ings, "ing"), (gifts, "ing")):
        for g in src.values():
            if not g or not g.get("name"):
                continue
            text = " ".join([g.get("details") or "", g.get("location") or ""])
            add(slug(g["name"]), {"name": g["name"], "cat": tab_for(g["name"], g.get("type")), "type": g.get("type") or "", "rarity": g.get("rarity", ""),
                                  "where": short_where(g), "event": event_of(text, g.get("location")), "open": "ing:" + g["name"]})
    for name, cat in (vil.get("cats") or {}).items():
        add(slug(name), {"name": name, "cat": tab_for(name, "", VILLAGER_TAB.get(cat, "Other")), "type": "", "rarity": "", "where": "", "event": "", "open": "ing:" + name})

    # every other item from the Palia wiki (tools/items/wiki_items.json, made by import_wiki.py).
    # Its storage tab is the wiki's, so it also corrects the tab worked out above for items the app already had.
    wiki = ROOT / "tools" / "items" / "wiki_items.json"
    if wiki.exists():
        for w in json.loads(wiki.read_text(encoding="utf-8")):
            k = slug(w["name"])
            if k in out:
                out[k]["cat"] = w["cat"]
                for f in ("desc", "img", "event"):
                    if w.get(f) and not out[k].get(f):
                        out[k][f] = w[f]
            else:
                out[k] = {"name": w["name"], "cat": w["cat"], "type": "", "rarity": "", "where": "", "event": w.get("event", ""),
                          "desc": w.get("desc", ""), "img": w.get("img", ""), "open": "ing:" + w["name"]}

    # rarity, "where" and recipes from each item's wiki page (tools/items/wiki_details.py); the app's own data wins.
    # "How to get" text goes to details.json, which the page loads when a card opens, for items the app has no text for.
    details = {}
    have_text = {slug(i["name"]) for i in items if i.get("details") or i.get("page") == "artifacts"} |                 {k for src in (ings, gifts) for k, g in src.items() if g and g.get("details")}
    wd = ROOT / "tools" / "items" / "wiki_details.json"
    if wd.exists():
        for k, w in json.loads(wd.read_text(encoding="utf-8")).items():
            if k not in out:
                continue
            e = out[k]
            for f in ("rarity", "where"):
                if w.get(f) and not e.get(f):
                    e[f] = w[f]
            if w.get("madeFrom") and not e.get("madeFrom"):
                e["madeFrom"] = w["madeFrom"]
            if w.get("details") and k not in have_text:
                details[k] = w["details"]

    for path in [ROOT / "tools/items/extra_items.json"] + list(extras):
        if not Path(path).exists():
            continue
        for e in json.loads(Path(path).read_text(encoding="utf-8")):
            e.setdefault("open", "ing:" + e["name"])
            if e.get("cat") not in TABS:
                e["cat"] = tab_for(e["name"], e.get("type"), e.get("cat") or "")
            add(slug(e["name"]), {k: e.get(k, "") for k in ("name", "cat", "type", "rarity", "where", "details", "desc", "event", "open", "img", "madeFrom")})

    # pictures: icons/<slug>.png when the app has it; "img" (a full URL) otherwise
    for k, e in out.items():
        ik = re.sub(r"^any-", "", k)
        e["icon"] = ik if ik in icons else ""
        if e["icon"]:
            e.pop("img", None)
        elif e.get("img", "").startswith(WIKI_IMG):  # the page adds the wiki address back
            e["img"] = e["img"][len(WIKI_IMG):]
        for f in [f for f, v in e.items() if v == ""]:
            del e[f]

    (ROOT / "details.json").write_text(json.dumps(dict(sorted(details.items())), ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    rows = sorted(out.values(), key=lambda e: e["name"].lower())
    (ROOT / "catalog.json").write_text(json.dumps({"tabs": TABS, "items": rows}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    by = {}
    for e in rows:
        by[e["cat"]] = by.get(e["cat"], 0) + 1
    print(len(rows), "items;", ", ".join(f"{t} {by[t]}" for t in TABS if t in by))
    print("event items:", sum(1 for e in rows if e.get("event")))
    print("no picture:", sum(1 for e in rows if not e.get("icon") and not e.get("img")))
    print("no where:", sum(1 for e in rows if not e.get("where")), "· no rarity:", sum(1 for e in rows if not e.get("rarity")),
          "· recipes:", sum(1 for e in rows if e.get("madeFrom")), "· how-to-get texts in details.json:", len(details))


if __name__ == "__main__":
    main(sys.argv[1:])
