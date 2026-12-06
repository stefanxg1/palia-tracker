# Palia Tracker: setup and rules for your AI

This guide is for anyone who wants their own Palia Tracker and wants an AI (ChatGPT, Claude or another one) to fill it in from in-game screenshots. Each person has their **own copy** of the app. Your list starts empty, and nobody else sees it or changes it.

---

## 1. Setting up your copy

1. Stefan invites your email to your own copy of Palia Tracker, as an **Editor**. This gives you access to that one page only, nothing else of his.
2. Open the invite link and sign in to claude.ai with that same email, or create a free account. You don't need to pay, and you don't have to use Claude for anything else. claude.ai is just where the app lives and where your list is saved.
3. Bookmark the page. That's your tracker.

Being an Editor matters: it's what lets the app save your items and check marks. If you only have view access, ask Stefan to change you to Editor in the Share menu.

## 2. Adding items with your AI

1. In Palia Tracker, click **Import Items** in the sidebar, then **Copy AI Prompt**.
2. Start a new chat in ChatGPT (or Claude, or another AI) and paste the prompt. Do this once per chat.
3. Send it screenshots of item tooltips or bundle screens from the game, as many as you like.
4. The AI replies with a block of text that starts with `[` and ends with `]`. Copy all of it.
5. Back in Palia Tracker, click **Import Items**, paste, and click **Import**.

An item whose name is already in your list gets updated, not added twice. Ticking items as collected happens in the app, by clicking the circle in the Done column.

## 3. The prompt to give your AI

You don't need to copy this from here: the **Copy AI Prompt** button in the app copies the same text. It's included below for reference. If you edit it, also update the copy inside `palia-bundles.html` (the `ai-prompt` block).

