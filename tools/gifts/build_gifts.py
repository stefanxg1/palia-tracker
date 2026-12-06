"""Details card data for every villager gift: gifts.json (where, how to get, bait, time) and new map spots in maplinks.json.
usage: python build_gifts.py <work dir> <repo dir>
  work dir: gifts_wikitext.json is cached there (delete it to fetch again); needs en.json (cdn.th.gl/palia/dicts/en.json)
            and the th.gl node files *.raw in <work dir>/nodes (see thgl_nodes.py)
Items already in ingredients.json (hand-written) and maplinks.json are left as they are."""
import json, os, re, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from thgl_nodes import D, walk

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

# --- wiki pages (wikitext), 50 titles per request ---
cache = W + "/gifts_wikitext.json"
wt = json.load(open(cache, encoding="utf-8")) if os.path.exists(cache) else {}
need = [n for n in todo if n not in wt]
for i in range(0, len(need), 50):
    batch = need[i:i + 50]
    u = "https://palia.wiki.gg/api.php?action=query&prop=revisions&rvprop=content&rvslots=main&redirects=1&format=json&titles=" + urllib.parse.quote("|".join(batch))
    d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "palia-tracker-script/1.0"}), timeout=60))["query"]
    back = {}
    for x in d.get("normalized", []) + d.get("redirects", []):
        back[x["to"]] = back.get(x["from"], x["from"])
    for p in d["pages"].values():
        title = back.get(p["title"], p["title"])
        if "revisions" in p: wt[title] = p["revisions"][0]["slots"]["main"]["*"]
        else: wt.setdefault(title, "")
    time.sleep(0.4)
json.dump(wt, open(cache, "w", encoding="utf-8"), ensure_ascii=False)

def infobox(t):
    m = re.search(r"\{\{\s*(\w+)\s*Infobox", t)
    if not m: return "", {}
    i, d, j = m.start(), 0, m.start()
    while j < len(t):
        if t.startswith("{{", j): d += 1; j += 2; continue
        if t.startswith("}}", j):
            d -= 1; j += 2
            if d == 0: break
            continue
        j += 1
    body, parts, cur, d, k = t[i + 2:j - 2], [], "", 0, 0
    while k < len(body):
        if body.startswith("{{", k) or body.startswith("[[", k): d += 1; cur += body[k:k + 2]; k += 2; continue
        if body.startswith("}}", k) or body.startswith("]]", k): d -= 1; cur += body[k:k + 2]; k += 2; continue
        if body[k] == "|" and d == 0: parts.append(cur); cur = ""; k += 1; continue
        cur += body[k]; k += 1
    parts.append(cur)
    f = {}
    for p in parts[1:]:
        if "=" in p: a, b = p.split("=", 1); f[a.strip()] = b.strip()
    return m.group(1), f

def itemlist(s):
    return ", ".join(x.split("=")[0].strip() + ((" ×" + x.split("=")[1].strip()) if "=" in x else "") for x in s.split("|") if x.strip())

def clean(s):
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"</?translate>|<!--T:\d+-->", "", s)
    s = re.sub(r"<tvar[^>]*>(.*?)</tvar>", r"\1", s, flags=re.S)
    s = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", s, flags=re.S)
    s = re.sub(r"\{\{cost\|([\d,.]+)\|([^{}|]+)\}\}", r"\1 \2", s, flags=re.I)
    s = re.sub(r"\{\{cost\|([\d,.]+)\}\}", r"\1 Gold", s, flags=re.I)
    s = re.sub(r"\{\{skill\|([^{}|]+)\|(\d+)\}\}", r"\1 level \2", s, flags=re.I)
    for _ in range(5):
        s = re.sub(r"\{\{ItemList\|([^{}]*)\}\}", lambda m: itemlist(m.group(1)), s)
        s = re.sub(r"\{\{Palia\}\}", "Palia", s)
        s = re.sub(r"\{\{(?:Item|LL|L|Link|Skill|Npc|NPC|Location|Icon|i|Currency|cur)\|([^{}|]*)(?:\|[^{}]*)?\}\}", r"\1", s, flags=re.I)
        s = re.sub(r"\{\{(?:rarity/text|#var|#translation)[^{}]*\}\}", "", s)
        s = re.sub(r"\{\{[^{}|]*\|([^{}|]*)\}\}", r"\1", s)
        s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    s = re.sub(r"\[\[(?:File|Image|Category):[^\]]*\]\]", "", s)
    s = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", s)
    s = s.replace("'''", "").replace("''", "")
    s = re.sub(r"<br\s*/?>", "; ", s); s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("{{", "").replace("}}", "")  # leftovers of templates split across lines
    return re.sub(r"\s+", " ", s).strip()

