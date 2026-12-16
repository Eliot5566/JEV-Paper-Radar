"""Paper Radar as an MCP server, so Codex, Claude Code or any MCP client can use it.

Run `paper-radar mcp`. It speaks JSON-RPC 2.0 over stdio, one message per line, with
the standard library only (Paper Radar has zero runtime dependencies). Nothing is
written to stdout except protocol messages; diagnostics go to stderr.

Tools, in the order an agent usually needs them:

- `list_radars`   the public radars that run every weekday, no key needed
- `radar_today`   today's picks from one public radar, with the reason for each
- `search_papers` recent arXiv or PubMed papers for a plain-English interest
- `get_papers`    titles and abstracts for arXiv, PubMed or DOI links
- `my_radar`      the latest picks from your own radar's `data/` folder
- `label_paper`   record whether a paper was relevant, for `paper-radar calibrate`

No tool calls a model API. Judging stays in `paper-radar run`, so an agent session
never spends a provider key behind the user's back.
"""

from __future__ import annotations

import html
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any, Callable, TextIO
from urllib.parse import urlsplit

from . import __version__

PROTOCOL_VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
DEFAULT_PUBLIC_BASE = "https://eliot5566.github.io/JEV-Paper-Radar/public"

# The public radars published from this repository (see radars/ and radar.public.toml).
RADARS: dict[str, dict[str, str]] = {
    "ai": {"title": "Paper Radar · today in AI", "reads": "arXiv cs.AI, cs.CL, cs.LG, the broad one"},
    "agents": {"title": "Agents Radar", "reads": "arXiv: tool-using and web-browsing LLM agents"},
    "efficiency": {"title": "Efficiency Radar", "reads": "arXiv: faster, smaller, cheaper inference"},
    "robotics": {"title": "Robot Learning Radar", "reads": "arXiv cs.RO"},
    "neuro": {"title": "Neuroscience Radar", "reads": "bioRxiv neuroscience and q-bio.NC"},
    "clinical": {"title": "Clinical AI Radar", "reads": "PubMed: models evaluated on patients"},
    "signal": {"title": "Signal Radar", "reads": "tech news, Reddit and Bluesky, retellings removed"},
}

INSTRUCTIONS = (
    "Paper Radar finds the few new research papers worth reading. Start with list_radars and "
    "radar_today for a ready-made daily shortlist (no key needed). For a custom interest, call "
    "search_papers, then judge the abstracts yourself and say why each one matches. Never invent "
    "a paper, title or abstract: cite only what the tools returned, with its URL."
)


def public_base() -> str:
    return os.environ.get("PAPER_RADAR_PUBLIC_BASE", DEFAULT_PUBLIC_BASE).rstrip("/")


def _fetch_text(url: str) -> str:
    from .http import http_get

    parts = urlsplit(url)
    if parts.scheme != "https" or parts.username or parts.password:
        raise ValueError("public radar feeds must be fetched over https")
    return http_get(url, timeout=30, retries=2)


# --- tools -----------------------------------------------------------------------------


def list_radars() -> dict[str, Any]:
    base = public_base()
    return {
        "directory": base + "/",
        "radars": [
            {"id": key, "title": info["title"], "reads": info["reads"],
             "page": f"{base}/{key}/", "feed": f"{base}/{key}/feed.xml"}
            for key, info in RADARS.items()
        ],
    }


_WHY = re.compile(r"<p><b>(\d+)%</b>(?: · (.*?))?</p>", re.S)
_PARA = re.compile(r"<p>(.*?)</p>", re.S)


def parse_feed(xml_text: str) -> list[dict[str, Any]]:
    """Read a Paper Radar RSS feed back into records (see render.render_feed)."""
    root = ET.fromstring(xml_text)
    items = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        must = title.startswith("★ ")
        description = item.findtext("description") or ""
        why = _WHY.search(description)
        paragraphs = [html.unescape(p).strip() for p in _PARA.findall(description)]
        try:
            day = parsedate_to_datetime(item.findtext("pubDate") or "").date().isoformat()
        except (TypeError, ValueError):
            day = ""
        items.append({
            "id": (item.findtext("guid") or "").strip(),
            "title": title.removeprefix("★ "),
            "url": (item.findtext("link") or "").strip(),
            "band": "must_read" if must else "maybe",
            "relevance": int(why.group(1)) / 100 if why else None,
            "why": html.unescape(why.group(2)).strip() if why and why.group(2) else "",
            "abstract": paragraphs[-1] if len(paragraphs) > 1 else "",
            "categories": [c.text or "" for c in item.findall("category")],
            "authors": item.findtext("author") or "",
            "date": day,
        })
    return items


