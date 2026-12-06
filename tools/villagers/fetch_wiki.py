"""Download each villager's palia.wiki.gg page (their liked gifts) into <dir>/wiki_html.json.
usage: python fetch_wiki.py <work dir>"""
import json, sys, time, urllib.request, urllib.parse
NAMES = ["Ashura", "Auni", "Badruu", "Caleri", "Chayne", "Delaila", "Einar", "Elouisa", "Eshe", "Hassian", "Hekla", "Hodari", "Jel", "Jina", "Kenli",
         "Kenyatta", "Nai'o", "Najuma", "Reth", "Sifuu", "Subira", "Tamala", "Tau", "Taylin", "The Gardener", "Tish", "Ulfe", "Zeki"]
out = {}
for n in NAMES:
    u = "https://palia.wiki.gg/api.php?action=parse&redirects=1&format=json&prop=text&page=" + urllib.parse.quote(n)
    r = urllib.request.Request(u, headers={"User-Agent": "palia-tracker-script/1.0"})
    out[n] = json.load(urllib.request.urlopen(r, timeout=30))["parse"]["text"]["*"]
    time.sleep(0.3)
json.dump(out, open(sys.argv[1] + "/wiki_html.json", "w", encoding="utf-8"), ensure_ascii=False)
print(len(out), "pages")