def how(t, fields):
    m = re.search(r"==\s*(?:\{\{Heading\|)?\s*(?:How to Obtain|Obtained From|Obtaining)\s*(?:\}\})?\s*==(.*?)(?=\n==[^=]|\Z)", t, re.S | re.I)
    if not m: return ""
    sec = re.sub(r"(?m)^=+.*=+\s*$", "\n", m.group(1))  # sub-headings
    sec = re.sub(r"\{\{#var:Infobox_(\w+)\}\}", lambda x: fields.get(x.group(1), ""), sec)
    paras = [clean(p) for p in re.split(r"\n\s*\n", sec)]
    paras = [re.sub(r"[^.]*\bis not known to be rewarded by any means\.\s*", "", p).replace(" for .", ".").replace(" at a .", ".").strip() for p in paras]
    paras = [re.sub(r"\S+\s*=\s*[^.]*$", "", p).strip() for p in paras]  # leftover template fields ("start_ingredients = Rice ×2")
    paras = [p for p in paras if p and not p.startswith("=") and len(p) > 25 and "|" not in p and not p.startswith("{")]
    txt = " ".join(paras[:2])
    if len(txt) > 420:  # keep it to a few sentences
        cut = txt[:420].rfind(". ")
        txt = txt[:cut + 1] if cut > 120 else txt[:417].rstrip() + "…"
    return txt

TYPE = {"Crops": "Crop", "Food": "Food", "Fish": "Fish", "Bugs": "Bug", "Gatherables": "Gatherable", "Meat": "Meat", "Materials": "Material",
        "Equipment": "Equipment", "Other": "Other"}
cap = lambda s: " ".join(w[:1].upper() + w[1:] for w in s.split())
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
        # obtain: {{costlist|Fabric Loom = 5 min|Skill = Cooking|General Store = 30}} -> where it comes from
        where = []
        for a, b in re.findall(r"([^|=\n{}]+?)\s*=\s*([^|\n{}]+)", f.get("obtain", "")):
            a, b = clean(a), clean(b)
            if not a or a.lower() in ("gold", "renown", "quantity", "amount", "time", "other"): continue
            if a.lower() == "skill": where.append(b)
            elif re.search(r"\b(sec|min|hour|day)s?\b", b): where.append("Crafted – " + a)
            else: where.append(a)
        crafter = clean(f.get("crafter", ""))
        if crafter and ("Cooking" in where or not where):
            where = [("Cooked – " if "Cooking" in where else "Crafted – ") + crafter] + [w for w in where if w != "Cooking"]
        where = list(dict.fromkeys(w for w in where if w and len(w) < 60))
        if where: g["location"] = ", ".join(where[:3])
        elif loc: g["location"] = loc
        ing = clean(f.get("ingredients", ""))
        mf = [{"name": a.strip(), "qty": int(b)} for a, b in re.findall(r"([^,×]+?)\s*×\s*(\d+)", ing)]
        if mf: g["madeFrom"] = mf
    if g.get("location"): g["location"] = re.sub(r",(?=\S)", ", ", g["location"])
    h = how(t, f)
    if h: g["details"] = h
    out[slug(n)] = g
json.dump(out, open(R + "/gifts.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

# --- map spots from palia.th.gl node files ---
en = json.load(open(W + "/en.json", encoding="utf-8"))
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