def radar_today(radar: str = "ai", limit: int = 10, must_read_only: bool = False,
                fetch: Callable[[str], str] = _fetch_text) -> dict[str, Any]:
    if radar not in RADARS:
        raise ValueError(f"unknown radar {radar!r}; choose one of: {', '.join(RADARS)}")
    limit = _bounded(limit, "limit", 1, 50)
    feed_url = f"{public_base()}/{radar}/feed.xml"
    items = parse_feed(fetch(feed_url))
    latest = max((i["date"] for i in items), default="")
    picks = [i for i in items if i["date"] == latest and (i["band"] == "must_read" or not must_read_only)]
    picks.sort(key=lambda i: (i["band"] != "must_read", -(i["relevance"] or 0)))
    return {"radar": radar, "title": RADARS[radar]["title"], "date": latest, "page": f"{public_base()}/{radar}/",
            "feed": feed_url, "count": len(picks), "papers": picks[:limit],
            "note": "Scores are the radar's own judgements, published daily; the page shows the full list."}


def search_papers(query: str, source: str = "arxiv", days: int = 30, limit: int = 10,
                  client: Any = None) -> dict[str, Any]:
    from .retrieve import retrieve

    return retrieve(query=query, source=source, days=days, limit=limit, client=client)


def get_papers(links: list[str], client: Any = None) -> dict[str, Any]:
    from .retrieve import retrieve

    if not isinstance(links, list) or not all(isinstance(x, str) for x in links):
        raise ValueError("links must be a list of strings")
    return retrieve(links=links, client=client)


def _labels_for(config: Any) -> dict[str, str]:
    return {i.id: i.display for i in config.interests}


def my_radar(config: str = "radar.toml", day: str = "", limit: int = 20,
             must_read_only: bool = False) -> dict[str, Any]:
    from .config import load_config
    from .scoring import rank
    from .store import Store

    limit = _bounded(limit, "limit", 1, 200)
    loaded = load_config(Path(config).expanduser())
    store = Store(loaded.data_path)
    days = store.days()
    if not days:
        return {"config": str(Path(config).resolve()), "date": "", "count": 0, "papers": [],
                "note": "No runs yet. Run `paper-radar run --limit 50` first."}
    chosen = day or days[-1]
    if chosen not in days:
        raise ValueError(f"no decisions for {chosen}; available: {', '.join(days[-10:])}")
    bands = ("must_read",) if must_read_only else ("must_read", "maybe")
    labels = _labels_for(loaded)
    decisions = [d for d in rank(store.load_decisions(chosen)) if d.band in bands]
    papers = [{
        "id": d.paper.id, "title": d.paper.title, "url": d.paper.url, "band": d.band,
        "relevance": round(d.relevance, 4),
        "why": [{"interest": labels.get(k, k), "probability": round(v, 4)} for k, v in d.top_interests()],
        "summary": d.summary or "", "abstract": d.paper.abstract,
    } for d in decisions[:limit]]
    return {"config": str(Path(config).resolve()), "title": loaded.title, "date": chosen,
            "count": len(decisions), "papers": papers}


def label_paper(paper_id: str, relevant: bool, config: str = "radar.toml") -> dict[str, Any]:
    from .config import load_config
    from .ids import normalize_paper_id
    from .store import Store

    if not isinstance(relevant, bool):
        raise ValueError("relevant must be true or false")
    loaded = load_config(Path(config).expanduser())
    pid = normalize_paper_id(paper_id)
    Store(loaded.data_path).add_label(pid, relevant, datetime.now(timezone.utc).isoformat(timespec="seconds"))
    return {"labelled": pid, "relevant": relevant,
            "next": "After a few dozen labels, run `paper-radar calibrate` to fit your thresholds."}


def _bounded(value: Any, name: str, low: int, high: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ValueError(f"{name} must be an integer from {low} to {high}")
    return value


_CONFIG = {"type": "string", "description": "Path to your radar.toml", "default": "radar.toml"}
READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True}

