# Launch plan

Working plan for the first public launch. Nothing here has been posted yet.

## Suggested date

**Tuesday 2027-01-12, 08:00–10:00 US Eastern (21:00–23:00 Taipei).** Late December is
a holiday lull on Hacker News and Reddit. Mid-January leaves three weeks for the
checklist and for the daily Bluesky posts to build a small history. Wednesday
2027-01-13 is the fallback.

## Checklist

Before launch week:

- [ ] Push the `v0.3.0` tag so PyPI has `paper-radar mcp`; check `uvx --from paper-radar paper-radar --version` prints 0.3.0
- [ ] Install from scratch in Codex and in Claude Code with the commands in [mcp.md](mcp.md); ask the four example questions
- [ ] Publish the MCP registry entry ([server.json](../server.json)): [publish-mcp.yml](../.github/workflows/publish-mcp.yml) does it on every `v*` tag via GitHub OIDC (no login), after the PyPI release whose description carries the `mcp-name` line. Run it by hand from the Actions tab for the first listing
- [ ] Submit to Smithery ([smithery.yaml](../smithery.yaml)) and the Glama directory
- [ ] Decide on awesome-list submissions (deferred in [next-steps.md](next-steps.md)): awesome-mcp-servers, awesome-claude-code, Codex skill lists
- [ ] Check that the Bluesky account has posted daily for at least a week
- [ ] Rebuild the README GIF on a recent day: `python scripts/make_demo_gif.py`
- [ ] Triage the open issues so a visitor sees a maintained project

Launch day:

- [ ] Post Show HN (draft below), then stay on the thread for the first three hours
- [ ] Same day: r/MachineLearning `[P]` post, Bluesky and X thread with the GIF
- [ ] Chinese-language communities: PTT, Threads, and research-student groups, with a link to the 繁體中文 README
- [ ] Answer every issue and comment within 24 hours during launch week

After a week, record: stars per day, PyPI downloads (pypistats), MCP installs where a directory shows them, and external issues and pull requests.

## Show HN draft

**Title** (under 80 characters):

> Show HN: Paper Radar – ask your coding agent which new papers to read today

**Body:**

> About 1,500 papers reach arXiv every weekday, and I had stopped reading the listing. Keyword alerts missed papers that used other words, and running a chat model over everything every morning was slow and expensive.
>
> Paper Radar reads every new paper on arXiv, bioRxiv or PubMed and asks a model one yes/no question per interest you write in plain English. It keeps a probability, not generated prose, so you get a score and a reason for each pick. With a decision model such as TypeSafe's Jev, judging a day of arXiv costs about six cents.
>
> Two ways to use it:
>
> - An MCP server for Codex, Claude Code or any MCP client: `codex mcp add paper-radar -- uvx --from paper-radar paper-radar mcp`. Ask "what are today's must-read papers on LLM agents?" It reads seven public radars that run every weekday, and needs no key.
> - Your own radar on GitHub Actions: fork, write your interests in radar.toml, add one API key (Claude, Gemini, Jev or OpenRouter), and get a daily page and RSS feed.
>
> The part I'm most curious about feedback on is the screening benchmark. On twelve Cochrane reviews from CLEF TAR 2019, with the stopping rule chosen on the other eleven reviews each time, it found 98% of the studies reviewers included and saved 69% of the reading. The predictions I got wrong along the way are published too. Leaderboard: https://eliot5566.github.io/paper-radar/try/leaderboard/
>
> Zero runtime dependencies, MIT licensed. Repo: https://github.com/Eliot5566/paper-radar

Notes for the thread: say early that the numbers are one run per model, link PREREGISTRATION.md when asked about overfitting, and say plainly that Claude's probabilities are not calibrated.