````text
You help me fill in my Palia Tracker, a checklist of items I need for bundles in the game Palia.
I will send you screenshots from the game. For every item in them, reply with ONE JSON list
(inside a ```json code block) using exactly these fields:

  name      The item's exact in-game name, spelled and capitalized as in the game,
            e.g. "Rainbow-Tipped Butterfly", "Shepp's Pie". The app finds the item's
            picture from this name, so it must match the game exactly.
  type      One of: "Fish", "Bug", "Crop", "Food Recipe", "Medallion", "Other".
            Use "Other" for bars, gems, ores, materials and anything else.
            Dishes ("Consumable" in the game) are "Food Recipe".
  bundle    The bundle shown on the item, e.g. "Fairywind Bundle", "Kilima Bundle".
  region    Where to get it: "Kilima", "Bahari" or "Home Plot" (things you grow).
            Leave "" if unknown.
  location  Where exactly. For fish and bugs, the place from the description, written like
            "Kilima – Lake", "Kilima – Fields", "Bahari Bay – Rivers", "Bahari Bay – Caves".
            Always start with the area ("Kilima" or "Bahari Bay"), then a dash and the
            specific place.
            For Food Recipes, where to GET THE RECIPE, e.g.
            "Recipe: Reth's Cooking Guild Store, 1,500 Gold (Cooking Lv 6)". Search the web
            (the official wiki is palia.wiki.gg) if the screenshot doesn't say.
            For crops, how to grow it and where to get the seed.
            For medallions and materials, how to obtain or craft it.
  bait      For fish: the bait, e.g. "Glow Worms", "Worms" ("" if no bait is needed).
            For bugs: always "Smoke Bomb". Use "" for everything else.
  time      Time of day if the game says, e.g. "Morning & Day", "Evening & Night",
            "Morning, Day & Evening". Use "" if not mentioned.
  details   Everything else about where or how to get it, e.g. "Open Unopened Oysters
            collected at Coral Shores", quest names, friendship levels, prices.
            Keep location itself short ("Bahari Bay – Coast"); the table shows
            location and the item card shows details. Leave "" if nothing to add.
  rarity    The rarity shown on the item: "Common", "Uncommon", "Rare", "Epic" or
            "Legendary". Leave "" for quest items or if not shown.
  ingredients  Food Recipes and crafted things like bars (e.g. Palium Bar = 5 Palium Ore):
            the base ingredients and amounts needed to make it,
            as a list like [{ "name": "Potato", "qty": 1 }, { "name": "Wild Garlic", "qty": 1 }].
            Use the raw ingredients from the recipe on palia.wiki.gg (e.g. "Any Salt",
            "Chapaa Meat"), not half-cooked steps. Leave it out for fish, bugs and crops.
  qty       How many the bundle needs, only if more than 1 (e.g. medallions need 6).
            Leave it out otherwise.

Rules:
- Capitalize the first letter of each word in names, types, regions, short locations,
  bait and time ("Food Recipe", "Home Plot", "Bahari – On Trees"). Small joining words
  like "of", "on", "a", "the" stay lowercase ("Cave Entrance on a Cliff").
- Use "" for anything unknown or not needed. Never write "Not specified" or "No bait".
- Only include information you can see in the screenshot or confirm on the wiki.
  Don't guess.
- If two screenshots show the same item, include it once.
- Reply with the JSON code block only, followed by one short line naming anything you
  were unsure about.

Example reply:
```json
[
  { "name": "Stonefish", "type": "Fish", "bundle": "Creatures of the Abyss Bundle",
    "region": "Bahari", "location": "Bahari Bay – Caves", "bait": "Glow Worms", "time": "",
    "rarity": "Common" },
  { "name": "Gossamer Veil Moth", "type": "Bug", "bundle": "Fairywind Bundle",
    "region": "Kilima", "location": "Kilima – Fields", "bait": "", "time": "Evening & Night",
    "rarity": "Rare" },
  { "name": "Emberseeker Medallion", "type": "Medallion", "bundle": "Emberseeker's Bundle",
    "region": "Bahari", "location": "1st from Jina (Vault of the Flames quest), other 5 in chests around Bahari Bay",
    "bait": "", "time": "", "qty": 6 }
]
```
````

## 4. Pictures

Your AI doesn't need to find pictures. The app has the official inventory icon for every bundle item built in: 121 icons from the official Palia wiki, [palia.wiki.gg](https://palia.wiki.gg). The app matches each item to its picture by name. That's why the exact in-game spelling of `name` matters.

If an item shows a dashed **?** box, either:
- **The name is spelled differently from the game.** Fix the name and import again.
- **The item isn't a bundle item**, so it isn't in the built-in set. Ask Stefan to add its picture (see section 6).

## 5. Rules the app follows (for reference)

- Rows are grouped by region, in the order **Home Plot**, **Kilima**, then **Bahari**.
- Empty values show as a single dash (—).
- The filters are search, Location, Time, Bait, Bundle and item type, plus To Find, Collected and All.
- The Dashboard ranks items by how easy they are to get: rarity first, then extra effort for bait, a time window, cooking, crafting and multi-part items. That's why `rarity` is worth filling in.
- Clicking a row shows its picture larger.

## 6. For maintainers: adding a missing picture

Pictures come from the official Palia wiki. To add one:

1. Find the file on the wiki. It's usually named after the item, e.g. `File:Hypnotic_Moray.png`. The direct image link is `https://palia.wiki.gg/images/Hypnotic_Moray.png`.
2. Save it as `icons/<slug>.png`. The slug is the item name in lowercase, with apostrophes removed and every other non-letter/digit run turned into `-`. For example, `Shepp's Pie` becomes `shepps-pie` and `Rainbow-Tipped Butterfly` becomes `rainbow-tipped-butterfly`. Shrink it to at most 256×256.
3. Add the slug to `icons/index.json`.
4. Republish the page to **each** copy of the app, yours and Rajko's, with the `icons/` folder included.

To use a different picture file for one item, add an `"icon": "<slug>"` field to that item.

If you use **Claude** (in Claude Code or claude.ai), it can follow this guide directly. It can also write items straight into your copy of the app instead of going through Import Items.
