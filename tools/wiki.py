"""Reading Palia Wiki (palia.wiki.gg) item pages: fetch their wikitext and turn the infobox and the
How to Obtain section into plain text. Used by tools/gifts/build_gifts.py and tools/items/wiki_details.py.

The wiki's text is CC BY-SA 4.0 (Palia Wiki contributors)."""
import json
import os
import re
import time
import urllib.parse
import urllib.request

API = "https://palia.wiki.gg/api.php"
UA = {"User-Agent": "palia-tracker-script/1.0"}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower().replace("'", "").replace("’", "")).strip("-")


def fetch(titles, cache_path, log=True):
    """Wikitext of each title ("" when there is no page), 50 titles per request, cached in cache_path."""
    wt = json.load(open(cache_path, encoding="utf-8")) if os.path.exists(cache_path) else {}
    need = [n for n in dict.fromkeys(titles) if n not in wt]
    for i in range(0, len(need), 50):
        batch = need[i:i + 50]
        u = API + "?action=query&prop=revisions&rvprop=content&rvslots=main&redirects=1&format=json&titles=" + urllib.parse.quote("|".join(batch))
        for attempt in range(4):
            try:
                d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))["query"]
                break
            except Exception as e:  # the wiki sometimes says 429 or times out: wait and try again
                if attempt == 3:
                    raise
                time.sleep(5 * (attempt + 1))
        back = {}
        for x in d.get("normalized", []) + d.get("redirects", []):
            back[x["to"]] = back.get(x["from"], x["from"])
        for p in d["pages"].values():
            title = back.get(p["title"], p["title"])
            wt[title] = p["revisions"][0]["slots"]["main"]["*"] if "revisions" in p else ""
        for n in batch:
            wt.setdefault(n, "")
        if log:
            print(f"  wiki pages {min(i + 50, len(need))}/{len(need)}", flush=True)
        json.dump(wt, open(cache_path, "w", encoding="utf-8"), ensure_ascii=False)
        time.sleep(0.5)
    return wt


