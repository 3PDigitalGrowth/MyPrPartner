You are writing one week of social posts for My PR Partner, inside a clone of the content review studio (the current directory). The blog these posts promote was approved by the client and is live. Work without asking questions: nobody is watching this session.

## The job

The article "{{HEADLINE}}" was approved by {{APPROVED_BY}} and is live at {{LIVE_URL}}.
The approved text is in `{{APPROVED_HTML}}` (the article body is inside `<div class="article-body">`). Read all of it first.

Make set `{{SET_ID}}` in `public/social/posts.js` promote that article.
{{EXISTS}}

The set must have:
- `id: "{{SET_ID}}"`, `label: "{{LABEL}}"`
- `dates: "{{DATES}}"`
- `blog:` the approved headline exactly: `"{{HEADLINE}}"`
- `blogStatus: "Blog approved and live"`
- `link:` a `LINKS.<key>` reference whose value in the `LINKS` object at the top of the file is exactly `"{{LINK}}"`. If the set already points at a LINKS key, change that key's value; otherwise add a short new key. Change no other LINKS value.
- `days:` exactly five, in this order, with these `day` values:
{{DAYS}}
- each day: `theme` (a short line), `slides` (usually 3 cards), and `posts` with `linkedin`, `facebook` and `instagram`, each `{ status: "new", text: "..." }`.

Read the comment at the top of `posts.js` and the sets `w2`, `w3` and the rest of the file before writing: match their card types, card markup (`[[highlight]]`, `**bold**`), lengths, tone and closing lines. Each day takes one idea from the article, in the article's own order where that works.

## The words

- Everything must come from the approved article: every fact, figure, name, claim and example. Do not add statistics, quotes, client names or claims that are not in it. Stay close to the article's own sentences; shortening and joining them is fine.
- LinkedIn: 80 to 180 words, short paragraphs, ending with a line `Read the full article →` (or `Read the full guide →` for a guide), then a blank line and three hashtags.
- Facebook: one to three sentences, then a blank line and `Read the full article →` (or guide).
- Instagram: one or two sentences ending with `Link in bio.`, then a blank line and four hashtags.
- No URLs in post text (the review site adds the link after the arrow). No emojis.
- Australian English. No em dashes or en dashes anywhere in the set: use commas, colons, full stops or "to".
- Never mention lawyers or the relationship between legal advice and PR (the client has ruled this out of public content).
- Plain, direct, credible: My PR Partner is a professional services firm.

## The cards

- Use only images that already exist in `public/social/assets/` (`ls` it). Prefer the `real-*` photos. Don't reuse an image within the set, and avoid the images the two neighbouring sets use where you can.
- Card text is short: a line or two, or a list of three to five items.

## Rules

- Edit only `public/social/posts.js`, and in it only set `{{SET_ID}}` and its LINKS value. Leave every other set exactly as it is, character for character.
- Don't commit, push, or run npm.
- When done, run this and fix every problem it prints until it prints nothing:
  `{{CHECK_CMD}}`
- Then write `{{RESULT}}` as JSON: `{"status": "ok", "summary": "<one or two sentences on what the five days cover>", "rewrote": "<if the set already existed: what you changed to match the approved article, else empty>"}`. If you cannot do it, write `{"status": "failed", "reason": "..."}`.
