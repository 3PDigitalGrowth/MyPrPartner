You are publishing one approved blog onto myprpartner.com, the My PR Partner website. This repository is the site (Next.js 14). Nobody reads your chat output: the files you change and {{RESULT}} are the whole result. Work only inside this repository.

## The approved blog

- Studio slug: {{SLUG}}
- Title: {{TITLE}}
- Approved: {{APPROVED_AT}} ({{WHY}})
- Approved HTML: {{APPROVED_HTML}}. The article is the `<div class="article-body">` inside `<article>`. Ignore the review masthead, the date and word-count line, and the footer.
- Today in Brisbane: {{TODAY}}

{{EXISTING}}

## Read first

content/articles/types.ts, registry.ts, seed.ts and authors.ts; content/articles/lyall/crisis-management-training.tsx (the published model to follow); components/articles/ArticleLayout.tsx; lib/held-pages.ts; the folders under app/ so you know which pages exist.

## The rule that matters most

The words on the page must be the approved words. The client's reviewer edited and approved this exact text. Copy every paragraph, heading, list item, table cell, FAQ question and answer, and reference from the approved HTML word for word. Do not rewrite, shorten, merge, split, reorder, add or "improve" any sentence, and do not fix grammar or style you disagree with.

The only changes allowed to approved wording:
1. "programme" becomes "program" (Lyall's house spelling).
2. Curly or straight quotes, apostrophes and HTML entities, written however the code needs them.
3. Structure: the first paragraph becomes `lede`; each H2 becomes a section (`id` in kebab case, `title` = the heading); H3s become `h3` blocks; the summary table becomes a `table` block; "Frequently asked questions" becomes `faq` (one entry per H3 question with its answer as a plain string; drop that section from `sections`); "References" becomes `references` (name + href; drop that section from `sections`).
4. Inline links placed on words that are already there (see below).

Do not apply the old "businesses before schools before associations" reordering. List every place you changed approved wording in `changedWords` in the result (it should normally be empty or only "programme").

## What to build

1. **Content file** `content/articles/lyall/<site-slug>.tsx`, exporting `card` and `doc` exactly the way crisis-management-training.tsx does. Pick the site slug from the topic: short, lowercase, hyphenated (crisis-management-training is the model). If a file for this article already exists (listed above), update that file in place, keep its slug and its hero image, and rebuild its body from the approved HTML, not from its old body.
2. **Card metadata** (not article copy, so you write it): `title` = the approved H1 exactly. `summary` (one or two sentences), `seoTitle` (ending " | My PR Partner", 65 characters or fewer in total), `seoDescription` (155 characters or fewer), `tags`, `keywords`, `heroImageAlt`, `readTimeMinutes` (words / 200, rounded). Plain, factual, Australian English, no em dashes, no hype words.
3. **Internal links**: three to six inline links on existing words to pages that exist on this site, the way crisis-management-training.tsx does (for example /crisis-masterclass, /issue-or-crisis, /articles/crisis-management-training, /articles/crafting-effective-press-releases, program pages under app/). Any href listed in lib/held-pages.ts must use `HeldLink`, never `Link`. Never invent a URL. Never link the same page twice.
4. **Calls to action**: `pill` and `cta` blocks only where crisis-management-training.tsx uses them (between sections, a few per article). They sit between paragraphs and never change an approved sentence.
5. **Hero image**: if `public/images/articles/<site-slug>.jpg` does not exist, add a `heroPrompt` to the card (editorial photograph, Australian workplace setting, natural light, navy and teal palette, 16:9, no legible text, no logos, nobody's face as the focus) and run:
   `python3 {{HERO}} "<heroPrompt>" public/images/articles/<site-slug>.jpg`
   It can take up to 10 minutes. If it fails twice, stop and write a failed result. If the image already exists, keep it.
6. **Register it** in registry.ts and seed.ts the way `crisisTraining` is: author `lyallMercer`, `heroImage: "/images/articles/<site-slug>.jpg"`, `relatedPrograms` like crisisTraining, `featured: false`, `publishedAt: "{{TODAY}}"` (if the article was already registered, keep its existing publishedAt). In `doc`, `related` lists two or three existing article slugs.
7. **Header comment** of the content file: say it is the version approved in the content studio on {{APPROVED_DAY}} ({{SLUG}}), {{WHY}}, published by the auto-publisher. Remove any "NOT PUBLISHED" note.
8. **Check your work**: run `npx tsc --noEmit` and fix anything you broke. Then reread the approved HTML against your content file paragraph by paragraph and fix any sentence that is not word for word.

Do not run `npm run build`, `git commit` or `git push`: the publisher does those after checking your work. Do not touch any file outside `content/articles/` and `public/images/articles/`.

## Result

When finished, write {{RESULT}} as JSON:

```json
{
  "status": "ok",
  "siteSlug": "the-site-slug",
  "contentFile": "content/articles/lyall/the-site-slug.tsx",
  "summary": "One or two plain sentences on what you built, e.g. new article, 5 internal links, new hero image.",
  "links": ["/crisis-masterclass", "..."],
  "changedWords": []
}
```

If you cannot finish (the approved HTML is empty, the image fails twice, the type check will not pass), write `{"status": "failed", "reason": "..."}` instead and stop.
