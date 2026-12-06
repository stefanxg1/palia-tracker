"""Build villagers.json (static gift data) and weekly.json (this week's wants) and download missing icons.
usage: python build.py <scratch vill dir> <repo dir>"""
import json, re, sys, os, time, html as H, urllib.request, urllib.parse
D, R = sys.argv[1], sys.argv[2]
UA = {"User-Agent": "palia-tracker-script/1.0"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()
def slug(s): return re.sub(r"^-|-$", "", re.sub(r"[^a-z0-9]+", "-", re.sub(r"['’\"]", "", s.lower())))

raw = json.load(open(D + "/weekly_raw.json", encoding="utf-8"))
wd, wdict = raw["data"], raw["dict"]
en = json.load(open(D + "/en.json", encoding="utf-8"))
names = {**en, **wdict}
wiki = json.load(open(D + "/wiki_html.json", encoding="utf-8"))

VILL = {  # th.gl key: (name, loved gifts [name or (name, note)])
 "theinnkeeper": ("Ashura", ["Onyx", "Sunstone"]),
 "deliveryboy": ("Auni", ["Zeki's Flyer", "Citrine", "Sunstone"]),
 "thefarmer": ("Badruu", ["Sapphire", "Sunstone"]),
 "thelibrarian": ("Caleri", ["Aquamarine", "Sunstone"]),
 "thehealer": ("Chayne", ["Quartz", "Sunstone"]),
 "therancher": ("Delaila", ["Garnet", "Sunstone"]),
 "fisherman": ("Einar", ["Sunstone", ("Any Shiny Pebble", "All 10 kinds"), ("Heartdrop Lily", "Friendship Level 3")]),
 "thecurator": ("Elouisa", ["Zeki's Flyer", "Aquamarine", "Sunstone"]),
 "themagistrate": ("Eshe", ["Ruby", "Sunstone"]),
 "thehunter": ("Hassian", ["Emerald", "Sunstone", ("Heartdrop Lily", "Friendship Level 3")]),
 "thenanny": ("Hekla", ["Elderwood Orchid", "Elderflower", "Staircase Mushroom", "Soon Tofu", "Veggie Chili", "Pumpkin Pie", "Flame-Horned Rockhopper", "Cave Piksii", "Palian Betta", "Sunstone"]),
 "theminer": ("Hodari", ["Heartdrop Lily", "Box of Chocolates", "Garnet", "Sunstone"]),
 "thetailor": ("Jel", ["Heartdrop Lily", "Sapphire", "Sunstone"]),
 "thearcheologist": ("Jina", ["Emerald", "Sunstone", ("Heartdrop Lily", "Friendship Level 3")]),
 "themayor": ("Kenli", ['Pulsating "Triangle"', "Jasper", "Sunstone"]),
 "themayorsdaughter": ("Kenyatta", ["Zeki's Flyer", "Amethyst", "Sunstone", ("Heartdrop Lily", "Friendship Level 3")]),
 "thefarmboy": ("Nai'o", ["Jasper", "Sunstone", ("Heartdrop Lily", "Friendship Level 3")]),
 "thedemolitionist": ("Najuma", ["Zeki's Flyer", "Quartz", "Sunstone"]),
 "thecook": ("Reth", ["Citrine", "Sunstone", ("Heartdrop Lily", "Friendship Level 3"), ("Box of Chocolates", "Friendship Level 3")]),
 "theblacksmith": ("Sifuu", ["Garnet", "Sunstone"]),
 "thewatcher": ("Subira", ["Onyx", "Sunstone", ("Heartdrop Lily", "Friendship Level 4"), ("Box of Chocolates", "Friendship Level 4")]),
 "thealchemist": ("Tamala", ["Amethyst", "Sunstone", ("Heartdrop Lily", "Friendship Level 3")]),
 "theplumehound": ("Tau", ["Carrot", "Sunstone"]),
 "theranger": ("Taylin", ["Onyx", "Sunstone"]),
 "thegardener": ("The Gardener", ["Sunstone"]),
 "thecarpenter": ("Tish", ["Quartz", "Sunstone", ("Heartdrop Lily", "Friendship Level 3")]),
 "thelostboy": ("Ulfe", ["Sunstone"]),
 "thesalesman": ("Zeki", ["Citrine", "Sunstone"]),
}

def strip(h): return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", h))).strip()
def likes_of(name):
    h = wiki[name]
    i = h.find('class="template-likesnpc"')
    if i < 0: return "", {}
    h = re.sub(r"<style.*?</style>", "", h[i:], flags=re.S)
    h = h[:h.find("</section>")]
    out, summary = {}, ""
    for m in re.finditer(r'<article[^>]*id="([A-Za-z]+)-\d+"[^>]*>(.*?)</article>', h, re.S):
        cat, body = m.group(1), m.group(2)
        if cat == "Summary":
            summary = re.sub(r"\(\s+", "(", re.sub(r"\s+([,.;:)])", r"\1", strip(body)))
        else:
            titles = re.findall(r'<a href="/wiki/[^"]*" title="([^"]+)"', body)
            seen = []
            for t in titles:
                t = H.unescape(t)
                if t not in seen: seen.append(t)
            out[cat] = seen
    return summary, out

# "easiest" daily gifts: the first 3 of a villager's liked items in this order (common, plentiful, no special time or bait)
EASY = ["Carrot", "Potato", "Tomato", "Wild Garlic", "Sweet Leaf", "Spice Sprouts", "Wild Green Onion", "Copper Ore", "Stone Brick", "Sapwood Plank",
        "Bahari Bream", "Stickleback", "Common Blue Butterfly", "Garden Millipede", "Garden Snail", "Shell", "Crystal Lake Lotus", "Briar Daisy",
        "Mountain Morel", "Wheat", "Onion", "Rice", "Apple", "Blueberries", "Wild Ginger", "Coral", "Fern", "Iron Ore", "Fabric", "Chapaa Meat",
        "Sernuk Meat", "Leather", "Fur", "Yellow Perch", "Kilima Catfish", "Mudminnow", "Sardine", "Fathead Minnow", "Crucian Carp", "Silvery Minnow",
        "Rosy Bitterling", "Orange Bluegill", "Chub", "Striped Dace", "Rainbow Trout", "Largemouth Bass", "Smallmouth Bass", "Painted Perch",
        "Common Field Cricket", "Garden Leafhopper", "Spotted Stinkbug", "Common Bark Cicada", "Garden Ladybug", "Bahari Crab", "Garden Mantis",
        "Napa Cabbage", "Bok Choy", "Cotton", "Corn", "Spicy Pepper", "Heat Root", "Dari Cloves", "Unopened Oyster", "Acorn", "Pinecone", "Samara",
        "Juniper Seed", "Silver Ore", "Copper Bar", "Ceramic", "Glass Bulb", "Sernuk Hide", "Grilled Fish", "Grilled Meat", "Grilled Mushroom",
        "Apple Jam", "Blueberry Jam", "Pickled Carrots", "Pickled Potatoes", "Pickled Tomatoes", "Pickled Onions", "Makeshift Arrow", "Standard Arrow",
        "Standard Smoke Bomb", "Carrot Seed", "Potato Seed", "Tomato Plant Seed", "Wheat Seed", "Onion Seed", "Waterlogged Boot", "Knapweed"]
RANK = {n: i for i, n in enumerate(EASY)}

# the wiki's tabs, renamed and in the order the page shows them; an item listed under two tabs keeps only the first
# (jams are both Consumables and Products -> Food; tree seeds are both Gardening and Gatherables -> Gatherables)
CATS = [("Gardening", "Crops"), ("Consumables", "Food"), ("Fish", "Fish"), ("Bugs", "Bugs"), ("Gatherables", "Gatherables"),
        ("Products", "Meat"), ("Materials", "Materials"), ("Equipment", "Equipment"), ("Other", "Other")]
TREE_SEEDS = {"Acorn", "Flow Acorn", "Pinecone", "Flow Pinecone", "Samara", "Flow Samara", "Juniper Seed", "Flow Juniper Seed", "Ancient Wood Seed", "Lantern Ash Seed"}
ease = lambda n: (RANK.get(n, len(RANK)), n)
def tidy(likes):
    out, seen = {}, set()
    for wiki_cat, cat in CATS:
        lst = [n for n in likes.get(wiki_cat, []) if n not in seen and not (cat == "Crops" and n in TREE_SEEDS)]
        seen.update(lst)
        if lst: out[cat] = sorted(lst, key=ease)
    for wiki_cat, lst in likes.items():  # a tab we don't know yet: keep it, minus repeats
        if wiki_cat not in dict(CATS):
            lst = [n for n in lst if n not in seen]; seen.update(lst)
            if lst: out[wiki_cat] = sorted(lst, key=ease)
    return out

villagers, needed = [], {}
for key, (name, loves) in VILL.items():
    summary, likes = likes_of(name)
    likes = tidy(likes)
    lv = [{"name": l} if isinstance(l, str) else {"name": l[0], "note": l[1]} for l in loves]
    for l in lv:
        needed[l["name"]] = None
        if l["name"] == "Any Shiny Pebble": l["icon"] = "small-shiny-pebble"
    pool = {n for lst in likes.values() for n in lst} | {l["name"] for l in lv}
    easy = sorted((n for n in pool if n in RANK), key=RANK.get)[:3]
    if len(easy) < 3: easy += [l["name"] for l in lv if l["name"] not in easy][:3 - len(easy)]
    loved = {l["name"] for l in lv}
    easy = [{"name": n, **({"love": True} if n in loved else {})} for n in easy]
    for e in easy: needed.setdefault(e["name"], None)
    villagers.append({"id": "villager-" + slug(name), "key": key, "name": name, "pic": "villagers/" + slug(name) + ".png",
                      "loves": lv, "easy": easy, "summary": summary, "likes": likes})
villagers.sort(key=lambda v: v["name"])

# this week's wants
wants = {}
for key, lst in wd["weeklyWants"].items():
    nm = VILL[key][0]
    wants[nm] = []
    for w in lst:
        n = names.get(w["objectId"]) or w["objectId"]
        wants[nm].append({"name": n, "love": w["rewardLevel"] == "Love"})
        needed.setdefault(n, w["objectId"])
week = {"start": wd["timestamp"] // 1000 * 1000, "end": wd["timestamp"] // 1000 * 1000 + 7 * 86400000, "wants": wants}

# icons: reuse icons/<slug>.png, else wiki 128px thumb into icons/, else th.gl webp into icons/<slug>.webp
have = set(json.load(open(R + "/icons/index.json", encoding="utf-8")))
# pictures already in icons/pack.json (one file holding many gift pictures) count as present too
try: have |= set(json.load(open(R + "/icons/pack.json", encoding="utf-8")))
except OSError: pass
rev = {}
for k, v in names.items():
    if k.startswith("DA_ItemType"): rev.setdefault(v, k)
ICON_NAME = {"Any Shiny Pebble": "Small Shiny Pebble"}
extra, fails = {}, []
os.makedirs(R + "/villagers", exist_ok=True)
for n, oid in needed.items():
    s = slug(ICON_NAME.get(n, n))
    if s in have: continue
    f = ICON_NAME.get(n, n).replace(" ", "_")
    try:
        b = get("https://palia.wiki.gg/images/thumb/" + urllib.parse.quote(f) + ".png/128px-" + urllib.parse.quote(f) + ".png")
        open(R + "/icons/" + s + ".png", "wb").write(b); have.add(s); time.sleep(0.15); continue
    except Exception: pass
    oid = oid or rev.get(ICON_NAME.get(n, n))
    if oid:
        try:
            b = get("https://cdn.th.gl/palia/icons/" + oid.lower() + ".webp")
            open(R + "/icons/" + s + ".webp", "wb").write(b); extra[s] = "icons/" + s + ".webp"; continue
        except Exception: pass
    fails.append(n)
for v in villagers:
    p = R + "/" + v["pic"]
    if not os.path.exists(p):
        f = urllib.parse.quote(v["name"].replace(" ", "_") + "_Profile.png")
        open(p, "wb").write(get("https://palia.wiki.gg/images/thumb/" + f + "/128px-" + f)); time.sleep(0.1)
json.dump(sorted(have), open(R + "/icons/index.json", "w", encoding="utf-8"), ensure_ascii=False)
# item -> category, for the page's filters (weekly wants included)
cats = {}
for v in villagers:
    for c, lst in v["likes"].items():
        for n in lst: cats.setdefault(n, c)
# wants nobody lists as a like (newer items): the tracker's ingredients.json type, else this list
EXTRA_CATS = {"Anch' 'n Grits": "Food", "Dawnspur Tea": "Food", "Jaakcat Meat": "Meat", "Glass Pane": "Materials", "Heartwood": "Materials"}
TYPE_CAT = {"Fish": "Fish", "Bug": "Bugs", "Material": "Materials", "Gatherable": "Gatherables", "Crop": "Crops", "Food": "Food", "Meat": "Meat"}
try: ing = {g["name"]: g.get("type") for g in json.load(open(R + "/ingredients.json", encoding="utf-8")).values()}
except OSError: ing = {}
for lst in week["wants"].values():
    for g in lst:
        n = g["name"]
        if n not in cats:
            c = EXTRA_CATS.get(n) or TYPE_CAT.get(ing.get(n))
            if c: cats[n] = c
            else: print("no category for want:", n)
json.dump({"villagers": villagers, "icons": extra, "cats": cats, "catOrder": [c for _, c in CATS]}, open(R + "/villagers.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
json.dump(week, open(R + "/weekly.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("villagers", len(villagers), "wants", sum(len(x) for x in wants.values()), "webp icons", len(extra), "fails", fails)
