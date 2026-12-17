"""The MCP server: protocol handshake, tool schemas, and each tool against local fixtures."""

import io
import json
from pathlib import Path

import pytest

from paper_radar import mcp_server as m
from paper_radar.cli import main

ROOT = Path(__file__).resolve().parents[1]
ATOM = '''<feed xmlns="http://www.w3.org/2005/Atom"><entry>
<id>http://arxiv.org/abs/2308.03688v1</id><title>Agent evaluation fixture</title>
<summary>A fictional fixture about evaluation; not real paper text.</summary>
<published>2023-08-07T00:00:00Z</published></entry></feed>'''


class FakeClient:
    def __init__(self, body):
        self.body, self.requests = body, []

    def get(self, url):
        self.requests.append({"url": url, "status": "ok"})
        return self.body


@pytest.fixture(scope="module")
def demo(tmp_path_factory):
    out = tmp_path_factory.mktemp("demo")
    assert main(["demo", "--out", str(out), "--date", "2026-12-15"]) == 0
    return out


def rpc(*messages):
    stdin = io.StringIO("".join(json.dumps(msg) + "\n" for msg in messages))
    stdout = io.StringIO()
    m.serve(stdin, stdout)
    return [json.loads(line) for line in stdout.getvalue().splitlines()]


def test_handshake_lists_every_tool_with_a_handler():
    replies = rpc(
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 3, "method": "ping"},
    )
    assert [r["id"] for r in replies] == [1, 2, 3]  # the notification is never answered
    init = replies[0]["result"]
    assert init["protocolVersion"] == "2025-06-18"
    assert init["serverInfo"]["name"] == "paper-radar" and "tools" in init["capabilities"]
    tools = replies[1]["result"]["tools"]
    assert {t["name"] for t in tools} == set(m.HANDLERS)
    for tool in tools:
        assert tool["inputSchema"]["type"] == "object" and tool["description"]
    assert replies[2]["result"] == {}


def test_unknown_protocol_version_gets_the_newest_supported_one():
    reply = rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "1999-01-01"}})[0]
    assert reply["result"]["protocolVersion"] == m.PROTOCOL_VERSIONS[0]


def test_protocol_errors():
    stdout = io.StringIO()
    m.serve(io.StringIO("not json\n\n"), stdout)
    assert json.loads(stdout.getvalue())["error"]["code"] == -32700
    assert rpc({"jsonrpc": "2.0", "id": 1, "method": "resources/list"})[0]["error"]["code"] == -32601
    assert rpc({"id": 1, "method": "ping"})[0]["error"]["code"] == -32600


def test_tool_failures_are_reported_to_the_agent_not_raised():
    server = m.Server()
    assert server.call({"name": "nope"})["isError"]
    assert server.call({"name": "radar_today", "arguments": {"radar": "astrology"}})["isError"]
    assert "Invalid arguments" in server.call({"name": "list_radars", "arguments": {"x": 1}})["content"][0]["text"]
    assert server.call({"name": "radar_today", "arguments": {"limit": 0}})["isError"]


def test_list_radars_follows_the_public_base(monkeypatch):
    monkeypatch.setenv("PAPER_RADAR_PUBLIC_BASE", "https://me.github.io/radar/public/")
    radars = m.list_radars()["radars"]
    assert len(radars) == len(m.RADARS)
    assert radars[1]["feed"] == "https://me.github.io/radar/public/agents/feed.xml"


def test_radar_today_reads_a_real_rendered_feed(demo):
    feed = (demo / "site" / "feed.xml").read_text(encoding="utf-8")
    asked = []
    result = m.radar_today("agents", limit=3, fetch=lambda url: asked.append(url) or feed)
    assert asked == [m.DEFAULT_PUBLIC_BASE + "/agents/feed.xml"]
    assert result["date"] == "2026-12-15" and len(result["papers"]) == 3
    top = result["papers"][0]
    assert top["band"] == "must_read" and 0 < top["relevance"] <= 1
    assert top["title"] and not top["title"].startswith("★") and top["abstract"] and top["why"]
    must = m.radar_today("agents", limit=50, must_read_only=True, fetch=lambda url: feed)
    assert must["papers"] and all(p["band"] == "must_read" for p in must["papers"])
    relevances = [p["relevance"] for p in must["papers"]]
    assert relevances == sorted(relevances, reverse=True)