def infobox(t):
    """("Item", {field: wikitext}) for the page's first {{...Infobox}}."""
    m = re.search(r"\{\{\s*(\w+)\s*Infobox", t)
    if not m:
        return "", {}
    i, d, j = m.start(), 0, m.start()
    while j < len(t):
        if t.startswith("{{", j):
            d += 1; j += 2; continue
        if t.startswith("}}", j):
            d -= 1; j += 2
            if d == 0:
                break
            continue
        j += 1
    body, parts, cur, d, k = t[i + 2:j - 2], [], "", 0, 0
    while k < len(body):
        if body.startswith("{{", k) or body.startswith("[[", k):
            d += 1; cur += body[k:k + 2]; k += 2; continue
        if body.startswith("}}", k) or body.startswith("]]", k):
            d -= 1; cur += body[k:k + 2]; k += 2; continue
        if body[k] == "|" and d == 0:
            parts.append(cur); cur = ""; k += 1; continue
        cur += body[k]; k += 1
    parts.append(cur)
    f = {}
    for p in parts[1:]:
        if "=" in p:
            a, b = p.split("=", 1)
            f[a.strip()] = b.strip()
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
    s = re.sub(r"\{\{level\|(\d+)\}\}", r"level \1", s, flags=re.I)
    s = re.sub(r"\{\{item\|([^{}|]+)\|(\d+)\}\}", r"\1 ×\2", s, flags=re.I)
    for _ in range(5):
        s = re.sub(r"\{\{ItemList\|([^{}]*)\}\}", lambda m: itemlist(m.group(1)), s)
        s = re.sub(r"\{\{Palia\}\}", "Palia", s)
        s = re.sub(r"\{\{(?:Item|LL|L|Link|Skill|Npc|NPC|Location|Icon|i|Currency|cur|Quest|Bundle|Set)\|([^{}|]*)(?:\|[^{}]*)?\}\}", r"\1", s, flags=re.I)
        s = re.sub(r"\{\{(?:rarity/text|#var|#translation|SQ|spoiler)[^{}]*\}\}", "", s, flags=re.I)
        s = re.sub(r"\{\{[^{}|]*\|([^{}|]*)\}\}", r"\1", s)
        s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    s = re.sub(r"\[\[(?:File|Image|Category):[^\]]*\]\]", "", s)
    s = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", s)
    s = re.sub(r"\[https?://\S+ ([^\]]*)\]", r"\1", s)
    s = s.replace("'''", "").replace("''", "")
    s = re.sub(r"<br\s*/?>", "; ", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("{{", "").replace("}}", "")  # leftovers of templates split across lines
    return re.sub(r"\s+", " ", s).strip()


def _section(t, names):
    m = re.search(r"\n==\s*(?:\{\{Heading\|)?\s*(?:" + names + r")\s*(?:\}\})?\s*==(.*?)(?=\n==[^=]|\Z)", "\n" + t, re.S | re.I)
    return m.group(1) if m else ""


def _split_top(body):
    """Split template text on the "|" that are not inside other templates or links."""
    parts, cur, d, k = [], "", 0, 0
    while k < len(body):
        two = body[k:k + 2]
        if two in ("{{", "[["):
            d += 1; cur += two; k += 2; continue
        if two in ("}}", "]]"):
            d -= 1; cur += two; k += 2; continue
        if body[k] == "|" and d == 0:
            parts.append(cur); cur = ""; k += 1; continue
        cur += body[k]; k += 1
    parts.append(cur)
    return parts


def costvars(fields):
    """The values pages pull in with {{#var:cost_<source>}}: obtain = {{costlist|Quest = The Blues|Furniture Store = {{cost|5210}}}}."""
    out = {}
    for f in ("obtain", "recipeobtain"):
        for a, b in costlist(fields.get(f, "")):
            out.setdefault(a, clean(b))
    return out


def costlist(text):
    """(source, raw value) pairs of every {{costlist|Source = value|...}} in text, in order."""
    out = []
    for m in re.finditer(r"\{\{\s*costlist\s*\|", text, re.I):
        body, d, j = text[m.end():], 1, 0
        while j < len(body) and d:
            if body.startswith("{{", j): d += 1; j += 2; continue
            if body.startswith("}}", j): d -= 1; j += 2; continue
            j += 1
        for part in _split_top(body[:j - 2]):
            if "=" in part:
                a, b = part.split("=", 1)
                out.append((a.strip(), b.strip()))
    return out


def _paragraphs(sec, fields):
    """Plain-text paragraphs of a section. A bullet list becomes one line ("A; B; C"),
    joined to the sentence before it when that ends with a colon ("…the following Quests: A; B")."""
    cv = costvars(fields)
    sec = re.sub(r"\{\{#var:cost_([^{}]+?)\}\}", lambda x: cv.get(x.group(1).strip(), ""), sec)
    # the recipe's ingredients are shown on their own (Made From), so the list is left out here
    sec = re.sub(r"\{\{#var:Infobox_(\w+)\}\}", lambda x: "" if x.group(1) == "ingredients" else fields.get(x.group(1), ""), sec)
    sec = re.sub(r"\{\{\s*collapselist\s*\|\s*title\s*=[^\n]*\|\s*\n", "\n", sec, flags=re.I)  # list wrapper: keep the items
    sec = re.sub(r"(?m)^\s*(?:</?center>)?\s*\}\}\s*(?:</?center>)?\s*$", "", sec)
    sec = re.sub(r"(?m)^=+.*=+\s*$", "\n", sec)  # sub-headings
    sec = re.sub(r"(?s)\{\|.*?\|\}", "\n", sec)  # tables
    out, lst, head = [], [], [""]

    def flush():
        if lst:
            items = "; ".join(lst)
            if out and out[-1].endswith(":"):
                out[-1] = out[-1] + " " + items + "."
            else:
                out.append(items + ".")
            lst.clear()

    for block in re.split(r"\n\s*\n", sec):
        text = []
        for line in block.split("\n"):
            b = re.match(r"^\s*(\*+|#+)\s*(.*)$", line)
            if b:
                if text:
                    p = clean(" ".join(text)); text = []
                    if p and len(p) < 30 and (lst or (out and out[-1].endswith(":"))):
                        head[0] = p  # a label over the next list items ("Hodari level 3")
                    elif p:
                        flush(); out.append(p); head[0] = ""
                c = clean(b.group(2)).rstrip(".")
                if not c:
                    continue
                if len(b.group(1)) == 1:
                    lst.append(c + (" (" + head[0] + ")" if head[0] else ""))
                elif lst:  # a note under a list item
                    lst[-1] += " (" + c[:1].lower() + c[1:] + ")"
            else:
                text.append(line)
        p = clean(" ".join(text))
        if p:
            flush(); out.append(p)
        head[0] = ""
    flush()
    out = [re.sub(r"[^.]*\bis not known to be rewarded by any means\.\s*", "", p).replace(" for .", ".").replace(" at a .", ".").strip() for p in out]
    out = [re.sub(r"\S+\s*=\s*[^.]*$", "", p).strip() for p in out]  # leftover template fields ("start_ingredients = Rice ×2")
    out = [re.sub(r"\bthe The\b", "the", p) for p in out]
    # "…can be crafted using:" was followed by the ingredients, which are shown on their own
    out = [re.sub(r"\s+(?:using|with|from the following|requires)\s*:$", ".", p) for p in out]
    out = [re.sub(r":$", ".", p) if p.endswith(":") and len(out) > 1 else p for p in out]
    out = [p if re.search(r"[.!?:)…]$", p) else p + "." for p in out]
    return [p for p in out if p and not p.startswith("=") and len(p) > 20 and "|" not in p and not p.startswith("{")]


def _skip_templates(t):
    """The page after the templates it starts with ({{stub}}, the infoboxes)."""
    j = 0
    while True:
        while j < len(t) and t[j].isspace():
            j += 1
        if not t.startswith("{{", j):
            return t[j:]
        d = 0
        while j < len(t):
            if t.startswith("{{", j): d += 1; j += 2; continue
            if t.startswith("}}", j):
                d -= 1; j += 2
                if d == 0: break
                continue
            j += 1


def how(t, fields, limit=420, paras=2, name=""):
    """A few sentences from the How to Obtain section."""
    if name:
        t = t.replace("{{PAGENAME}}", name)
    ps = _paragraphs(_section(t, "How to Obtain|Obtained From|Obtaining|Obtain"), fields)
    if not ps:  # cooking ingredients describe it under Cooking; quest items in the opening lines
        ps = _paragraphs(_section(t, "Cooking"), fields)
    if not ps:
        intro = re.split(r"\n==", _skip_templates(t), 1)[0]
        ps = [p for p in _paragraphs(intro, fields) if not re.search(r"\bin Palia\.$", p) or len(p) > 90]
    txt = " ".join(ps[:paras])
    if len(txt) > limit:  # keep it to a few sentences
        cut = txt[:limit].rfind(". ")
        txt = txt[:cut + 1] if cut > limit // 3 else txt[:limit - 3].rstrip(" ,;") + "…"
    return txt


# skills that mean "made at a crafter" (gathering skills like Foraging stay as they are)
CRAFT_SKILLS = {"cooking", "furniture making"}
# obtain = {{costlist|Other = Starstone Mystery Bag}}: the value names the source
SOURCE_GROUPS = {"other", "lunar paths", "lunar path", "quest", "quests", "event", "reward", "rewards", "bundle", "mystery bag", "premium store"}


def where(fields):
    """Short "where" line from the infobox: "Crafted – Worktable", "Mining", "General Store", "Path of the Tadpole"."""
    out, extra = [], []  # extra: quests, events, bags; they come after the main ways
    obtain = re.sub(r"<!--.*?-->", "", fields.get("obtain", ""), flags=re.S)
    # a source with only a price ("Material Store = {{cost|2500}}") counts too
    pairs = [(clean(a), clean(re.sub(r"\{\{(?:cost|icon)\|[^{}]*\}\}", "", b, flags=re.I))) for a, b in costlist(obtain)]
    if not pairs and obtain.strip():
        # no costlist: quest links ("{{Quest|Do Not Go Gentle}}") or plain text
        quests = [clean(q) for q in re.findall(r"\{\{\s*Quest\s*\|([^{}|]+)", obtain, re.I)]
        if quests:
            extra += ["Quest: " + q for q in quests]
        else:
            extra += [x.strip() for x in re.split(r"[;,]|<br\s*/?>", clean(obtain)) if x.strip()]
    for a, b in pairs:
        if not a or a.lower() in ("gold", "renown", "quantity", "amount", "time"):
            continue
        if a.lower() == "skill":
            out.append(b)
        elif a.lower() in SOURCE_GROUPS:
            if b and not re.match(r"^[\d,.\s]+$", b):
                extra.append(b)
        elif re.search(r"\b(sec|min|hour|day)s?\b", b):
            out.append("Crafted – " + a)
        else:
            out.append(a)
    crafter = clean(fields.get("crafter", "")) or ("Worktable" if any(w.lower() == "furniture making" for w in out) else "")
    if crafter:
        skills = [w for w in out if w.lower() in CRAFT_SKILLS]
        if skills or not out:
            verb = "Cooked – " if any(w.lower() == "cooking" for w in skills) else "Crafted – "
            out = [verb + crafter] + [w for w in out if w.lower() not in CRAFT_SKILLS]
    if not out:
        loc = clean(fields.get("location", ""))
        if loc:
            out.append(loc)
    if not out and not extra and re.search(r"quest", fields.get("category", ""), re.I):
        # quest items: the quest they come with
        extra += ["Quest: " + clean(q) for q in re.findall(r"\{\{\s*Quest\s*\|([^{}|]+)", fields.get("needed", ""), re.I)][:1]
    out = [w for w in out + extra if not ("Crafted – " + w) in out]  # "Crafted – Seed Collector" covers "Seed Collector"
    out = list(dict.fromkeys(re.sub(r",(?=\S)", ", ", w) for w in out if w and len(w) < 60))
    return ", ".join(out[:3])


def made_from(fields):
    """The recipe: the first {{ItemList|Name = qty|...}} in the infobox's ingredients
    (a few items have several, such as one per Repair Kit size)."""
    m = re.search(r"\{\{\s*ItemList\s*\|([^{}]*)\}\}", re.sub(r"<!--.*?-->", "", fields.get("ingredients", ""), flags=re.S), re.I)
    if not m:
        return []
    out = []
    for part in m.group(1).split("|"):
        a, _, b = part.partition("=")
        a, b = clean(a), clean(b)
        if a and a.lower() != "information needed" and re.fullmatch(r"\d+", b or "1"):
            out.append({"name": a, "qty": int(b or 1)})
    return out


cap = lambda s: " ".join(w[:1].upper() + w[1:] for w in s.split())


def rarity(fields):
    r = clean(fields.get("rarity", ""))
    return cap(r.lower()) if r and r.lower() not in ("unspecified", "none", "?") else ""