TOOLS: list[dict[str, Any]] = [
    {"name": "list_radars", "title": "List public radars",
     "description": "List the public Paper Radar feeds that read new papers every weekday (AI, agents, efficiency, robotics, neuroscience, clinical AI, tech signal). No key needed.",
     "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
     "annotations": {**READ_ONLY, "openWorldHint": False}},
    {"name": "radar_today", "title": "Today's picks from a public radar",
     "description": "Today's must-read and maybe papers from one public radar, each with its relevance score, the interests it matched, its abstract and URL.",
     "inputSchema": {"type": "object", "properties": {
         "radar": {"type": "string", "enum": list(RADARS), "default": "ai"},
         "limit": {"type": "integer", "minimum": 1, "maximum": 50, "default": 10},
         "must_read_only": {"type": "boolean", "default": False}},
         "additionalProperties": False},
     "annotations": READ_ONLY},
    {"name": "search_papers", "title": "Search recent papers",
     "description": "Find recent arXiv or PubMed papers for a search query and return their public titles and abstracts. Judge relevance yourself from the abstracts; never invent missing ones. arXiv queries use arXiv search syntax, e.g. all:\"agent evaluation\".",
     "inputSchema": {"type": "object", "properties": {
         "query": {"type": "string", "minLength": 1, "maxLength": 1000},
         "source": {"type": "string", "enum": ["arxiv", "pubmed"], "default": "arxiv"},
         "days": {"type": "integer", "minimum": 0, "maximum": 3650, "default": 30,
                  "description": "Only papers from the last N days; 0 means no limit"},
         "limit": {"type": "integer", "minimum": 1, "maximum": 20, "default": 10}},
         "required": ["query"], "additionalProperties": False},
     "annotations": READ_ONLY},
    {"name": "get_papers", "title": "Get papers by link",
     "description": "Resolve up to 20 arXiv, PubMed or DOI links or ids to their public title and abstract. Unsupported links are reported, never scraped.",
     "inputSchema": {"type": "object", "properties": {
         "links": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 20}},
         "required": ["links"], "additionalProperties": False},
     "annotations": READ_ONLY},
    {"name": "my_radar", "title": "Your radar's latest picks",
     "description": "Read the latest (or a given day's) picks from your own Paper Radar, from the data/ folder next to radar.toml. Run `paper-radar run` to produce them.",
     "inputSchema": {"type": "object", "properties": {
         "config": _CONFIG,
         "day": {"type": "string", "description": "YYYY-MM-DD; default is the latest run"},
         "limit": {"type": "integer", "minimum": 1, "maximum": 200, "default": 20},
         "must_read_only": {"type": "boolean", "default": False}},
         "additionalProperties": False},
     "annotations": {**READ_ONLY, "openWorldHint": False}},
    {"name": "label_paper", "title": "Label a paper",
     "description": "Record whether a paper was relevant to the user, in data/labels.jsonl next to radar.toml. Labels feed `paper-radar calibrate`. Only call this when the user says so.",
     "inputSchema": {"type": "object", "properties": {
         "paper_id": {"type": "string", "description": "arXiv id, PubMed id or URL"},
         "relevant": {"type": "boolean"}, "config": _CONFIG},
         "required": ["paper_id", "relevant"], "additionalProperties": False},
     "annotations": {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False, "openWorldHint": False}},
]

HANDLERS: dict[str, Callable[..., dict[str, Any]]] = {
    "list_radars": list_radars, "radar_today": radar_today, "search_papers": search_papers,
    "get_papers": get_papers, "my_radar": my_radar, "label_paper": label_paper,
}


# --- protocol --------------------------------------------------------------------------


class Server:
    def __init__(self, handlers: dict[str, Callable[..., dict[str, Any]]] | None = None):
        self.handlers = handlers or HANDLERS

    def handle(self, message: Any) -> dict[str, Any] | None:
        if not isinstance(message, dict) or message.get("jsonrpc") != "2.0" or not isinstance(message.get("method"), str):
            return _error(message.get("id") if isinstance(message, dict) else None, -32600, "Invalid Request")
        method, msg_id, params = message["method"], message.get("id"), message.get("params") or {}
        if "id" not in message:  # a notification: never answered
            return None
        if method == "initialize":
            asked = params.get("protocolVersion") if isinstance(params, dict) else None
            version = asked if asked in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0]
            return _result(msg_id, {
                "protocolVersion": version,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "paper-radar", "title": "Paper Radar", "version": __version__},
                "instructions": INSTRUCTIONS,
            })
        if method == "ping":
            return _result(msg_id, {})
        if method == "tools/list":
            return _result(msg_id, {"tools": TOOLS})
        if method == "tools/call":
            return _result(msg_id, self.call(params))
        return _error(msg_id, -32601, f"Method not found: {method}")

    def call(self, params: Any) -> dict[str, Any]:
        if not isinstance(params, dict) or params.get("name") not in self.handlers:
            name = params.get("name") if isinstance(params, dict) else None
            return _tool_error(f"Unknown tool: {name}")
        arguments = params.get("arguments") or {}
        if not isinstance(arguments, dict):
            return _tool_error("arguments must be an object")
        try:
            data = self.handlers[params["name"]](**arguments)
        except TypeError as error:
            return _tool_error(f"Invalid arguments: {error}")
        except Exception as error:  # report every failure to the agent rather than crash the server
            return _tool_error(f"{type(error).__name__}: {error}")
        return {"content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False, indent=1)}],
                "structuredContent": data, "isError": False}


def _result(msg_id: Any, result: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def _error(msg_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}


def _tool_error(text: str) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": text}], "isError": True}


def serve(stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout, server: Server | None = None) -> int:
    server = server or Server()
    for line in stdin:
        if not line.strip():
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            reply: Any = _error(None, -32700, "Parse error")
        else:
            if isinstance(message, list):  # a batch (2025-03-26 and earlier)
                reply = [r for r in (server.handle(m) for m in message) if r is not None] or None
            else:
                reply = server.handle(message)
        if reply is not None:
            stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
            stdout.flush()
    return 0