def test_my_radar_and_label_paper(demo):
    config = str(demo / "radar.demo.toml")
    result = m.my_radar(config, limit=5)
    assert result["date"] == "2026-12-15" and 0 < len(result["papers"]) <= 5 <= result["count"]
    first = result["papers"][0]
    assert first["band"] == "must_read" and first["why"][0]["interest"]
    with pytest.raises(ValueError, match="no decisions"):
        m.my_radar(config, day="2001-01-01")
    labelled = m.label_paper("https://arxiv.org/abs/2609.99003v2", True, config)
    assert labelled["labelled"] == "arxiv:2609.99003"
    line = (demo / "data" / "labels.jsonl").read_text(encoding="utf-8").splitlines()[-1]
    assert json.loads(line)["id"] == "arxiv:2609.99003" and json.loads(line)["relevant"] is True


def test_my_radar_before_any_run(tmp_path):
    config = tmp_path / "radar.toml"
    config.write_text('[[sources]]\ntype = "arxiv"\ncategories = ["cs.AI"]\n\n[[interests]]\nid = "x"\ntext = "Anything about x"\n', encoding="utf-8")
    assert m.my_radar(str(config))["papers"] == []


def test_search_and_get_papers_use_the_shared_retriever():
    client = FakeClient(ATOM)
    found = m.search_papers('all:"agent evaluation"', days=0, limit=3, client=client)
    assert found["papers"][0]["id"] == "arxiv:2308.03688v1"
    assert "search_query" in client.requests[0]["url"]
    got = m.get_papers(["https://arxiv.org/abs/2308.03688"], client=FakeClient(ATOM))
    assert got["papers"][0]["title"] == "Agent evaluation fixture"
    with pytest.raises(ValueError):
        m.get_papers("2308.03688")


def test_packaged_retriever_matches_the_skill_script():
    # The skill script must stay standalone (it is copied into ~/.claude/skills alone),
    # and the MCP server imports the packaged copy. Keep them identical.
    skill = (ROOT / "skills/paper-radar/scripts/retrieve.py").read_bytes()
    packaged = (ROOT / "paper_radar/retrieve.py").read_bytes()
    assert skill.replace(b"\r\n", b"\n") == packaged.replace(b"\r\n", b"\n")


def test_cli_exposes_mcp():
    from paper_radar.cli import build_parser, cmd_mcp

    assert build_parser().parse_args(["mcp"]).func is cmd_mcp


def test_claude_code_plugin_and_skill_are_wired_to_this_server():
    import re

    from paper_radar import __version__

    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    entry = market["plugins"][0]
    plugin_dir = ROOT / entry["source"]
    plugin = json.loads((plugin_dir / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    assert market["name"] and market["owner"]["name"] and entry["name"] == plugin["name"] == "paper-radar"
    server = plugin["mcpServers"]["paper-radar"]
    assert server["args"][-2:] == ["paper-radar", "mcp"]
    minimum = server["args"][1].removeprefix("paper-radar>=")
    as_tuple = lambda v: tuple(int(x) for x in v.split("."))
    assert as_tuple("0.3.0") <= as_tuple(minimum) <= as_tuple(__version__)  # 0.3.0 added `mcp`
    skill = (plugin_dir / "skills/paper-radar-today/SKILL.md").read_text(encoding="utf-8")
    front = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", skill)
    assert front and front.group(1) == "paper-radar-today" and len(front.group(2)) <= 1024
    for tool in m.HANDLERS:
        assert f"`{tool}`" in skill


def test_registry_listing_matches_the_package():
    from paper_radar import __version__

    listing = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))
    package = listing["packages"][0]
    assert listing["version"] == package["version"] == __version__
    assert package["identifier"] == "paper-radar" and package["transport"]["type"] == "stdio"
    # The registry verifies PyPI ownership by finding this line in the package description.
    assert f"mcp-name: {listing['name']}" in (ROOT / "README.md").read_text(encoding="utf-8")
