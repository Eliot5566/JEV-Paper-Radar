<!-- mcp-name: io.github.Eliot5566/paper-radar -->
<div align="center">

# ◎ Paper Radar

**About 1,500 new papers reach arXiv every weekday. Paper Radar tells you which few to read, and why.**

[![GitHub stars](https://img.shields.io/github/stars/Eliot5566/paper-radar?style=social)](https://github.com/Eliot5566/paper-radar/stargazers) [![Latest release](https://img.shields.io/github/v/release/Eliot5566/paper-radar)](https://github.com/Eliot5566/paper-radar/releases) [![CI](https://github.com/Eliot5566/paper-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/Eliot5566/paper-radar/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Ask your coding agent, subscribe to a free daily feed, or run your own radar on GitHub Actions. It reads arXiv, bioRxiv, PubMed and any RSS feed, and gives every pick a score per interest you wrote in plain English.

</div>

**Ask from Codex or Claude Code**, no key needed:

```sh
codex mcp add paper-radar -- uvx --from paper-radar paper-radar mcp
# or: claude plugin marketplace add Eliot5566/paper-radar && claude plugin install paper-radar@paper-radar
```

Then ask *"What are today's must-read papers on LLM agents?"* or *"Which of these five links should my reading group present?"* ([how it works](docs/mcp.md))

<img src="docs/demo-agent.gif" width="720" alt="A coding agent asks Paper Radar for today's must-read papers on LLM agents">

<sub>Real picks from the public Agents radar on 2026-12-16, as the `radar_today` tool returns them. Rebuilt by `scripts/make_demo_gif.py`.</sub>

<div align="center">

<img src="docs/demo.png" width="720" alt="Paper Radar daily page: 50 papers read, 12 shortlisted, 4 must-read">

<sub>A real daily page: 50 new arXiv papers judged by Jev in 5 seconds for $0.002. No key? <code>paper-radar demo</code> shows the same page offline.</sub>

**[Daily feeds](https://eliot5566.github.io/paper-radar/public/)** · **[Try it in your browser](https://eliot5566.github.io/paper-radar/try/)** · **[Run your own radar](#quick-start-5-minutes-no-server)** · [繁體中文](README.zh-TW.md)

</div>

> **Moved:** this project was `JEV-Paper-Radar`. Old RSS feed links stopped working on the rename; the feeds are now at [eliot5566.github.io/paper-radar/public/](https://eliot5566.github.io/paper-radar/public/).

| I want to… | Start here | What it needs |
|---|---|---|
| Ask my coding agent what to read | [MCP server and plugin for Codex, Claude Code and others](docs/mcp.md) | uv or pip; no key |
| Read a ready-made daily feed | [Seven public radars + RSS](#subscribe-to-one-before-you-set-anything-up) | Nothing |
| Get my own daily page and RSS | [Quick start](#quick-start-5-minutes-no-server) · [Claude API quickstart](docs/claude-quickstart.md) ([繁體中文](docs/claude-quickstart.zh-TW.md)) · [Fork-ready example](https://github.com/Eliot5566/paper-radar-claude-example) | A fork and one API key (Claude, Gemini, Jev or OpenRouter) |
| Rank papers inside a Claude chat | [Skill ZIP 0.2.0](https://github.com/Eliot5566/paper-radar/releases/download/claude-skill-v0.2.0/paper-radar-claude-v0.2.0.zip) · [Install guide](docs/claude-install.md) · [Try two real links](docs/first-run.md) | A Claude plan; no pip, CSV or separate model API key |
| Screen records for a systematic review | [Screening mode](#screening-mode-for-systematic-reviews) · [Benchmark](#measured-against-real-reviewers-decisions) | Your exported records and a labelled pilot sample |
| See the output before installing | [Browser examples](https://eliot5566.github.io/paper-radar/try/) · [繁體中文](https://eliot5566.github.io/paper-radar/try/?lang=zh) · [Saved real-paper test](https://eliot5566.github.io/paper-radar/try/real/) | Nothing |

<sub>The Claude skill retrieves public titles and abstracts when network access or Claude's web tools allow it, and normal plan usage applies. Claude scores are self-reported; see the [first-look limitations](docs/claude-calibration.md). Tried it? [Share first-run feedback](https://github.com/Eliot5566/paper-radar/issues/new?template=first-run.yml): successes and blockers are both welcome.</sub>

---

arXiv now receives more than 30,000 papers a month ([32,040 in June 2026](https://blog.arxiv.org/2026/07/09/arxiv-now-hosts-over-3-million-articles/)), about 1,500 per weekday announcement. Nobody reads the listing any more. Keyword alerts miss papers that use different words, embedding recommenders quietly drop whatever does not look like your past reading, and running a chat LLM over the whole firehose every day is slow and costs real money.

The daily workflow described below uses numeric judgement rather than generated summaries. It asks a model one yes/no question per interest and gets a probability back: *introduces an agent benchmark, 0.97*. Your repo's code decides what that means. Decision models such as TypeSafe's [Jev](https://typesafe.ai/blog/introducing-system-one-models-and-jev) and Google's Gemini Decision 1 return that probability directly; Claude and any OpenRouter model work too, with thresholds you check on your own labels.

Judgement instead of prose is what makes the arithmetic work. There is nothing to parse and no invented labels, and one judgement costs a fraction of a generated sentence — cheap enough to read *all* 1,500 papers rather than a pre-filtered handful, which is where keyword alerts and embedding recommenders lose the paper you actually wanted.

|                       | Keyword alerts | Embedding recommenders | LLM digest bots | **Paper Radar** |
|-----------------------|:--:|:--:|:--:|:--:|
| Reads every new paper | ✅ | ✅ | usually only a pre-filtered top-k | ✅ |
| Understands meaning   | ❌ | partly | ✅ | ✅ |
| Explains *why* a paper matched | keyword | ❌ | free text | per-interest probability |
| Thresholds you can tune and check | ❌ | ❌ | ❌ | ✅ `calibrate` |
| Cost to read all of arXiv daily | free | free after setup | higher: you pay for generated text | **≈ $0.06 per day\*** |

<sub>\* Measured, not guessed: a real run on 2026-09-23 read 50 papers in 5 seconds for 46,584 input tokens and $0.0020 (932 tokens per paper, `jev-1.13.0`). All of arXiv, about 1,500 papers per weekday, works out to roughly $0.06 a day. Output tokens are free. Every run logs its own tokens and cost in `data/runs.jsonl`; `paper-radar check` estimates your profile before you spend anything.</sub>

**Checked against real reviewers, not just claimed:** on four Cochrane reviews it had never seen, screening 19,447 records reproduced **96.9% of the studies the reviewers included** while removing 78% of the reading, for $0.60, with the threshold tuned per review. With one threshold fixed in advance on the development reviews, it kept 99.2% and removed 44%. Read in ranked order with the built-in stopping rule (`paper-radar screen --progress`), nothing tuned on the review being scored, it found 98.0% across all twelve reviews and removed 69%. The predictions that were wrong on the way there are published too — [see the benchmark](#measured-against-real-reviewers-decisions).

## Subscribe to one before you set anything up

Seven radars run here every weekday. Take the RSS link for your field — nothing to install, no key, no account:

**https://eliot5566.github.io/paper-radar/public/**

| Feed | What it reads |
|---|---|
| [AI](https://eliot5566.github.io/paper-radar/public/ai/) | cs.AI, cs.CL, cs.LG — the broad one |
| [Agents](https://eliot5566.github.io/paper-radar/public/agents/) | tool-using and web-browsing LLM agents |
| [Efficiency](https://eliot5566.github.io/paper-radar/public/efficiency/) | faster, smaller, cheaper inference |
| [Robot learning](https://eliot5566.github.io/paper-radar/public/robotics/) | cs.RO |
| [Neuroscience](https://eliot5566.github.io/paper-radar/public/neuro/) | bioRxiv neuroscience + q-bio.NC |
| [Clinical AI](https://eliot5566.github.io/paper-radar/public/clinical/) | PubMed — models evaluated on patients |
| [Signal](https://eliot5566.github.io/paper-radar/public/signal/) | tech news, Reddit and Bluesky — with the retellings removed |

Each is an ordinary config file in [`radars/`](radars). Fork the repo and yours will be narrower, and much more useful.

## What you get every morning

- **A web page** on GitHub Pages: must-read and maybe lists, near misses, and what your exclusions filtered out
- **An RSS feed** (`feed.xml`) for any reader, including Zotero (*File → New Feed*), so picks land next to your library
- **Optional digests** on Slack, Discord, Telegram or email
- **Optional public posts** of the day's must-reads on Bluesky or Mastodon ([`paper-radar post`](docs/social-posts.md))
- **Optional one-sentence TL;DRs** in your language, written by any LLM for the top 10 papers only
- **An audit trail**: every decision, probability and model version is committed to `data/`

## Quick start (5 minutes, no server)

1. **Fork this repo.** Then open the **Actions** tab of your fork and click *enable workflows* (GitHub turns them off in new forks).
2. **Describe your interests** in [`radar.toml`](radar.toml): one plain-English statement per interest.
   ```toml
   [[interests]]
   id = "agent_eval"
   label = "Agent evaluation"
   text = "Benchmarks or methods for evaluating LLM agents on multi-step tool-use tasks"
   ```
3. **Add a key** under *Settings → Secrets and variables → Actions*:
   - `TYPESAFE_API_KEY` from [console.typesafe.ai](https://console.typesafe.ai/settings/keys), **or**
   - `OPENROUTER_API_KEY` if you are still on TypeSafe's waitlist. Set `backend = "openrouter"` and `model = "typesafe/jev-1.13"` in `radar.toml`; [OpenRouter serves Jev without a waitlist](https://openrouter.ai/typesafe/jev-1.13), **or**
   - `ANTHROPIC_API_KEY` to judge with Claude instead of Jev (see below). Set `backend = "claude"` in `radar.toml`.
   - `GEMINI_API_KEY` to judge with Gemini Decision 1 instead of Jev (see below). Set `backend = "gemini"` in `radar.toml`.
4. **Turn on Pages:** *Settings → Pages → Source: GitHub Actions*.
5. **Run it:** *Actions → Paper Radar → Run workflow* (type `50` in *limit* for a cheap first test).

### Use Claude instead of Jev

If you already have an Anthropic API key, Claude can do the judging — same
pipeline, same calibration step, no Jev waitlist:

```toml
[jev]
backend = "claude"
# model = "claude-haiku-5-5"   # the default; set it explicitly to pin a version
```

```bash
paper-radar run --backend claude --limit 50
```

Two honest warnings. First, **Claude's probabilities are self-reported, not
calibrated**: Jev returns a calibrated `noul`; Claude returns a number it
wrote in JSON. Run `paper-radar label` on a few dozen papers and then
`paper-radar calibrate` to fit your thresholds to Claude before trusting a
run — the Jev thresholds in `radar.toml` will not transfer. Second, **the
benchmark numbers in this README are Jev-only**: the Cochrane screening
result (96.9% recall, 78% work saved on 19,447 records) was measured with
Jev and does not apply to Claude. The API is also billed separately from a
Claude Pro/Max subscription, and costs more per paper than Jev; set
`jev.price_per_mtok = 0.10` and `jev.output_price_per_mtok = 0.50`
for the Haiku 5.5 ≤100K prompt tier checked on 2026-11-13, and lower
`jev.requests_per_minute` if you are on a low API tier.

How each Claude request is built: the reply is constrained by **structured
outputs** (a JSON schema with one key per question, so it always parses and a
choice is always one of its labels); **`output_config.effort` is `low`** by
default, since this is a small classification task (set `jev.effort` to change
it, or `""` to send none); and the instructions and questions are a **cached
prefix** with the paper last, so set `jev.cache_read_price_per_mtok = 0.01`
and `jev.cache_creation_price_per_mtok = 0.125` for Haiku 5.5. A scheduled
run that nobody waits on can set `jev.batch = true` to go through the
**Message Batches API** at half price; papers whose batch answer is malformed
or missing are judged one by one afterwards, and a batch still running after
`jev.batch_timeout_minutes` (120) is cancelled the same way.

There is now a first-look calibration for the Claude backend — see
[`docs/claude-calibration.md`](docs/claude-calibration.md). On 49 papers from
the 2026-11-11 arXiv listing (6 relevant), Claude Haiku 5.5 scored Brier
0.040 and ECE 0.081, with suggested Claude thresholds of must_read 0.65 and
maybe 0.35, versus the Jev thresholds of 0.80 / 0.50. Read the provenance
warning in that doc before trusting the numbers: the labels were made by
Muse, not by the user, from titles and trimmed abstracts — this is a
first look, not a user-validated calibration, and Claude is not claimed to
be calibrated. For balance: the user never labelled papers for Jev either —
the Jev thresholds are defaults from the repo's first commit and the only
ground-truth measurement in the repo is the screening benchmark — so this is
the first labelled measurement for either backend on the daily radar.

### Use Gemini Decision 1 instead of Jev

If you already have a Gemini API key, Gemini Decision 1 can do the judging —
same pipeline, same calibration step, no Jev waitlist. It is the only other
backend here that is a decision model rather than a chat model: it scores
the same three question types (noul / choice / score) in one forward pass
and returns calibrated probabilities, so there is no JSON to parse and no
repair attempt.

```toml
[jev]
backend = "gemini"
# model = "gemini-decision-1"   # the default; set it explicitly to pin a version
```

```bash
paper-radar run --backend gemini --limit 50
```

Two honest warnings. First, **the calibration is Google's claim, not a
measurement on your data**: Google reports the lowest calibration error on
its own benchmark suite, but Paper Radar has not measured it on your
labels. Run `paper-radar label` on a few dozen papers and then
`paper-radar calibrate` to fit your thresholds to Gemini before trusting a
run — the Jev thresholds in `radar.toml` will not transfer. Second, **the
benchmark numbers in this README are Jev-only**: the Cochrane screening
result (96.9% recall, 78% work saved on 19,447 records) was measured with
Jev and does not apply to Gemini. Get a key at Google AI Studio; the
no-cost tier covers prototyping, and the paid tier bills $0.10 per million
input tokens with $0 output — set `jev.price_per_mtok = 0.10` and
`jev.output_price_per_mtok = 0.0`. Its noul is clamped to [0.01, 0.99], so
it never claims certainty and a threshold above 0.99 can never match. On
the free tier, keep `jev.requests_per_minute` low (the starter profile
uses 30): the free tier allows 200 requests and 50,000 tokens per minute,
and a paper costs roughly 1,000 input tokens.

After that it runs on weekdays at 06:00 UTC. The schedule leaves time for feed updates; GitHub scheduled runs can be delayed. Your radar is at `https://<you>.github.io/<repo>/` and the feed at `/feed.xml`.

### Inspect usage and cost

Version 0.2.0 records judging attempts in `data/usage.jsonl`, including
repair responses and failed judgements. Input, output and cache tokens are kept
separately; unset rates or missing usage produce **cost unknown**, not a zero bill.
Historical figures above are the measurements or estimates described with them,
not reconstructed provider invoices. Optional TL;DR generation is outside this
auditing scope. Configure the rates for your model and prompt-length tier;
[usage and cost accounting](docs/usage-and-cost.md) explains the fields and limits.
Releases before 0.2.0 do not include the new audit.

### Use as a GitHub Action

No fork needed: any repository with a `radar.toml` can run Paper Radar as one step. Add a key as a repository secret (*Settings → Secrets and variables → Actions*), then:

```yaml
# .github/workflows/radar.yml
on:
  schedule:
    - cron: "0 6 * * 1-5"   # 06:00 UTC, weekdays; allow time for feed updates
  workflow_dispatch:

jobs:
  radar:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: Eliot5566/paper-radar@v0.2.0
        with:
          config: radar.toml
          typesafe-api-key: ${{ secrets.TYPESAFE_API_KEY }}
          # anthropic-api-key: ${{ secrets.ANTHROPIC_API_KEY }}  # with backend: claude
          # gemini-api-key: ${{ secrets.GEMINI_API_KEY }}  # with backend: gemini
          # limit: "50"    # a cheap first test
```

Pin to a release tag — `@v0.1.2` is the first tag that contains `action.yml` (`@v0.1.1` predates it, so it cannot work). Other inputs: `command` (`run` or `screen`), `backend` (`typesafe`, `openrouter`, `claude`, `gemini`, `mock`), and `args` for extra flags such as `--rejudge --no-notify`. Keys are passed as secrets and are never printed in the log.

### Use with Claude

For use inside a Claude conversation, [upload the complete skill ZIP](docs/claude-install.md). It bundles the CLI and fictional demo, plus an exporter for scores made in the current chat. No separate API key is needed for these modes; chat usage and cost are unavailable to the exporter. In a Claude web conversation with Opus 5.5, the uploaded skill completed the 44-paper demo and a three-paper fictional chat-report export. Other clients and live API connectivity are not covered by that check.

For daily feed automation, use the [API guide](docs/claude-quickstart.md): a 20-paper starter profile, private API setup, request-usage inspection and checks against your own labels. API judging is separately billed. [Setup help](https://github.com/Eliot5566/paper-radar/issues/new?template=setup-help.yml) and [experience reports](https://github.com/Eliot5566/paper-radar/discussions) are welcome.

## Try it in 10 seconds

No key needed. The demo uses fictional papers and a keyword heuristic in place of Jev, so you can see the output before you set anything up.

```bash
python -m pip install "paper-radar==0.2.0"
paper-radar demo          # writes ./paper-radar-demo/site/index.html
```

Run it for real from your laptop:

```bash
# put your key in a .env file next to radar.toml (it is git-ignored) ...
echo "TYPESAFE_API_KEY=your-key-here" > .env
# ... or export it in your shell instead
paper-radar check                 # validate radar.toml, lint interests, estimate cost
paper-radar run --limit 50        # judge 50 papers, build ./site
```

Real environment variables take precedence over `.env`, so the same commands work unchanged in CI.

## Write interests Jev can answer well

Jev reads your words literally ([Jev 1.13 jaggedness notes](https://docs.typesafe.ai/model-jaggedness/jev-1.13)). `paper-radar check` warns about the common traps.

| Do | Don't |
|----|-------|
| One idea per interest — for *interests*, which combine with `max` | "RL for robots and also LLM agents" → split into two |
| Put negatives in `[[exclude]]`, phrased positively: *"The main application is medical imaging"* | *"Agents, but not robotics"* |
| Describe the paper: *"Proposes a benchmark for …"* | Ask for counts or dates: *"published after 2024"* |
| Use `weight = 0.5` for nice-to-have topics | Write ten near-duplicate interests |

Measured on one day of 299 papers: the two interests worded as one crisp idea each
("introduces a benchmark or an evaluation method", "makes inference faster or cheaper")
produced 14 confident hits each. Three vaguer ones in the same profile — including
"clearly outperforms previous approaches on a widely used task" — never crossed 0.95 at all.

## How it works

```mermaid
flowchart LR
  A[arXiv RSS<br/>bioRxiv / medRxiv<br/>any RSS] --> B[dedupe against<br/>last 14 days]
  B --> C["Jev · one call per paper<br/>Noul per interest + exclusion<br/>Choice: paper type<br/>Noul: code released?"]
  C --> D[your code decides<br/>max / noisy-OR<br/>thresholds · exclusions]
  D --> E[site + RSS]
  D --> F[Slack · Discord<br/>Telegram · email]
  D --> G[data/ audit trail]
  D -.top 10 only.-> H[optional LLM<br/>TL;DR in your language]
```

Paper Radar follows TypeSafe's own design patterns:

- **Atomic questions, composed in code.** Each interest is a separate Noul. Relevance is `max(weight × p)` by default, or noisy-OR if you want papers that match several interests to rank higher.
- **Speculative fan-out.** All questions for a paper go in one call; more interests add tokens but almost no latency.
- **Retrieve, then judge.** Jev sees only the title, abstract and categories. Author names and affiliations are left out because they don't bear on the topic.
- **Cascade.** Jev decides what deserves attention across thousands of papers. A generative model, if you turn it on, writes one sentence for the ten that made the cut.
- **Confidence-gated output.** The must-read, maybe and near-miss bands come from thresholds you set and can verify with `calibrate`.

## Teach it what you like, in one click

Every paper on your page carries 👍 / 👎 links. Clicking one opens a pre-filled GitHub issue
titled `radar-label: <paper id> yes`; submitting it is the whole interaction. The next run folds
those issues into `data/labels.jsonl`, closes them, and `calibrate` fits your thresholds to them.

In GitHub Actions the links point at your own repo automatically (`GITHUB_REPOSITORY`), so a fork
needs no configuration. Locally, set `output.feedback_repo = "owner/name"` or run
`paper-radar harvest --repo owner/name`.

## Calibrate it to *you*

TypeSafe's accuracy and calibration figures are self-reported. Check them on your own judgement instead:

```bash
paper-radar label 2609.01234 yes      # or an arXiv URL
paper-radar label 2609.04321 no
paper-radar calibrate --precision 0.9 --recall 0.9
```

`calibrate` reports the Brier score, the expected calibration error, a precision and recall table, and the `must_read` and `maybe` thresholds that hit your targets. Label about 30 papers, including some from the near-miss list.

## Sources

| type | what | notes |
|------|------|-------|
| `arxiv` | official RSS, any categories, `["*"]` = every archive | new submissions and cross-lists; revisions skipped |
| `biorxiv` / `medrxiv` | public details API | version-1 preprints, optional category filter |
| `pubmed` | NCBI E-utilities, any PubMed query | errata and comments skipped; set `NCBI_API_KEY` to go from 3 to 10 req/s |
| `huggingface` | Hugging Face Daily Papers | upvoted papers from any arXiv category; same ids as `arxiv`, so overlaps merge and the card shows the upvotes; `min_upvotes` floor |
| `rss` | any RSS or Atom feed | journals, lab blogs, `hnrss.org`, newsletters, GitHub `releases.atom` |
| `reddit` | subreddit listings via OAuth | needs Reddit-approved `REDDIT_CLIENT_ID` + `REDDIT_CLIENT_SECRET` (self-serve app creation closed 2025-11, anonymous JSON closed 2026-05); without them use the `rss` source on `/r/<sub>/top/.rss?t=day` |
| `bluesky` | public AppView author feeds | no key, no account; named accounts only — keyword search needs a login |

```toml
[[sources]]
type = "pubmed"
query = '"atrial fibrillation"[Title/Abstract] AND "anticoagulant"[Title/Abstract]'
days = 2
email = "you@example.com"   # NCBI asks callers to identify themselves
```

Ready-made profiles live in [`profiles/`](profiles): LLM research, neuroscience (bioRxiv), and a whole-arXiv watch for one narrow topic. PRs with your field's profile are very welcome.

### News is a different problem from papers

A paper feed has almost no duplicates and every item is a primary source. A news feed is
the reverse: one announcement, then fifteen outlets reporting the announcement, then
three subreddits linking the outlets. Asking "is this about AI?" on a feed of AI news
fires on everything, which filters nothing.

So [`radars/signal.toml`](radars/signal.toml) asks about provenance instead of topic —
*is this a first-party announcement, does it report a number someone measured, can I use
it today* — and vetoes coverage-of-coverage, predictions and reaction posts. Before any
of that, near-duplicates are folded into one story by canonicalised URL plus title token
overlap: no model, no embeddings, and it runs **before** Jev, so one announcement costs
one judgement instead of seven. Every folded copy is listed on the card rather than
dropped.

There is no X / Twitter source. X has had no free read API since 2023 and its terms
forbid reading a timeline through anything else, so Bluesky's public AppView stands in
for it: author feeds answer with no key, no account and no rate-limit deal. Its
`searchPosts` endpoint answers 403 unless you are logged in, so the config names accounts
rather than keywords — and every handle in it was checked against the live API, because
several obvious guesses turned out to be squatted, empty or parody accounts. The labs
themselves are not usefully on Bluesky; their own RSS is where first-party announcements
come from.

## Screening mode, for systematic reviews

A review's title-and-abstract stage is the same shape as a daily radar pointed at a search strategy, with one difference that changes everything: a record is eligible only if **every** inclusion criterion holds, and one exclusion criterion disqualifies it. So screening is a separate command with its own scoring.

The full story for review teams — how it works, how to run it, and the benchmark against Cochrane reviewers' decisions, with the honest limits — is in [`docs/screening.md`](docs/screening.md).

```bash
cp profiles/systematic-review.toml review.toml   # edit the query and the criteria
paper-radar screen -c review.toml --limit 50     # a cheap first pass
paper-radar screen -c review.toml
```

Each criterion is one Noul. Eligibility is the geometric mean of the inclusion criteria, so every criterion's evidence counts rather than only the weakest one — `combine = "min"` restores the strict weakest-link reading. Every record ever screened is kept in full in `data/screening/`, rejects included, because a review has to account for all of them.

> **Writing criteria for screening is the opposite of writing interests.** A radar combines interests with `max`, so one more interest is one more chance to match. Screening is a conjunction, so **one more criterion is one more chance to veto a record**. Write the fewest criteria that capture eligibility, and keep each one to something an abstract can actually answer. Measuring this is how we found it out: splitting compound criteria into more of them took one benchmark topic from 10.0% work saved to 0.1%.

The output is the count block PRISMA 2020 asks for:

```
  Records identified                        2314
  Duplicate records removed                  118
  Records screened                          2196
  Records marked ineligible by this tool    1643
      by an exclusion criterion              421
      below the eligibility threshold       1222
  Reports sought for retrieval               194
  Needs manual review (no abstract)          359
```

PRISMA 2020 has a box for records "removed before screening" by **automation tool exclusions**, reported separately from human decisions. That box is the only one this tool is entitled to fill in.

### Check it before you trust it

Screen a few hundred records yourself, label them, and make the tool prove itself against your own judgement:

```bash
paper-radar label 42777254 yes
paper-radar screen -c review.toml --report --recall 0.95
```

It fits the threshold to your recall target and reports **WSS** — work saved over sampling, the metric this literature uses — along with the studies that threshold would have cost you, by ID. Read those before deciding anything.

```
  Suggested threshold                0.372
  Recall at that threshold           95.2%
  Workload saved (WSS)               61.4%

  You would read about 848 of 2196 abstracts and miss 1 of 21 eligible studies.
  Missed: pubmed:42771903
```

### Measured against real reviewers' decisions

Twelve Cochrane reviews from the [CLEF eHealth Technology Assisted Reviews 2019](https://github.com/CLEF-TAR/tar) track, whose relevance judgments are made at the **title-and-abstract stage** — the stage this tool works at. Each review's criteria come from its own published selection criteria, quoted verbatim in [`benchmarks/clef_tar_2019/criteria/`](benchmarks/clef_tar_2019/criteria).

Jev, Claude Haiku 5.5 and Gemini Decision 1 side by side, with nothing tuned on the review being scored: **[screening leaderboard](https://eliot5566.github.io/paper-radar/try/leaderboard/)**. To add your model, see the bottom of that page.

Four of them were never looked at while any of this was being built or fixed:

| Held-out review | Records | Eligible | Recall | Work saved | Cost |
|---|--:|--:|--:|--:|--:|
| Antihypertensives: RAS inhibitors vs other classes | 12,319 | 88 | 95.5% | 68.1% | $0.37 |
| Thromboprophylaxis implementation | 3,574 | 11 | 100% | 95.1% | $0.11 |
| Cyclodestructive procedures for glaucoma | 2,456 | 12 | 100% | 95.8% | $0.08 |
| Psychological therapies for depression in COPD | 1,098 | 16 | 100% | 92.5% | $0.03 |

**19,447 records, 127 eligible studies, 96.9% recall, 78.0% pooled work saved, $0.60.**

The eight reviews used during development did far worse — 38–48% pooled, with individual topics between 0.1% and 82%. **Performance is dominated by the review, not by the tool.** The held-out reviews are large and low in prevalence (0.3–1.5% eligible), which is the regime a real search is in; the development set included 146-record topics where 10% of records were eligible and there was little to save. Treat 78% as what a large search looks like, not as a number you can expect.

**With a threshold fixed before screening.** The numbers above tune the threshold on each review's own labels, which a team screening a new review cannot do. Fitting one threshold (0.235) on the eight development reviews and applying it unchanged to the four held-out ones gives **99.2% recall (126 of 127; 95% CI 95.7–99.9%) and 44.0% pooled work saved**: recall holds, and about half of the tuned saving survives. Almost all of the loss is the largest review (12,319 records), where saving drops from 68% to 20%; the other three keep 81–93%. Leave-one-review-out across all twelve gives 92.4% recall (95% CI 89.4–94.6%) and 46.3% saved, and misses 95% on three of the twelve; the conservative rule (lowest threshold among the other reviews) keeps 99.5% but saves only 27%. The best threshold ranges from 0.11 to 0.87 between reviews, and the eligibility score is not a probability (ECE 0.29: among records scored 0.9–1.0, about 10% are eligible). So label a pilot sample of your own review before trusting a cut-off. Measured 2026-11-25 with `jev-1.13.0`: [dev → held-out](benchmarks/clef_tar_2019/results.loto.dev-to-holdout.md), [leave-one-review-out](benchmarks/clef_tar_2019/results.loto.all-topics.md), produced by `loto.py` from `run.py --dump`; the per-review rerun reproduced the table above (96.9% recall, 77.8% saved).

**Reading in ranked order instead.** A threshold has to be set before you read; a stopping rule watches the labels you produce while reading from the top and says when a long dry run makes it safe to stop. With the rule chosen on the other eleven reviews each time, Jev found **98.0% of eligible studies (95% CI 96.2–99.0%) and saved 69% of the reading, with no review below 95%**, against 92.4% and 46% for the fixed threshold. On the same records Claude Haiku 5.5 reached 94.3% / 58% with a fixed threshold and 97.8% / 49% with the stopping rule, at 1.5× Jev's cost; averaging the two models' scores gave 98.5% / 55% at 2.5× the cost. Gemini Decision 1 finished only the eight development reviews on its free tier; on those, all three models are within each other's confidence intervals. So the recommended setup is Jev plus ranked reading. [Three-way comparison and caveats](benchmarks/clef_tar_2019/results.stopping.md).

Three rounds of it, including the predictions that were wrong, are in [`benchmarks/clef_tar_2019/PREREGISTRATION.md`](benchmarks/clef_tar_2019/PREREGISTRATION.md). Rerunning any of it is one command.

### What this is not

- **Not a replacement for a human screener.** Published evaluations of automated screening report a mean recall around 93% and a mean WSS@95 of about 55%, and they consistently conclude that these tools belong alongside human reviewers rather than in place of one. Use it as a second screener, or to prioritise the order a human screens in.
- **The thresholds above are fitted on the same judgments they are scored against.** That is the optimistic case. It says how well the scores *could* separate eligible studies from the rest, not what you get on a review nobody has screened yet; the fixed-threshold numbers above are that second case.
- **A third of new PubMed records have no abstract at all.** Measured on 40 consecutive records: 13 had a title and nothing else. Those are never auto-excluded — they go to a manual pile — so the workload saving applies to the records that have something to read.
- **Pin the model.** A `model` change mid-review is a protocol deviation. Every screening record stores the model that produced it.
- **Nobody has run this alongside a live review yet.** The benchmark replays decisions that were already made. If you shadow a review in progress, those numbers would be worth a PR more than anything here.

## Honest limits

- **Abstracts only.** Jev judges what the abstract says, not the full paper.
- **Jev is new.** It launched in early access in September 2026. Its benchmark numbers are TypeSafe's own and have not been reproduced independently, so pin `model` and use `calibrate`.
- **Text in, choices out.** Jev cannot count, compare dates or write prose, so Paper Radar never asks it to.
- **Adversarial abstracts.** An abstract written to game classifiers can nudge a score. The worst case is one bad pick in your list: nothing is executed on the model's word.
- **Data sharing.** Titles and abstracts (public data) are sent to your chosen provider. Nothing else is.
- Not affiliated with TypeSafe AI.

## Roadmap

- [x] One-click 👍/👎 on the page via GitHub Issues, harvested into `labels.jsonl`
- [x] A public demo radar so visitors see real output without a key
- [x] PubMed source via NCBI E-utilities
- [x] **Screening mode** for systematic reviews: criteria as Nouls, PRISMA 2020 counts, WSS measured against your own decisions
- [x] Validated against 12 Cochrane reviews' own title/abstract screening decisions
- [x] News mode: Reddit and Bluesky sources, with near-duplicate folding before judging
- [x] Hugging Face Daily Papers source
- [ ] **Lab mode**: one repo, many members, a page per person plus a shared feed
- [ ] Citation-claim checks and missing-methods flags for your must-reads
- [ ] Local open-model backend for fully offline use

## Contributing

Profiles, sources and notifiers are small, self-contained files, which makes them good first PRs. Run `pytest` before opening one. See [CONTRIBUTING.md](CONTRIBUTING.md).

MIT licensed.
