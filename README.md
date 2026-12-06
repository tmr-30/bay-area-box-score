# Bay Area Box Score

A one-page app that follows the SF Giants, Golden State Warriors, San Jose Sharks and SF 49ers.
Every time it is opened (or brought back to the foreground after 2+ minutes) it pulls fresh data
straight from ESPN's public feeds in your browser. There is no server, no API key and no build step.

The app has six tabs:

**My teams** has one scorebug per team: the last result (with "New result" if it finished in the last
3 days and you haven't opened it yet), the wire-recap headline, a live score if a game is on, and the
next game with TV, plus each team's latest news. Tap a team for its page:
- a final scoreboard with the line score, and chips for the last 8 results and next 3 games
- the official wire recap (usually AP), scoring summary, top performers and team stats
- the full box score for both teams, plus division standings and team news

Tapping any headline opens the full story (or highlight video) inside the app; "Open on ESPN" is there if you want the original page.

**NFL, MLB, NBA, NHL** each have the full scoreboard (today's, or this week's for the NFL),
division and conference standings with the playoff line marked, and 10 top headlines.
Tap any game for its box score and recap.

**College** (men's) switches between football and basketball: the featured top-25 scoreboard,
rankings (College Football Playoff committee, AP and Coaches polls) and headlines. Games are tappable here too.

In the offseason it falls back to last season's final results and standings.

## Put it on GitHub Pages (free, about 2 minutes)
1. Create a new repository on GitHub, for example `bay-area-box-score`, and upload these files
   (`index.html`, `manifest.json`, `icon.svg`, `icon-180.png`, `icon-512.png`).
2. In the repository, go to **Settings → Pages → Build and deployment**, choose
   **Deploy from a branch**, pick `main` and `/ (root)`, then save.
3. After about a minute your app is live at `https://<your-username>.github.io/bay-area-box-score/`.
4. On iPhone, open it in Safari, tap **Share → Add to Home Screen**. On Android, use Chrome's
   **Add to Home screen**. It then opens full screen like an app.

## Notes
- Data comes from ESPN's unofficial public API (`site.api.espn.com`). It needs no key, but ESPN can
  change it without notice.
- Wire recaps usually post within an hour of the final. Until then the page says so and shows the box score.
- To change teams, edit the `TEAMS` list near the top of the script in `index.html` (ESPN team id,
  league, and colours).

## News from other outlets
Team news blends ESPN with stories from many other outlets found through Google News
(NFL.com, NHL.com, MLB.com, Sports Illustrated, Yahoo Sports, Niners Nation, San Jose Hockey Now and more),
newest first, each labelled with its outlet. ESPN stories open inside the app; other outlets'
stories (marked ↗) open on their own site.

These come from `data/news.json`, built by `scripts/fetch_news.py`. It stores only headline,
outlet, link and time, never article text. Searches per team and muted outlets are at the top of the script.
