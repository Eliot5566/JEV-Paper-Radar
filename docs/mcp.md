# Paper Radar in Codex, Claude Code and other MCP clients

`paper-radar mcp` runs Paper Radar as an MCP server over stdio. Your coding agent can
then answer "what should I read today?" from the public radars, search recent arXiv
and PubMed papers, resolve links, and read your own radar's picks.

No tool calls a model API and none needs a key. Your agent does the judging inside
the session you are already paying for. Judging every new paper each morning stays in
`paper-radar run` on GitHub Actions.

## Install

You need Python 3.11+ and either [uv](https://docs.astral.sh/uv/) or pip.

**Codex**

```sh
codex mcp add paper-radar -- uvx --from paper-radar paper-radar mcp
```

or in `~/.codex/config.toml`:

```toml
[mcp_servers.paper-radar]
command = "uvx"
args = ["--from", "paper-radar", "paper-radar", "mcp"]
```

**Claude Code**, as a plugin with the server and a skill that knows when to use it:

```sh
claude plugin marketplace add Eliot5566/JEV-Paper-Radar
claude plugin install paper-radar@paper-radar
```

or the server alone:

```sh
claude mcp add paper-radar -- uvx --from paper-radar paper-radar mcp
```

**Anything else** (Cursor, Gemini CLI, VS Code, Claude Desktop): register a stdio
server whose command is `uvx` with arguments `--from paper-radar paper-radar mcp`.
With `pip install paper-radar`, the command is simply `paper-radar mcp`.

To use `my_radar` and `label_paper`, start your agent in the folder that holds your
`radar.toml`, or pass `config` with its path.

## The skill

[`plugins/paper-radar/skills/paper-radar-today/`](../plugins/paper-radar/skills/paper-radar-today/SKILL.md)
tells the agent which tool fits which request and how to present the result: a few
papers, each with a link and the reason it matched, and nothing invented. The Claude
Code plugin installs it for you. For Codex, copy that folder into `~/.agents/skills/`
(all your projects) or `.agents/skills/` in one repository.

## Tools

| Tool | What it returns | Network |
|---|---|---|
| `list_radars` | The seven public radars, with page and feed links | none |
| `radar_today` | Today's must-read and maybe papers from one public radar, each with its score, matched interests and abstract | the radar's GitHub Pages feed |
| `search_papers` | Recent arXiv or PubMed papers for a query, with titles and abstracts | arXiv API or NCBI E-utilities |
| `get_papers` | Titles and abstracts for up to 20 arXiv, PubMed or DOI links | arXiv, NCBI or Crossref |
| `my_radar` | The latest (or a given day's) picks from your own radar's `data/` folder | none |
| `label_paper` | Appends one label to `data/labels.jsonl`, for `paper-radar calibrate` | none |

`search_papers` and `get_papers` use the same retriever as the Claude chat skill: only
the official arXiv, NCBI and Crossref endpoints, never an arbitrary page or PDF.

If you run your own public radars from a fork, set `PAPER_RADAR_PUBLIC_BASE` to
your fork's public URL, such as `https://you.github.io/your-repo/public`.

## Try it

Ask your agent:

- "What are today's must-read papers on LLM agents?"
- "Find this month's arXiv papers on speculative decoding and tell me which three to read."
- "Here are five links from my reading group. Which two are worth presenting?"
- "What did my radar pick today? Mark the second one as relevant."

To see the raw protocol without a client:

```sh
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"list_radars","arguments":{}}}' | paper-radar mcp
```
