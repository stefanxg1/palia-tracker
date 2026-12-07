# Weekly Gifts data

Weekly wants change every Monday at 04:00 UTC. To refresh them:

```
mkdir work
python tools/villagers/fetch_wiki.py work      # liked gifts (only needed if villagers change)
python tools/villagers/fetch_weekly.py work    # this week's wants from palia.th.gl
python tools/villagers/build.py work .         # writes villagers.json, weekly.json, new icons
```

This runs by itself every Monday after the reset (`.github/workflows/weekly-gifts.yml`, GitHub Actions). To run it now: Actions → Refresh weekly gifts → Run workflow.
