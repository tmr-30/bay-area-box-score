# Bay Area Box Score

A one-page app that follows the SF Giants, Golden State Warriors, San Jose Sharks and SF 49ers.
Every time it is opened (or brought back to the foreground after 2+ minutes) it pulls fresh data
straight from ESPN's public feeds in your browser. There is no server, no API key and no build step.

**Home** shows one scorebug per team: the last result (with "New result" if it finished in the last
3 days and you haven't opened it yet), the wire-recap headline, a live score if a game is on, and the
next game with TV. Below that are top headlines from MLB, NBA, NHL and NFL.

**Each team page** has:
- a final scoreboard with the line score (R/H/E for baseball)
- chips for the last 8 results (tap one to load that game) and the next 3 games
- the official wire recap (usually AP) with a link to ESPN
- the scoring summary (NFL, NHL, MLB), top performers and team stats
- the full box score for both teams (your team open, the opponent collapsed)
- a league desk: today's scoreboard (this week's for NFL), division and conference standings with
  your team highlighted and the playoff line marked, team news and league headlines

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
