# Weekly Gifts data

Weekly wants change every Monday at 04:00 UTC. To refresh them:

```
mkdir work
python tools/villagers/fetch_wiki.py work      # liked gifts (only needed if villagers change)
python tools/villagers/fetch_weekly.py work    # this week's wants from palia.th.gl
python tools/villagers/build.py work .         # writes villagers.json, weekly.json, new icons
```

Then publish `weekly.json`, `villagers.json`, `icons/index.json` and any new icons to both artifacts.
