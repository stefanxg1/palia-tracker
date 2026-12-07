"""Details card data for every villager gift: gifts.json (where, how to get, bait, time) and new map spots in maplinks.json.
usage: python build_gifts.py <work dir> <repo dir>
  work dir: gifts_wikitext.json is cached there (delete it to fetch again); needs en.json (cdn.th.gl/palia/dicts/en.json)
            and the th.gl node files *.raw in <work dir>/nodes (see thgl_nodes.py)
Items already in ingredients.json (hand-written) and maplinks.json are left as they are."""
import json, os, re, sys, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from thgl_nodes import D, walk
from wiki import cap, clean, fetch, how, infobox, made_from, where

W, R = sys.argv[1], sys.argv[2]
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower().replace("'", "")).strip("-")
vil = json.load(open(R + "/villagers.json", encoding="utf-8"))
week = json.load(open(R + "/weekly.json", encoding="utf-8"))
ings = json.load(open(R + "/ingredients.json", encoding="utf-8"))
maplinks = json.load(open(R + "/maplinks.json", encoding="utf-8"))
cats = vil.get("cats", {})

names = set(cats)
for v in vil["villagers"]:
    names |= {l["name"] for l in v["loves"]}
for lst in week["wants"].values():
    names |= {g["name"] for g in lst}
names.discard("Any Shiny Pebble")
todo = sorted(n for n in names if slug(n) not in ings)

# --- wiki pages (wikitext), cached in the work dir ---
wt = fetch(todo, W + "/gifts_wikitext.json")

TYPE = {"Crops": "Crop", "Food": "Food", "Fish": "Fish", "Bugs": "Bug", "Gatherables": "Gatherable", "Meat": "Meat", "Materials": "Material",
        "Equipment": "Equipment", "Other": "Other"}

def when(s):
    s = clean(s)
    if not s or s.lower() in ("all", "any", "any time", "anytime", "all day"): return "Any Time"
    return ", ".join(cap(x.strip()) for x in re.split(r"[,/;]| and ", s) if x.strip())

out = {}
for n in todo:
    t = wt.get(n, "")
    kind, f = infobox(t)
    g = {"name": n, "type": TYPE.get(cats.get(n), "") or {"Fish": "Fish", "Bug": "Bug"}.get(kind, "")}
    r = clean(f.get("rarity", ""))
    if r: g["rarity"] = cap(r.lower())
    loc, env = clean(f.get("location", "")), clean(f.get("environment", ""))
    if kind in ("Fish", "Bug"):
        if loc or env: g["location"] = " – ".join(x for x in (loc, env) if x)
        g["time"] = when(f.get("time", ""))
        if kind == "Fish": b = clean(f.get("bait", "")); g["bait"] = b if b and b.lower() not in ("none", "any") else "None"
    else:
        w = where(f)
        if w: g["location"] = w
        elif loc: g["location"] = loc
        mf = made_from(f)
        if mf: g["madeFrom"] = mf
    if g.get("location"): g["location"] = re.sub(r",(?=\S)", ", ", g["location"])
    h = how(t, f, name=n)
    if h: g["details"] = h
    out[slug(n)] = g
old = json.load(open(R + "/gifts.json", encoding="utf-8")) if os.path.exists(R + "/gifts.json") else {}
out = {**{k: v for k, v in old.items() if k not in out}, **out}  # gifts from earlier weeks stay
json.dump(dict(sorted(out.items())), open(R + "/gifts.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

# --- map spots from palia.th.gl node files ---
en = json.load(open(W + "/en.json", encoding="utf-8")) if os.path.exists(W + "/en.json") else {}  # no en.json: no new map spots
nodes = {}
for fn in sorted(os.listdir(W + "/nodes")) if os.path.isdir(W + "/nodes") else []:  # no node files: no new map spots
    if not fn.endswith(".raw"): continue
    one = {}; walk(D(open(W + "/nodes/" + fn, "rb").read()).item(), one)
    mp = fn.split(".")[0]
    for k, v in one.items(): nodes.setdefault(k, {})[mp] = sum(v.values())
MAPS = {"VillageWorld": ("Kilima Village", "&center=-8000,1000&zoom=0"), "AdventureZoneWorld": ("Bahari Bay", "&center=-74000,111000&zoom=0"),
        "AZ2_Root": ("Elderwood", ""), "AZ3_Root": ("Royal Highlands", "")}
byname = {}
for tid in nodes:
    nm = en.get(tid)
    if isinstance(nm, str) and nm.startswith("@"): nm = en.get(nm)
    if isinstance(nm, str) and not nm.startswith("@"): byname.setdefault(nm, []).append(tid)
# meat comes from hunting creatures (first tier); "via" names the creature on the card
HUNT = {"Chapaa Meat": ("Hunting.Creature.Chapaa_T1", "Chapaa"), "Sernuk Meat": ("Hunting.Creature.Cearnuk_T1", "Sernuk"),
        "Muujin Meat": ("Hunting.Creature.TreeClimber_T1", "Muujin"), "Jaakcat Meat": ("Hunting.Creature.Rabbit_T1", "Jaakcat")}
added = 0
for n in sorted(names):
    k = slug(n)
    if k in maplinks: continue
    tids, via = (byname.get(n) or []), None
    if n in HUNT: tids, via = [HUNT[n][0]], HUNT[n][1]
    spots = []
    for tid in tids:
        for mp, c in sorted(nodes.get(tid, {}).items(), key=lambda x: -x[1]):
            if mp not in MAPS or not c: continue
            m, view = MAPS[mp]
            spots.append({"map": m, "type": tid, "count": c, "url": "https://palia.th.gl/maps/" + urllib.parse.quote(m) + "?types=" + urllib.parse.quote(tid) + view})
    if spots:
        maplinks[k] = {"db": None, "spots": spots, **({"via": via} if via else {})}; added += 1
json.dump(maplinks, open(R + "/maplinks.json", "w", encoding="utf-8"), separators=(",", ":"))
print("gifts", len(out), "no wiki page", sum(1 for n in todo if not wt.get(n)), "no details", sum(1 for g in out.values() if "details" not in g), "map links added", added)
