# Auto-publisher: studio-approved blogs to myprpartner.com

Built 2 Dec 2026 on Alex's go. Before this, an approval in the content studio
(my-pr-partner-content-studio) only emailed Alex and Hannah, and someone built
the blog into this site by hand. Two approvals from 1 and 2 Dec sat unpublished
because nobody picked them up.

## What happens now

1. A reviewer approves a blog in the studio.
2. If the approval came through the personal link of someone on the studio's
   auto-publish list (`content/publish-settings.json` there, Lyall only at
   first), it is cleared. Anyone else's approval, or one made through the
   shared link, waits: the approval email carries a signed **Publish it**
   button for 3P, and the daily "Approved but not live" reminder repeats it.
3. Every 15 minutes the publisher on the VPS (`autopublish.py tick`) takes the
   oldest cleared blog with no `liveUrl` and:
   - refreshes its own clone of this repo (`/opt/data/mpp-autopublish/site`,
     `npm ci` only when the lockfile changes);
   - runs headless Claude Code (Opus, on the Claude subscription) with
     `agent_prompt.md`: build `content/articles/lyall/<slug>.tsx` from the
     approved HTML word for word, link it into the site, make the hero image
     through the Higgsfield proxy (`hero.py`), register it in `registry.ts`
     and `seed.ts`;
   - checks the agent's work: only `content/articles/` and
     `public/images/articles/` changed, the article is registered, the hero
     exists, at least 92% of the approved sentences appear word for word
     (`verbatim_report`), and `next build` passes;
   - commits and pushes to main (Vercel deploys), waits until
     `https://myprpartner.com/articles/<slug>` loads with the title, writes
     `liveUrl`, `publishedAt` and `publishedCommit` into the studio's
     `content/reviews.json`;
   - emails Alex and Hannah the link (with the word-for-word score and any
     sentences it could not match) and sends a Telegram.
4. A failure emails and Telegrams the reason, resets the clone and tries once
   more an hour later; after two failures it stops for that approval. A page
   that was pushed but is slow to load is only re-checked, never rebuilt.
5. A re-approval (new edits) drops `liveUrl` in the studio, so the page is
   rebuilt from the new text the same way.

At most four blogs a day. One at a time (lock file).

## Social posts follow the blog (since 3 Dec 2026)

Alex: "the social posts just need to be generated once the blog is approved and
sent to hannah". Before this, a week's posts sat behind a hand-written
`socialHeld` note in the studio's `content/review-weeks.json` that nothing ever
cleared.

Every tick, after the blog step, the publisher looks for a week in
`review-weeks.json` whose blog is approved and live (`liveUrl` in
`reviews.json`) but has no `socialSet`. For each one (two a tick):

1. Refresh its clone of the studio (`/opt/data/mpp-autopublish/studio`).
2. Headless Claude Code (`social_prompt.md`) writes the week's set in
   `public/social/posts.js` from the approved article: five days, three cards a
   day, a LinkedIn, Facebook and Instagram post each, every claim taken from the
   article, linked to the live URL. A set already written from the draft (the
   `wN` in `socialHeld`) is rewritten against the approved text instead.
3. `social_check.js` checks it: the dates and day names, the approved headline,
   the live link, images that exist, closing lines, lengths, no dashes, no
   lawyers (Lyall's rule), every post `status: "new"`, and every other set in
   the file unchanged. Only `posts.js` may change.
4. `review-weeks.json` gets `socialSet`, `socialHeld` goes, and the studio is
   pushed (Vercel deploys it).
5. Hannah and Alex get an email with all 15 posts, ready to schedule, with the
   live link after each arrow, plus the review page (`/social#wN`) where Lyall,
   Barbara and Mark see them. Telegram too.

Dates: the week the plan names (`weekOf`), unless that week has started or
another set on the plan already holds it; then the next free Monday to Friday,
skipping the Christmas to New Year weeks. The email says why it moved. A failure
emails the reason and retries once an hour later.

`python3 autopublish.py social [<studio-slug>] [--dry-run]` runs this step now.

## Commands (on the VPS, as hermes)

```bash
cd /opt/data/tools/mpp_autopublish
export HOME=/opt/data/home
python3 autopublish.py status                  # approved, held, live, failed
python3 autopublish.py publish <studio-slug> --ok   # publish a held one now, on 3P's say-so
python3 autopublish.py publish <studio-slug> --force # rebuild a live one, reset attempts
python3 autopublish.py pause "reason"          # stops the cron runs
python3 autopublish.py resume
python3 autopublish.py verbatim <approved.html> <content.tsx>
python3 autopublish.py notify <studio-slug>         # resend the Live email and Telegram
python3 autopublish.py social [<studio-slug>] [--dry-run]  # write a live blog's social set now
```

The page title it checks for is the `<h1>` of the approved HTML, not the
title in the studio's `content/articles.json`: reviewers can edit the headline
(Mark did on the plan blog, 2 Dec 2026), and that list is not updated.

Every request carries a `User-Agent`. Resend sits behind Cloudflare, which
answers Python's default agent with `403 error code: 1010`; on 3 Dec 2026 that
silently dropped the first three Live emails.

Run logs: `/opt/data/mpp-autopublish/runs/<time>-<slug>/` (prompt, agent log,
result.json, verbatim.json, build.log). Main log:
`/opt/data/logs/mpp-autopublish.log`. State: `/opt/data/mpp-autopublish/state.json`.

## Deploy

Source lives here; the live copy is `/opt/data/tools/mpp_autopublish/` in the
hermes container. Copy the five files (`autopublish.py`, `hero.py`,
`agent_prompt.md`, `social_prompt.md`, `social_check.js`) across with
`~/.claude/tools/vps_put.py` to `/docker/hermes-agent-hlwg/data/tools/mpp_autopublish/`
and `chown hermes:hermes`. Host cron: `/etc/cron.d/mpp_autopublish` (every 15
minutes, through `agent_cron_wrap.sh` and `flock`):

```
*/15 * * * * root /usr/local/bin/agent_cron_wrap.sh mpp_autopublish /usr/bin/flock -n -E 0 /run/mpp_autopublish.lock /usr/bin/docker exec -u hermes hermes-agent-hlwg-hermes-agent-1 bash -lc "export HOME=/opt/data/home; cd /opt/data/tools/mpp_autopublish && python3 autopublish.py tick" >> /var/log/mpp_autopublish.log 2>&1
```

The file must end with a newline. Without one, cron ignores the whole file
("Missing newline before EOF" in syslog): the first install on 2 Dec 2026 never
ran until it was fixed at 8:10am on 3 Dec. Check with
`grep mpp_autopublish /var/log/syslog` and the heartbeat line in G.Ads-Agent
`logs/cron_heartbeats.jsonl`.

## Who publishes by itself

Edit `content/publish-settings.json` in the studio repo (`autoPublishApprovers`,
names as in `content/reviewers.json`). Approvals only carry a name when the
reviewer used their personal link (`/r/<token>`); the shared link never
publishes by itself.
