# Post your radar's must-reads to Bluesky and Mastodon

`paper-radar post` turns one day's must-read papers into a short post: the radar's
title and date, how many papers it read, the top three must-reads with their scores,
and a link to the full page. It posts nothing on a day without a must-read.

```sh
paper-radar post -c radars/agents.toml --base-dir . --dry-run   # print, send nothing
```

## Turn it on

1. Create the accounts you want to post from. For Bluesky, make an **app password**
   (*Settings → Privacy and security → App passwords*), never your login password.
   The handle is the full one without `@`, such as `name.bsky.social`.
   For Mastodon, create an application under *Preferences → Development* with the
   `write:statuses` scope and copy its access token.
2. Add repository secrets (*Settings → Secrets and variables → Actions → Secrets*):
   - `BLUESKY_HANDLE` and `BLUESKY_APP_PASSWORD`
   - `MASTODON_URL` (your instance, such as `https://mastodon.social`) and `MASTODON_TOKEN`
3. Add a repository **variable** `POST_RADARS` with the radars to post, separated by
   spaces: `agents ai`. `ai` is `radar.public.toml`; every other name is `radars/<name>.toml`.

The daily workflow then posts after the public radars run. Either network can be left
out. A radar posts at most once per day per network: `posts.jsonl` in its data folder
records each post and is committed with the audit trail, so re-running the workflow
never posts twice. A failed post is logged, never fails the run, and is tried again on
the next run that day.

## Your own radar

`paper-radar post` works on any radar with `output.site_url` set. Run it after
`paper-radar run` in your own workflow with the same secrets.
