import json, urllib.request, re, sys
UA = {"User-Agent": "palia-tracker-script/1.0"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()
D = sys.argv[1]
html = get("https://palia.th.gl/weekly-wants").decode("utf-8")
PAT = re.compile(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)')
s = "".join(json.loads(m) for m in PAT.findall(html))
i = s.index('{"data":{"version"')
data = json.JSONDecoder().raw_decode(s[i:])[0]["data"]
i = s.index('"dict":{"theinnkeeper"') + len('"dict":')
d, _ = json.JSONDecoder().raw_decode(s[i:])
json.dump({"data": data, "dict": d}, open(D + "/weekly_raw.json", "w", encoding="utf-8"), ensure_ascii=False)
en = json.loads(get("https://cdn.th.gl/palia/dicts/en.json"))
json.dump(en, open(D + "/en.json", "w", encoding="utf-8"), ensure_ascii=False)
print(data["timestamp"], len(data["weeklyWants"]), len(en))
