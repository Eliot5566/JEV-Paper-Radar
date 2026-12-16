"""Daily posts to Bluesky and Mastodon: text limits, link facets, and never posting twice."""

import json

import pytest

from paper_radar import social
from paper_radar.cli import main
from paper_radar.config import load_config

ENV = {"BLUESKY_HANDLE": "radar.bsky.social", "BLUESKY_APP_PASSWORD": "app-pass",
       "MASTODON_URL": "https://mastodon.example/", "MASTODON_TOKEN": "tok"}


class Poster:
    def __init__(self, fail=None):
        self.calls, self.fail = [], fail

    def __call__(self, url, payload, headers=None, **_):
        self.calls.append((url, payload, headers or {}))
        if self.fail and self.fail in url:
            raise OSError("boom")
        if url.endswith("createSession"):
            return {"did": "did:plc:abc", "accessJwt": "jwt"}
        if url.endswith("createRecord"):
            return {"uri": "at://did:plc:abc/app.bsky.feed.post/1"}
        return {"url": "https://mastodon.example/@radar/1"}


@pytest.fixture
def radar(tmp_path):
    assert main(["demo", "--out", str(tmp_path), "--date", "2026-12-15"]) == 0
    config = load_config(tmp_path / "radar.demo.toml")
    config.output.site_url = "https://eliot5566.github.io/paper-radar/public/agents/"
    return config


def test_compose_fits_every_network_and_ends_with_the_link(radar):
    decisions = social.Store(radar.data_path).load_decisions("2026-12-15")
    for limit in social.LIMITS.values():
        text = social.compose(radar, "2026-12-15", decisions, limit)
        assert text and len(text) <= limit
        assert text.endswith(radar.output.site_url) and "must-read" in text
        assert text.count("\n• ") >= 1


def test_compose_skips_a_day_without_must_reads(radar):
    decisions = social.Store(radar.data_path).load_decisions("2026-12-15")
    for d in decisions:
        d.band = "maybe"
    assert social.compose(radar, "2026-12-15", decisions, 300) is None


def test_bluesky_link_facet_uses_utf8_byte_offsets():
    url = "https://example.org/x"
    text = f"Radar · día\n{url}"
    facet = social._link_facets(text, url)[0]
    raw = text.encode("utf-8")
    assert raw[facet["index"]["byteStart"]:facet["index"]["byteEnd"]].decode() == url


def test_posts_once_per_day_per_network(radar):
    poster = Poster()
    sent = social.post_day(radar, env=ENV, poster=poster, log=lambda _: None)
    assert sent == ["bluesky", "mastodon"]
    session, record, status = poster.calls
    assert session[1] == {"identifier": "radar.bsky.social", "password": "app-pass"}
    assert record[2]["Authorization"] == "Bearer jwt" and record[1]["repo"] == "did:plc:abc"
    assert record[1]["record"]["facets"][0]["features"][0]["uri"] == radar.output.site_url
    assert status[0] == "https://mastodon.example/api/v1/statuses" and status[2]["Authorization"] == "Bearer tok"
    log = [json.loads(line) for line in (radar.data_path / "posts.jsonl").read_text().splitlines()]
    assert [r["network"] for r in log] == ["bluesky", "mastodon"] and log[0]["day"] == "2026-12-15"

    again = Poster()
    assert social.post_day(radar, env=ENV, poster=again, log=lambda _: None) == []
    assert again.calls == []


def test_unconfigured_networks_and_failures_are_skipped(radar):
    assert social.post_day(radar, env={}, poster=Poster(), log=lambda _: None) == []
    messages = []
    sent = social.post_day(radar, env=ENV, poster=Poster(fail="bsky"), log=messages.append)
    assert sent == ["mastodon"] and any("bluesky post failed" in m for m in messages)
    # The failed network is not recorded, so the next run tries it again.
    assert social.post_day(radar, env=ENV, poster=Poster(), log=lambda _: None) == ["bluesky"]


def test_dry_run_prints_and_sends_nothing(radar):
    messages, poster = [], Poster()
    assert social.post_day(radar, env=ENV, dry_run=True, poster=poster, log=messages.append) == []
    assert poster.calls == [] and any(m.startswith("--- bluesky") for m in messages)
    assert not (radar.data_path / "posts.jsonl").exists()


def test_bluesky_credentials_are_trimmed():
    poster = Poster()
    env = {"BLUESKY_HANDLE": " @radar.bsky.social \n", "BLUESKY_APP_PASSWORD": "app-pass\n"}
    social.post_bluesky("hi", "", env, poster)
    assert poster.calls[0][1] == {"identifier": "radar.bsky.social", "password": "app-pass"}


def test_a_refused_bluesky_login_says_what_to_check():
    import io
    import urllib.error

    def refuse(url, payload, headers=None, **_):
        raise urllib.error.HTTPError(url, 401, "Unauthorized", {}, io.BytesIO(b""))

    with pytest.raises(RuntimeError, match="app password"):
        social.post_bluesky("hi", "", {"BLUESKY_HANDLE": "x.bsky.social", "BLUESKY_APP_PASSWORD": "p"}, refuse)
