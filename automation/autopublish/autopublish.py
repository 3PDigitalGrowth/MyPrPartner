#!/usr/bin/env python3
"""Publish studio-approved blogs to myprpartner.com (Alex, 2 Dec 2026).

The content studio (3PDigitalGrowth/my-pr-partner-content-studio) records each
blog approval in content/reviews.json. Until now a person built every approved
blog into this site by hand. This job does it:

  tick       every 15 minutes from host cron: find one approved blog with no
             liveUrl that is cleared to publish, and publish it
  publish    publish one blog now: `publish <studio slug> [--ok]`
  status     what is approved, held, published or failed
  pause / resume   stop and start the cron runs (PAUSED file)

Cleared to publish means one of:
  - approved through the personal link of a reviewer named in the studio's
    content/publish-settings.json (autoPublishApprovers), or
  - 3P pressed "Publish it" in the approval email (publishOkAt in reviews.json,
    later than the approval), or `publish <slug> --ok` was run here.

Publishing one blog:
  1. fresh clone of this repo at /opt/data/mpp-autopublish/site (npm ci when the
     lockfile changes)
  2. headless Claude Code (subscription, Opus) builds the page from the approved
     HTML, following content/articles/lyall/*.tsx, makes the hero image through
     the Higgsfield proxy and registers the article (agent_prompt.md)
  3. checks: only content/articles/ and public/images/articles/ changed, the
     approved wording is there word for word (verbatim_report), `next build`
     passes
  4. commit and push to main; Vercel deploys myprpartner.com
  5. wait until the page loads with its title, then write liveUrl (plus
     publishedAt and publishedCommit) into the studio's reviews.json
  6. email Alex and Hannah the link (Resend, same sender as the studio) and
     Telegram Alex. On any failure: email and Telegram why, reset the clone.

Two attempts per approval, then it stops and says so. At most DAILY_CAP blogs a
day. A re-approval (new edits) drops liveUrl in the studio, so the page is
updated the same way.

Social posts (Alex, 3 Dec 2026: "the social posts just need to be generated
once the blog is approved and sent to hannah"). Every tick also looks for a week
in the studio's content/review-weeks.json whose blog is approved and live but
has no socialSet. For each (two a tick at most):
  1. clone of the studio at /opt/data/mpp-autopublish/studio
  2. headless Claude Code writes the week's set in public/social/posts.js from
     the approved article (social_prompt.md), or rewrites a set written from
     the draft, linking the live URL
  3. checks (social_check.js): five days, three platforms, dates, headline,
     link, images exist, no dashes, nothing else in the file changed
  4. sets socialSet in review-weeks.json, commits and pushes the studio
  5. emails Hannah and Alex the 15 posts and the review page link
Dates: the week the plan names, or the next Monday-to-Friday no other set holds
(skipping the Christmas to New Year weeks).
  social [<studio slug>] [--dry-run]   run that step now
"""
from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from zoneinfo import ZoneInfo

TOOL = Path(__file__).resolve().parent
DATA = Path(os.environ.get("MPP_AP_DATA", "/opt/data/mpp-autopublish"))
SITE = DATA / "site"
STUDIO = DATA / "studio"
RUNS = DATA / "runs"
STATE = DATA / "state.json"
PAUSE = DATA / "PAUSED"
LOCK = DATA / "lock"
LOG = Path(os.environ.get("MPP_AP_LOG", "/opt/data/logs/mpp-autopublish.log"))

STUDIO_REPO = "3PDigitalGrowth/my-pr-partner-content-studio"
SITE_REPO = "3PDigitalGrowth/MyPrPartner"
SITE_URL = "https://myprpartner.com"
STUDIO_URL = "https://my-pr-partner-content-studio.vercel.app"
MODEL = os.environ.get("MPP_AP_MODEL", "claude-opus-5-5")
BRISBANE = ZoneInfo("Australia/Brisbane")

MAX_ATTEMPTS = 2
RETRY_AFTER_MIN = 60
DAILY_CAP = 4
VERBATIM_MIN = 0.92
ALLOWED_PATHS = ("content/articles/", "public/images/articles/")
REQUIRED_PATHS = ("content/articles/registry.ts", "content/articles/seed.ts")
TOKEN_KEYS = ("CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_OAUTH_TOKEN_2", "CLAUDE_CODE_OAUTH_TOKEN_3")
LIMIT_MARKS = ("usage limit", "limit reached", "rate_limit_error", "hit your limit", "weekly limit",
               "you've hit your", "credit balance is too low")
FROM = "My PR Partner Studio <studio@3pdigital.com.au>"
TO = ["alex@3pdigital.com.au", "hannah@3pdigital.com.au"]
COMMIT_NAME = "3PDigitalGrowth"
COMMIT_EMAIL = "alex@3pdigital.com.au"
# The shared ~/.npm cache holds root-owned files, so npm run as hermes fails there; this job keeps its own.
NPM_ENV = {**os.environ, "HOME": "/opt/data/home", "npm_config_cache": str(DATA / "npm-cache"),
           "NEXT_TELEMETRY_DISABLED": "1"}


# ── plumbing ────────────────────────────────────────────────────────────────

def log(msg: str) -> None:
    line = f"{dt.datetime.now(BRISBANE):%Y-%m-%d %H:%M:%S} {msg}"
    print(line, flush=True)
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


def load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    for f in ("/opt/data/.hermes/.env", "/opt/data/.env"):  # the second wins, like the other agents
        try:
            for raw in Path(f).read_text().splitlines():
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.removeprefix("export ").strip()
                env[k] = v.strip().strip('"').strip("'")
        except OSError:
            pass
    return {**env, **{k: v for k, v in os.environ.items() if k not in env}}


ENV = load_env()


def mask(text: str) -> str:
    for key in ("GITHUB_TOKEN", "RESEND_API_KEY", "HF_IMAGE_PROXY_TOKEN", "TELEGRAM_BOT_TOKEN", *TOKEN_KEYS):
        val = ENV.get(key)
        if val and len(val) > 8:
            text = text.replace(val, "***")
    return text


def http(method: str, url: str, *, headers: dict | None = None, body: bytes | None = None,
         timeout: int = 60) -> tuple[int, bytes]:
    # Resend sits behind Cloudflare, which refuses Python's default user agent (error 1010).
    headers = {"User-Agent": "mpp-autopublish/1.0", **(headers or {})}
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def gh(method: str, path: str, payload: dict | None = None) -> tuple[int, dict]:
    headers = {"Authorization": f"Bearer {ENV['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json",
               "User-Agent": "mpp-autopublish"}
    body = json.dumps(payload).encode() if payload is not None else None
    if body:
        headers["Content-Type"] = "application/json"
    code, raw = http(method, f"https://api.github.com{path}", headers=headers, body=body)
    try:
        return code, json.loads(raw or b"{}")
    except ValueError:
        return code, {"raw": raw[:300].decode(errors="replace")}


def gh_file(repo: str, path: str) -> tuple[str, str] | None:
    code, data = gh("GET", f"/repos/{repo}/contents/{path}?ref=main")
    if code == 404:
        return None
    if code != 200 or "content" not in data:
        raise RuntimeError(f"GitHub read {repo}/{path} failed: {code} {str(data)[:200]}")
    import base64
    return base64.b64decode(data["content"]).decode(), data["sha"]


def gh_put(repo: str, path: str, text: str, sha: str, message: str) -> bool:
    import base64
    code, data = gh("PUT", f"/repos/{repo}/contents/{path}", {
        "message": message, "content": base64.b64encode(text.encode()).decode(), "sha": sha, "branch": "main"})
    if code in (200, 201):
        return True
    if code == 409:
        return False
    raise RuntimeError(f"GitHub write {repo}/{path} failed: {code} {str(data)[:200]}")


def run_rc(cmd: list[str], *, cwd: Path | None = None, timeout: int = 900,
           env: dict | None = None) -> tuple[int, str]:
    res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                         env=env or {**os.environ, "HOME": os.environ.get("HOME", "/opt/data/home")})
    return res.returncode, mask((res.stdout or "") + (res.stderr or ""))


def run(cmd: list[str], *, cwd: Path | None = None, timeout: int = 900, check: bool = True,
        env: dict | None = None) -> str:
    rc, out = run_rc(cmd, cwd=cwd, timeout=timeout, env=env)
    if check and rc != 0:
        raise RuntimeError(f"`{' '.join(cmd[:3])}` failed (exit {rc}):\n{out[-2500:]}")
    return out


def load_state() -> dict:
    try:
        return json.loads(STATE.read_text())
    except (OSError, ValueError):
        return {}


def save_state(state: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2) + "\n")
    tmp.replace(STATE)


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def brisbane(iso: str, fmt: str = "%-d %b %Y, %-I:%M%p") -> str:
    try:
        stamp = dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(BRISBANE)
        return stamp.strftime(fmt).replace("AM", "am").replace("PM", "pm")
    except ValueError:
        return iso


# ── notifications ───────────────────────────────────────────────────────────

def email(subject: str, html_body: str) -> None:
    key = ENV.get("RESEND_API_KEY")
    if not key:
        log("email skipped: no RESEND_API_KEY")
        return
    to = [a.strip() for a in (ENV.get("MPP_AP_TO") or "").split(",") if "@" in a] or TO
    payload = {"from": FROM, "to": to, "reply_to": "alex@3pdigital.com.au", "subject": f"[My PR Partner] {subject}",
               "html": ('<div style="font-family:Arial,sans-serif;max-width:640px;margin:0 auto;color:#1f2937;'
                        'line-height:1.6"><p style="font-size:12px;text-transform:uppercase;letter-spacing:.12em;'
                        'color:#5b7ea1">My PR Partner auto-publisher</p>' + html_body + "</div>")}
    code, raw = http("POST", "https://api.resend.com/emails", body=json.dumps(payload).encode(),
                     headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    if code >= 300:
        log(f"email failed: {code} {raw[:200]!r}")


def telegram(text: str) -> None:
    tok, chat = ENV.get("TELEGRAM_BOT_TOKEN"), ENV.get("TELEGRAM_HOME_CHANNEL")
    if not tok or not chat:
        return
    http("POST", f"https://api.telegram.org/bot{tok}/sendMessage",
         body=json.dumps({"chat_id": chat, "text": text[:3500], "disable_web_page_preview": True}).encode(),
         headers={"Content-Type": "application/json"}, timeout=20)


def esc(text: str) -> str:
    return html.escape(text, quote=True)


# ── studio ──────────────────────────────────────────────────────────────────

def studio() -> tuple[dict, str, list[str], dict]:
    """(reviews, reviews sha, auto-publish approvers lowercased, studio slug -> title)."""
    got = gh_file(STUDIO_REPO, "content/reviews.json")
    if not got:
        raise RuntimeError("studio content/reviews.json is missing")
    reviews, sha = json.loads(got[0]), got[1]
    settings = gh_file(STUDIO_REPO, "content/publish-settings.json")
    approvers = [a.strip().lower() for a in (json.loads(settings[0]).get("autoPublishApprovers") or [])] if settings else []
    arts = gh_file(STUDIO_REPO, "content/articles.json")
    titles = {a["slug"]: a.get("title", a["slug"]) for a in (json.loads(arts[0]) if arts else [])}
    return reviews, sha, approvers, titles


def cleared(rec: dict, approvers: list[str]) -> str | None:
    """Why this approval may go live without a person, or None."""
    if rec.get("status") != "approved" or not rec.get("approvedAt") or rec.get("liveUrl"):
        return None
    by = (rec.get("reviewedBy") or "").strip()
    if by and by.lower() in approvers:
        return f"approved by {by}"
    ok = rec.get("publishOkAt")
    if ok and ok >= rec["approvedAt"]:
        return f"approved by {by or 'the shared studio link'}, publish OK'd by {rec.get('publishOkBy') or '3P'}"
    return None


def record_live(slug: str, approved_at: str, live_url: str, commit: str) -> bool:
    for _ in range(4):
        got = gh_file(STUDIO_REPO, "content/reviews.json")
        if not got:
            return False
        reviews = json.loads(got[0])
        rec = reviews.get(slug) or {}
        if rec.get("approvedAt") != approved_at:
            log(f"{slug}: approval changed while publishing; liveUrl not written")
            return False
        rec.update({"liveUrl": live_url, "publishedAt": now_iso(), "publishedCommit": commit})
        reviews[slug] = rec
        if gh_put(STUDIO_REPO, "content/reviews.json", json.dumps(reviews, indent=2) + "\n", got[1],
                  f'review: "{slug}" is live at {live_url} (auto-publisher)'):
            return True
        time.sleep(3)
    return False


# ── the site clone ──────────────────────────────────────────────────────────

def repo_url() -> str:
    return f"https://x-access-token:{ENV['GITHUB_TOKEN']}@github.com/{SITE_REPO}.git"


def prepare_site() -> None:
    if not (SITE / ".git").exists():
        SITE.parent.mkdir(parents=True, exist_ok=True)
        run(["git", "clone", "--depth", "50", repo_url(), str(SITE)], timeout=600)
    run(["git", "remote", "set-url", "origin", repo_url()], cwd=SITE)
    run(["git", "fetch", "--depth", "50", "origin", "main"], cwd=SITE, timeout=300)
    run(["git", "checkout", "-q", "-B", "main", "origin/main"], cwd=SITE)
    run(["git", "reset", "-q", "--hard", "origin/main"], cwd=SITE)
    run(["git", "clean", "-q", "-fd", "-e", "node_modules", "-e", ".next"], cwd=SITE)
    run(["git", "config", "user.name", COMMIT_NAME], cwd=SITE)
    run(["git", "config", "user.email", COMMIT_EMAIL], cwd=SITE)
    lock_hash = hashlib.sha256((SITE / "package-lock.json").read_bytes()).hexdigest()
    stamp = DATA / "npm-lock.sha256"
    if not (SITE / "node_modules").exists() or not stamp.exists() or stamp.read_text().strip() != lock_hash:
        # npm install, as Vercel does: the lockfile is not always in step with package.json, so npm ci
        # refuses it (2 Dec 2026: picomatch). Any change npm makes to the lockfile is thrown away.
        log("npm install (lockfile changed or no node_modules)")
        run(["npm", "install", "--no-audit", "--no-fund"], cwd=SITE, timeout=1500, env=NPM_ENV)
        run(["git", "checkout", "-q", "--", "package.json", "package-lock.json"], cwd=SITE)
        stamp.write_text(lock_hash)


def reset_site() -> None:
    try:
        run(["git", "reset", "-q", "--hard", "origin/main"], cwd=SITE, check=False)
        run(["git", "clean", "-q", "-fd", "-e", "node_modules", "-e", ".next"], cwd=SITE, check=False)
    except Exception:  # noqa: BLE001
        pass


def existing_files(slug: str) -> list[str]:
    hits = []
    for f in sorted((SITE / "content/articles").rglob("*.tsx")):
        if slug in f.read_text(errors="replace"):
            hits.append(str(f.relative_to(SITE)))
    return hits


# ── Claude ──────────────────────────────────────────────────────────────────

def tokens() -> list[str]:
    return [ENV[k] for k in TOKEN_KEYS if ENV.get(k)]


def run_agent(prompt: str, log_path: Path, cwd: Path = SITE) -> None:
    toks = tokens()
    if not toks:
        raise RuntimeError("no Claude subscription token on the VPS (CLAUDE_CODE_OAUTH_TOKEN in /opt/data/.env)")
    base = {k: v for k, v in NPM_ENV.items() if not k.startswith("ANTHROPIC_") and k not in TOKEN_KEYS}
    for n, tok in enumerate(toks, 1):
        env = {**base, "CLAUDE_CODE_OAUTH_TOKEN": tok}
        cmd = ["claude", "-p", prompt, "--model", MODEL, "--dangerously-skip-permissions", "--max-turns", "250"]
        with log_path.open("w") as fh:
            try:
                rc = subprocess.run(cmd, cwd=cwd, stdout=fh, stderr=subprocess.STDOUT, env=env,
                                    timeout=75 * 60).returncode
            except subprocess.TimeoutExpired:
                raise RuntimeError(f"the build agent ran past 75 minutes (log {log_path})")
        if rc == 0:
            return
        tail = log_path.read_text(errors="replace")[-3000:].lower()
        if any(m in tail for m in LIMIT_MARKS):
            log(f"Claude account {n} is at its usage limit; trying the next")
            continue
        raise RuntimeError(f"the build agent stopped with exit {rc} (log {log_path})")
    raise RuntimeError("every Claude account on the VPS is at its usage limit")


def build_prompt(slug: str, title: str, rec: dict, why: str, run_dir: Path, existing: list[str]) -> str:
    today = dt.datetime.now(BRISBANE).date().isoformat()
    if existing:
        note = ("Files in this repo that already mention this studio slug (update the content file in place, "
                "keep its slug and hero image, and rebuild its body from the approved HTML, not from its old body):\n"
                + "\n".join(f"- {f}" for f in existing))
    else:
        note = "No file in this repo mentions this studio slug yet: it is a new article."
    values = {
        "SLUG": slug, "TITLE": title, "APPROVED_AT": brisbane(rec["approvedAt"]), "WHY": why,
        "APPROVED_DAY": brisbane(rec["approvedAt"], "%-d %b %Y"), "TODAY": today,
        "APPROVED_HTML": str(run_dir / "approved.html"), "RESULT": str(run_dir / "result.json"),
        "HERO": str(TOOL / "hero.py"), "EXISTING": note,
    }
    text = (TOOL / "agent_prompt.md").read_text()
    for k, v in values.items():
        text = text.replace("{{" + k + "}}", v)
    return text


# ── checks ──────────────────────────────────────────────────────────────────

class _Blocks(HTMLParser):
    """Text of each block element inside <div class="article-body">."""
    BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "td", "th", "blockquote", "figcaption"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.in_body = False
        self.blocks: list[str] = []
        self.buf: list[str] | None = None

    def handle_starttag(self, tag, attrs):
        cls = dict(attrs).get("class") or ""
        if tag == "div" and "article-body" in cls.split():
            self.in_body = True
            self.depth = 0
        if self.in_body:
            if tag == "div":
                self.depth += 1
            if tag in self.BLOCK:
                self.buf = []

    def handle_endtag(self, tag):
        if not self.in_body:
            return
        if tag in self.BLOCK and self.buf is not None:
            text = "".join(self.buf).strip()
            if text:
                self.blocks.append(text)
            self.buf = None
        if tag == "div":
            self.depth -= 1
            if self.depth <= 0:
                self.in_body = False

    def handle_data(self, data):
        if self.in_body and self.buf is not None:
            self.buf.append(data)


def norm(text: str) -> str:
    text = html.unescape(text)
    for a, b in (("‘", "'"), ("’", "'"), ("“", '"'), ("”", '"'), (" ", " "),
                 ("–", "-"), ("—", "-"), ("&nbsp;", " ")):
        text = text.replace(a, b)
    text = re.sub(r"programme", "program", text, flags=re.I)
    return re.sub(r"\s+", " ", text).strip().lower()


def sentences(block: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z\"'(])", html.unescape(block))
    return [p.strip() for p in parts if len(p.strip()) >= 20]


def source_text(path: Path) -> str:
    """The content file as plain words: JSX tags and string escapes removed."""
    raw = path.read_text(errors="replace")
    raw = raw.replace('{" "}', " ").replace("{' '}", " ")
    raw = re.sub(r"</?(?:Link|HeldLink|a|strong|em|b|i|span)\b[^>]*>", "", raw)
    raw = raw.replace('\\"', '"').replace("\\'", "'").replace("\\n", " ")
    raw = re.sub(r'"\s*\+\s*"', "", raw)
    # JSX drops the line break between </Link> and the comma that follows it, so the page has no space there.
    raw = re.sub(r"\s+([,.;:!?)])", r"\1", raw)
    return norm(raw)


def verbatim_report(approved_html: str, content_file: Path) -> tuple[float, list[str]]:
    parser = _Blocks()
    parser.feed(approved_html)
    have = source_text(content_file)
    # Not article copy: the FAQ and References headings become the faq/references fields, and some drafts
    # carry the FAQ schema as text.
    skip = {"frequently asked questions", "references"}
    blocks = [b for b in parser.blocks
              if norm(b) not in skip and "FAQ_SCHEMA_JSON" not in b and not b.lstrip().startswith("{")]
    want = [s for b in blocks for s in sentences(b)]
    if not want:
        return 0.0, ["no article text found in the approved HTML"]
    missing = []
    for s in want:
        n = norm(s).rstrip(".!?:;")
        if n not in have:
            missing.append(s)
    return 1 - len(missing) / len(want), missing


def changed_paths() -> list[str]:
    out = run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=SITE)
    paths = []
    for line in out.splitlines():
        p = line[3:].strip()
        if " -> " in p:
            p = p.split(" -> ", 1)[1]
        paths.append(p.strip('"'))
    return paths


def wait_live(url: str, title: str, minutes: int = 20) -> None:
    want = norm(title)
    deadline = time.time() + minutes * 60
    last = ""
    while time.time() < deadline:
        code, raw = http("GET", f"{url}?v={int(time.time())}", headers={"User-Agent": "mpp-autopublish"}, timeout=30)
        if code == 200 and want in norm(raw.decode(errors="replace")):
            return
        last = f"HTTP {code}"
        time.sleep(30)
    raise RuntimeError(f"{url} did not load with its title within {minutes} minutes ({last}). The commit is on "
                       f"main, so check the Vercel deployment for myprpartner.com.")


# ── publish one ─────────────────────────────────────────────────────────────

def approved_headline(approved_html: str) -> str:
    """The headline as approved. Reviewers can edit it, so the studio's article list can be stale."""
    m = re.search(r"<h1[^>]*>(.*?)</h1>", approved_html, re.S | re.I)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))).strip() if m else ""


def finish(slug: str, rec: dict, state: dict, *, minutes: int) -> None:
    """The page is pushed: wait for it to load, record liveUrl, tell Alex and Hannah."""
    st = state[slug]
    title, live_url, commit = st["title"], st["liveUrl"], st["commit"]
    wait_live(live_url, title, minutes=minutes)
    written = record_live(slug, rec["approvedAt"], live_url, commit)
    st.update({"status": "published", "at": now_iso(), "error": None, "studioUpdated": written})
    save_state(state)
    log(f"{slug}: live at {live_url} (commit {commit[:8]})")
    live_notice(slug, rec, st)


def live_notice(slug: str, rec: dict, st: dict) -> None:
    title, live_url, commit, written = st["title"], st["liveUrl"], st["commit"], st.get("studioUpdated")
    misses = "".join(f"<li>{esc(m)}</li>" for m in st.get("missing") or [])
    changed = "".join(f"<li>{esc(str(c))}</li>" for c in st.get("changedWords") or [])
    email(f"Live: {title}", (
        f'<h1 style="font-size:22px;color:#103f6b">{esc(title)}</h1>'
        f'<p>Live on myprpartner.com: <a href="{live_url}">{live_url}</a></p>'
        f"<p>Approved {esc(brisbane(rec['approvedAt']))}, {esc(st.get('why', ''))}.</p>"
        f"<p>{esc(st.get('summary') or '')}</p>"
        f"<p><strong>Word-for-word check:</strong> {st.get('score', 0):.0%} of the approved sentences are on the "
        f"page as approved.</p>"
        + (f"<p>Sentences not found word for word (usually a link or a quote mark, worth a glance):</p>"
           f"<ul>{misses}</ul>" if misses else "")
        + (f"<p>Wording the builder changed:</p><ul>{changed}</ul>" if changed else "")
        + f'<p style="font-size:13px"><a href="https://github.com/{SITE_REPO}/commit/{commit}">The commit</a>'
        + ("" if written else " &middot; <strong>liveUrl was not written to the studio; add it by hand.</strong>")
        + "</p>"))
    telegram(f"[My PR Partner] Live: {title}\n{live_url}")


def publish(slug: str, rec: dict, why: str, title: str, state: dict, *, dry: bool = False) -> None:
    if dry:
        state = {}  # a dry run leaves the real state alone
    st = state.get(slug) or {}
    if st.get("approvedAt") != rec["approvedAt"]:
        st = {"approvedAt": rec["approvedAt"], "attempts": 0}
    st.update({"status": "running", "attempts": st.get("attempts", 0) + 1, "at": now_iso(), "why": why})
    state[slug] = st
    if not dry:
        save_state(state)
    run_dir = RUNS / f"{dt.datetime.now(BRISBANE):%Y%m%d-%H%M%S}-{slug}"
    run_dir.mkdir(parents=True, exist_ok=True)
    log(f"{slug}: publishing ({why}), attempt {st['attempts']}, run {run_dir}")
    try:
        got = gh_file(STUDIO_REPO, f"public/articles/{slug}.html")
        if not got:
            raise RuntimeError(f"the studio has no public/articles/{slug}.html")
        approved_html = got[0]
        (run_dir / "approved.html").write_text(approved_html)
        title = approved_headline(approved_html) or title
        prepare_site()
        existing = existing_files(slug)
        prompt = build_prompt(slug, title, rec, why, run_dir, existing)
        (run_dir / "prompt.md").write_text(prompt)
        run_agent(prompt, run_dir / "agent.log")

        try:
            result = json.loads((run_dir / "result.json").read_text())
        except (OSError, ValueError):
            raise RuntimeError("the build agent finished without writing result.json")
        if result.get("status") != "ok":
            raise RuntimeError(f"the build agent gave up: {result.get('reason') or 'no reason given'}")
        site_slug = str(result.get("siteSlug") or "").strip()
        content_file = SITE / str(result.get("contentFile") or "")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", site_slug) or not content_file.is_file():
            raise RuntimeError(f"result.json has no usable siteSlug/contentFile: {result}")

        paths = changed_paths()
        if not paths:
            raise RuntimeError("the build agent changed nothing")
        outside = [p for p in paths if not p.startswith(ALLOWED_PATHS)]
        if outside:
            raise RuntimeError("the build agent changed files outside content/articles and "
                               f"public/images/articles: {', '.join(outside[:10])}")
        module = "./" + str(content_file.relative_to(SITE / "content/articles")).removesuffix(".tsx")
        for need in REQUIRED_PATHS:
            if f'"{module}"' not in (SITE / need).read_text():
                raise RuntimeError(f"{need} does not import {module}, so the article would not be listed")
        hero = SITE / f"public/images/articles/{site_slug}.jpg"
        if not hero.is_file() or hero.stat().st_size < 20_000:
            raise RuntimeError(f"no hero image at public/images/articles/{site_slug}.jpg")

        score, missing = verbatim_report(approved_html, content_file)
        (run_dir / "verbatim.json").write_text(json.dumps({"score": score, "missing": missing}, indent=2))
        log(f"{slug}: verbatim {score:.1%}, {len(missing)} sentences not found")
        if score < VERBATIM_MIN:
            raise RuntimeError(f"only {score:.0%} of the approved sentences are in the page word for word "
                               f"(needs {VERBATIM_MIN:.0%}). First ones missing: " + " | ".join(missing[:5]))

        rc, build = run_rc(["npm", "run", "build"], cwd=SITE, timeout=1500, env=NPM_ENV)
        (run_dir / "build.log").write_text(build)
        if rc != 0:
            raise RuntimeError("next build failed:\n" + build[-1500:])

        if dry:
            run(["git", "add", "-N", "--", *ALLOWED_PATHS], cwd=SITE)
            (run_dir / "diff.patch").write_text(run(["git", "diff", "--", "content/articles"], cwd=SITE))
            shutil.copy(content_file, run_dir / content_file.name)
            for p in paths:
                if p.startswith("public/images/articles/"):
                    shutil.copy(SITE / p, run_dir / Path(p).name)
            log(f"{slug}: DRY RUN passed (verbatim {score:.1%}, build ok); nothing pushed. Files in {run_dir}")
            reset_site()
            return

        run(["git", "add", "--", *ALLOWED_PATHS], cwd=SITE)
        verb = "update" if existing else "publish"
        msg = (f'content: {verb} "{title}" (auto-publisher)\n\n'
               f"Approved in the content studio on {brisbane(rec['approvedAt'])} ({slug}), {why}.\n"
               f"{result.get('summary', '').strip()}\n\n"
               f"Built by the auto-publisher (automation/autopublish). Verbatim check {score:.0%}.\n")
        run(["git", "commit", "-q", "-m", msg], cwd=SITE)
        for _ in range(2):
            rc, push = run_rc(["git", "push", "origin", "HEAD:main"], cwd=SITE, timeout=300)
            if rc == 0:
                break
            run(["git", "pull", "-q", "--rebase", "origin", "main"], cwd=SITE, timeout=300)
        else:
            raise RuntimeError("git push to main was rejected twice:\n" + push[-800:])
        commit = run(["git", "rev-parse", "HEAD"], cwd=SITE).strip()
        live_url = f"{SITE_URL}/articles/{site_slug}"
        # From here the page is on main: a failure only ever re-checks the live page, never rebuilds.
        st.update({"status": "pushed", "siteSlug": site_slug, "commit": commit, "liveUrl": live_url,
                   "title": title, "summary": result.get("summary", ""), "score": score,
                   "missing": missing[:10], "changedWords": (result.get("changedWords") or [])[:10],
                   "runDir": str(run_dir)})
        save_state(state)
        finish(slug, rec, state, minutes=20)
    except Exception as exc:  # noqa: BLE001
        reason = mask(str(exc))
        log(f"{slug}: FAILED: {reason[:500]}")
        if dry:
            reset_site()
            raise
        if st.get("status") == "pushed":
            st.update({"error": reason[:2000]})
            save_state(state)
            email(f"Pushed, not loading yet: {title}", (
                f'<h1 style="font-size:22px;color:#103f6b">{esc(title)}</h1>'
                f"<p>The page is on main ({esc(st['commit'][:8])}) but <a href=\"{st['liveUrl']}\">"
                f"{esc(st['liveUrl'])}</a> was not loading with its title. The publisher keeps checking every "
                f"15 minutes and emails you when it's up. If it stays down, check the myprpartner.com "
                f"deployment in Vercel.</p>"))
            telegram(f"[My PR Partner] Pushed but not loading yet: {title}\n{st['liveUrl']}")
            raise
        final = st.get("attempts", 1) >= MAX_ATTEMPTS
        st.update({"status": "gave_up" if final else "failed", "error": reason[:2000], "at": now_iso()})
        save_state(state)
        reset_site()
        nxt = ("It won't try again on its own. Fix the cause, then run "
               f"<code>autopublish.py publish {esc(slug)}</code> on the VPS.") if final else (
            f"It tries once more in about {RETRY_AFTER_MIN} minutes.")
        email(f"Auto-publish failed: {title}", (
            f'<h1 style="font-size:22px;color:#103f6b">{esc(title)}</h1>'
            f"<p>The auto-publisher could not put this approved blog live (attempt {st['attempts']} of "
            f"{MAX_ATTEMPTS}). Nothing broken went live.</p>"
            f'<pre style="white-space:pre-wrap;font-size:12px;background:#f3f4f6;padding:10px">{esc(reason[:2500])}'
            f"</pre><p>{nxt}</p><p style=\"font-size:13px\">Run folder on the VPS: <code>{run_dir}</code></p>"))
        telegram(f"[My PR Partner] Auto-publish failed: {title}\n{reason[:600]}")
        raise


# ── social posts ────────────────────────────────────────────────────────────

POSTS = STUDIO / "public/social/posts.js"
SOCIAL_MAX_ATTEMPTS = 2
SOCIAL_PER_TICK = 2
DAY_NAMES = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")
MONTHS = {m: i for i, m in enumerate(("January", "February", "March", "April", "May", "June", "July", "August",
                                      "September", "October", "November", "December"), 1)}


def studio_repo_url() -> str:
    return f"https://x-access-token:{ENV['GITHUB_TOKEN']}@github.com/{STUDIO_REPO}.git"


def prepare_studio() -> None:
    if not (STUDIO / ".git").exists():
        STUDIO.parent.mkdir(parents=True, exist_ok=True)
        run(["git", "clone", "--depth", "20", studio_repo_url(), str(STUDIO)], timeout=600)
    run(["git", "remote", "set-url", "origin", studio_repo_url()], cwd=STUDIO)
    run(["git", "fetch", "--depth", "20", "origin", "main"], cwd=STUDIO, timeout=300)
    run(["git", "checkout", "-q", "-B", "main", "origin/main"], cwd=STUDIO)
    run(["git", "reset", "-q", "--hard", "origin/main"], cwd=STUDIO)
    run(["git", "clean", "-q", "-fd"], cwd=STUDIO)
    run(["git", "config", "user.name", COMMIT_NAME], cwd=STUDIO)
    run(["git", "config", "user.email", COMMIT_EMAIL], cwd=STUDIO)


def reset_studio() -> None:
    try:
        run(["git", "reset", "-q", "--hard", "origin/main"], cwd=STUDIO, check=False)
        run(["git", "clean", "-q", "-fd"], cwd=STUDIO, check=False)
    except Exception:  # noqa: BLE001
        pass


def node_check(*args: str) -> tuple[int, str]:
    res = subprocess.run(["node", str(TOOL / "social_check.js"), *args], cwd=STUDIO, capture_output=True,
                         text=True, timeout=60)
    return res.returncode, res.stdout + (res.stderr if res.returncode else "")


def sets_js(mode: str, *rest: str):
    rc, out = node_check(mode, str(POSTS), *rest)
    if rc != 0:
        raise RuntimeError(f"social_check.js {mode} failed: {out[-800:]}")
    return json.loads(out)


def week_dates(monday: dt.date) -> tuple[str, list[str]]:
    """("Mon 14 to Fri 18 December", ["Monday 14 December", ...])."""
    friday = monday + dt.timedelta(days=4)
    days = [f"{DAY_NAMES[i]} {(monday + dt.timedelta(days=i)).day} {(monday + dt.timedelta(days=i)):%B}"
            for i in range(5)]
    if monday.month == friday.month:
        return f"Mon {monday.day} to Fri {friday.day} {friday:%B}", days
    return f"Mon {monday.day} {monday:%B} to Fri {friday.day} {friday:%B}", days


def set_monday(dates: str, near: dt.date) -> dt.date | None:
    """The Monday a set's `dates` text names ("Mon 7 to Fri 11 December"), in the year nearest `near`."""
    m = re.match(r"Mon (\d{1,2})(?: ([A-Z][a-z]+))? to Fri (\d{1,2}) ([A-Z][a-z]+)", dates or "")
    month = MONTHS.get((m.group(2) or m.group(4))) if m else None
    if not month:
        return None
    best = None
    for year in (near.year - 1, near.year, near.year + 1):
        try:
            d = dt.date(year, month, int(m.group(1)))
        except ValueError:
            continue
        if best is None or abs((d - near).days) < abs((best - near).days):
            best = d
    return best


def quiet_week(monday: dt.date) -> bool:
    """No posts between Christmas and New Year."""
    return (monday.month == 12 and monday.day >= 19) or (monday.month == 1 and monday.day <= 3)


def pick_monday(planned: dt.date, taken: dict) -> tuple[dt.date, list[str]]:
    """The planned week, or the next Monday-to-Friday that has not started, is not held by another set
    and is not the Christmas break. Also says why it moved."""
    today = dt.datetime.now(BRISBANE).date()
    next_monday = today if today.weekday() == 0 else today + dt.timedelta(days=7 - today.weekday())
    monday, why = planned, []
    if monday < next_monday:
        why.append(f"the week of {monday:%-d %B} had already started")
        monday = next_monday
    while monday in taken or quiet_week(monday):
        why.append(f"the week of {monday:%-d %B} " + (f"already has the {taken[monday]} posts" if monday in taken
                                                       else "is the Christmas break"))
        monday += dt.timedelta(days=7)
    return monday, why


def social_prompt(values: dict) -> str:
    text = (TOOL / "social_prompt.md").read_text()
    for k, v in values.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def card_text(slide: dict) -> str:
    raw = slide.get("text") or ", ".join(slide.get("items") or [])
    if slide.get("title"):
        raw = f"{slide['title']}: {raw}"
    return re.sub(r"\[\[|\]\]|\*\*", "", raw).replace("\n", " ")


def social_notice(label: str, rec: dict, st: dict, the_set: dict, live: str) -> None:
    who = rec.get("reviewedBy") or "the client"
    review = f"{STUDIO_URL}/social#{st['setId']}"
    moved = (f"<p>Planned for the week of {esc(st['planned'])}; moved to {esc(st['dates'])} because "
             f"{esc('; '.join(st['moved']))}.</p>") if st.get("moved") else ""
    days = ""
    for d in the_set.get("days") or []:
        days += (f'<h3 style="margin:24px 0 4px;color:#103f6b;font-size:17px">{esc(d.get("day", ""))}: '
                 f'{esc(d.get("theme", ""))}</h3><p style="font-size:13px;color:#5b7ea1;margin:0 0 8px">Cards: '
                 f'{esc(" / ".join(card_text(s) for s in d.get("slides") or []))}</p>')
        for key, name in (("linkedin", "LinkedIn"), ("facebook", "Facebook"), ("instagram", "Instagram")):
            text = ((d.get("posts") or {}).get(key) or {}).get("text", "").replace("→", f"→ {live}")
            days += (f'<p style="margin:10px 0 2px"><strong>{name}</strong></p><div style="white-space:pre-wrap;'
                     f'background:#f3f4f6;padding:10px;font-size:14px">{esc(text)}</div>')
    email(f"Social posts ready: {label}, {st['dates']}", (
        f'<h1 style="font-size:22px;color:#103f6b">{esc(label)}: {esc(st["dates"])}</h1>'
        f'<p>{esc(st["headline"])} was approved by {esc(who)} and is live: <a href="{live}">{live}</a></p>'
        f"<p>The 15 posts for it are below, ready to schedule, with the link to the live article. They are also "
        f'on the review site for Lyall, Barbara and Mark: <a href="{review}">{review}</a></p>' + moved + days
        + f'<p style="font-size:13px;margin-top:24px"><a href="https://github.com/{STUDIO_REPO}/commit/'
          f'{st["commit"]}">The commit</a></p>'))
    telegram(f"[My PR Partner] Social posts ready: {label}, {st['dates']}\n{review}")


def social_candidates(weeks: list, reviews: dict, only: str | None) -> list:
    out = []
    for w in weeks:
        art = w.get("article")
        rec = reviews.get(art) or {}
        if only and art != only:
            continue
        if w.get("socialSet") or rec.get("status") != "approved" or not rec.get("liveUrl"):
            continue
        out.append(w)
    return out


def social_one(week: dict, rec: dict, st: dict, state: dict, active: set, *, dry: bool) -> None:
    """`active`: set ids already on the plan (a week's socialSet). Only those hold a week; a set written ahead
    from a draft does not."""
    art, label = week["article"], week.get("label") or week["article"]
    st.update({"status": "running", "attempts": st.get("attempts", 0) + 1, "at": now_iso()})
    if not dry:
        save_state(state)
    run_dir = RUNS / f"{dt.datetime.now(BRISBANE):%Y%m%d-%H%M%S}-social-{art}"
    run_dir.mkdir(parents=True, exist_ok=True)
    log(f"{art}: writing social posts ({label}), attempt {st['attempts']}, run {run_dir}")
    try:
        prepare_studio()
        sets = sets_js("list")
        ids = [s["id"] for s in sets]
        held = re.search(r"\b(w\d+)\b", week.get("socialHeld") or "")
        numbers = [int(i[1:]) for i in ids if re.fullmatch(r"w\d+", i)]
        set_id = held.group(1) if held else f"w{max(numbers or [0]) + 1}"
        planned = dt.date.fromisoformat(week["weekOf"])
        taken = {}
        for s in sets:
            d = set_monday(s.get("dates") or "", planned) if s["id"] != set_id and s["id"] in active else None
            if d:
                taken[d] = s.get("label") or s["id"]
        monday, moved = pick_monday(planned, taken)
        dates, days = week_dates(monday)
        approved = STUDIO / f"public/articles/{art}.html"
        if not approved.is_file():
            raise RuntimeError(f"the studio has no public/articles/{art}.html")
        headline = approved_headline(approved.read_text()) or label
        live = rec["liveUrl"].rstrip("/")
        spec = {"link": re.sub(r"^https?://", "", live), "dates": dates, "days": days, "blog": headline}
        spec_path = run_dir / "spec.json"
        spec_path.write_text(json.dumps(spec, indent=2))
        before = sets_js("others", set_id)
        exists = set_id in ids
        prompt = social_prompt({
            "SET_ID": set_id, "LABEL": label, "DATES": dates, "HEADLINE": headline,
            "APPROVED_BY": rec.get("reviewedBy") or "the client", "LIVE_URL": live, "LINK": spec["link"],
            "DAYS": "\n".join(f"  - `{d}`" for d in days), "APPROVED_HTML": str(approved),
            "RESULT": str(run_dir / "result.json"),
            "CHECK_CMD": f"node {TOOL / 'social_check.js'} check public/social/posts.js {set_id} {spec_path} "
                         f"public/social/assets",
            "EXISTS": (f"Set `{set_id}` already exists. It was written from the draft, before the client edited and "
                       f"approved the article, so rewrite it against the approved text: keep posts and cards that "
                       f"still match it, change anything the approved article changed, dropped or now says "
                       f"differently, and move it to the dates below.") if exists else
                      (f"There is no set `{set_id}` yet. Add it to the end of the WEEKS array."),
        })
        (run_dir / "prompt.md").write_text(prompt)
        run_agent(prompt, run_dir / "agent.log", cwd=STUDIO)

        try:
            result = json.loads((run_dir / "result.json").read_text())
        except (OSError, ValueError):
            raise RuntimeError("the social agent finished without writing result.json")
        if result.get("status") != "ok":
            raise RuntimeError(f"the social agent gave up: {result.get('reason') or 'no reason given'}")
        changed = [line[3:].strip() for line in run(["git", "status", "--porcelain"], cwd=STUDIO).splitlines()
                   if line.strip()]
        if changed != ["public/social/posts.js"]:
            raise RuntimeError(f"the social agent changed {', '.join(changed) or 'nothing'}; only "
                               "public/social/posts.js may change")
        rc, problems = node_check("check", str(POSTS), set_id, str(spec_path), str(STUDIO / "public/social/assets"))
        if rc != 0:
            raise RuntimeError("the new set fails its checks:\n" + problems[-1500:])
        if sets_js("others", set_id) != before:
            raise RuntimeError("the social agent changed other weeks' sets")
        the_set = sets_js("get", set_id)
        (run_dir / "set.json").write_text(json.dumps(the_set, indent=2, ensure_ascii=False))
        if dry:
            (run_dir / "diff.patch").write_text(run(["git", "diff"], cwd=STUDIO))
            log(f"{art}: social DRY RUN passed ({set_id}, {dates}); nothing pushed. Files in {run_dir}")
            reset_studio()
            active.add(set_id)  # so a second dry run in the same pass sees this week as held
            return

        plan_file = STUDIO / "content/review-weeks.json"
        with plan_file.open(newline="") as fh:
            raw = fh.read()
        plan = json.loads(raw)
        for w in plan.get("weeks") or []:
            if w.get("article") == art and w.get("weekOf") == week["weekOf"]:
                w["socialSet"] = set_id
                w.pop("socialHeld", None)
        out = json.dumps(plan, indent=2, ensure_ascii=False) + "\n"
        with plan_file.open("w", newline="") as fh:
            fh.write(out.replace("\n", "\r\n") if "\r\n" in raw else out)
        run(["git", "add", "public/social/posts.js", "content/review-weeks.json"], cwd=STUDIO)
        verb = "rewrite" if exists else "add"
        run(["git", "commit", "-q", "-m",
             f"social: {verb} {set_id} for \"{headline}\" ({dates}) (auto-publisher)\n\n"
             f"The blog was approved by {rec.get('reviewedBy') or 'the client'} and is live at {live}.\n"
             f"{result.get('summary', '').strip()}\n{result.get('rewrote', '').strip()}\n"], cwd=STUDIO)
        for _ in range(3):
            rc, push = run_rc(["git", "push", "origin", "HEAD:main"], cwd=STUDIO, timeout=300)
            if rc == 0:
                break
            run(["git", "pull", "-q", "--rebase", "origin", "main"], cwd=STUDIO, timeout=300)
        else:
            raise RuntimeError("git push to the studio was rejected three times:\n" + push[-800:])
        commit = run(["git", "rev-parse", "HEAD"], cwd=STUDIO).strip()
        st.update({"status": "done", "setId": set_id, "dates": dates, "planned": f"{planned:%-d %B}",
                   "moved": moved, "headline": headline, "commit": commit, "at": now_iso(), "error": None,
                   "runDir": str(run_dir)})
        save_state(state)
        active.add(set_id)
        log(f"{art}: social set {set_id} ({dates}) is on the studio, commit {commit[:8]}")
        social_notice(label, rec, st, the_set, live)
    except Exception as exc:  # noqa: BLE001
        reason = mask(str(exc))
        log(f"{art}: social FAILED: {reason[:500]}")
        reset_studio()
        if dry:
            raise
        final = st.get("attempts", 1) >= SOCIAL_MAX_ATTEMPTS
        st.update({"status": "gave_up" if final else "failed", "error": reason[:2000], "at": now_iso()})
        save_state(state)
        nxt = ("It won't try again on its own. Fix the cause, then run "
               f"<code>autopublish.py social {esc(art)}</code> on the VPS.") if final else (
            f"It tries once more in about {RETRY_AFTER_MIN} minutes.")
        email(f"Social posts not made: {label}", (
            f'<h1 style="font-size:22px;color:#103f6b">{esc(label)}</h1>'
            f"<p>The blog is live, but the auto-publisher could not write its social posts (attempt "
            f"{st['attempts']} of {SOCIAL_MAX_ATTEMPTS}). Nothing was changed on the review site.</p>"
            f'<pre style="white-space:pre-wrap;font-size:12px;background:#f3f4f6;padding:10px">{esc(reason[:2500])}'
            f"</pre><p>{nxt}</p><p style=\"font-size:13px\">Run folder on the VPS: <code>{run_dir}</code></p>"))
        telegram(f"[My PR Partner] Social posts not made: {label}\n{reason[:600]}")
        raise


def social_pass(only: str | None = None, *, dry: bool = False, limit: int = SOCIAL_PER_TICK) -> int:
    got = gh_file(STUDIO_REPO, "content/review-weeks.json")
    revs = gh_file(STUDIO_REPO, "content/reviews.json")
    if not got or not revs:
        return 0
    weeks, reviews = json.loads(got[0]).get("weeks") or [], json.loads(revs[0])
    state = load_state()
    social = state.setdefault("_social", {})
    active = {w["socialSet"] for w in weeks if w.get("socialSet")}
    done = 0
    for week in social_candidates(weeks, reviews, only):
        if done >= limit:
            break
        art = week["article"]
        rec = reviews[art]
        st = social.get(art) or {}
        if st.get("approvedAt") != rec["approvedAt"]:
            st = {"approvedAt": rec["approvedAt"], "attempts": 0}
        if not only and not dry:
            if st.get("status") == "gave_up":  # "running" here means a run died; the lock rules out a live one
                continue
            if st.get("status") == "failed" and st.get("at"):
                age = time.time() - dt.datetime.fromisoformat(st["at"].replace("Z", "+00:00")).timestamp()
                if age < RETRY_AFTER_MIN * 60:
                    continue
        if dry:
            state = {"_social": {}}
        state["_social"][art] = st
        try:
            social_one(week, rec, st, state, active, dry=dry)
        except Exception:  # noqa: BLE001
            if dry:
                return -1
        done += 1
    return done


# ── commands ────────────────────────────────────────────────────────────────

def published_today(state: dict) -> int:
    today = dt.datetime.now(BRISBANE).date()
    n = 0
    for st in state.values():
        if st.get("status") == "published" and st.get("at"):
            if dt.datetime.fromisoformat(st["at"].replace("Z", "+00:00")).astimezone(BRISBANE).date() == today:
                n += 1
    return n


def cmd_tick(_args) -> int:
    if PAUSE.exists():
        log(f"paused: {PAUSE.read_text().strip()[:200]}")
        return 0
    blog_tick()
    try:
        social_pass()
    except Exception as exc:  # noqa: BLE001
        log(f"social pass failed: {mask(str(exc))[:300]}")
    return 0


def cmd_social(args) -> int:
    n = social_pass(args.slug, dry=args.dry_run, limit=5 if args.slug is None else 1)
    if n == 0:
        print("nothing to do: no approved, live blog whose week has no social set" +
              (f" for {args.slug}" if args.slug else ""))
    return 1 if n < 0 else 0


def blog_tick() -> int:
    reviews, _sha, approvers, titles = studio()
    state = load_state()
    todo = []
    for slug, rec in sorted(reviews.items(), key=lambda kv: kv[1].get("approvedAt") or ""):
        why = cleared(rec, approvers)
        if not why:
            continue
        st = state.get(slug) or {}
        if st.get("approvedAt") == rec["approvedAt"]:
            if st.get("status") in ("published", "gave_up"):
                continue
            if st.get("status") == "pushed":  # on main already: only re-check the live page
                try:
                    finish(slug, rec, state, minutes=1)
                except Exception as exc:  # noqa: BLE001
                    log(f"{slug}: pushed, still not loading: {mask(str(exc))[:200]}")
                continue
            if st.get("status") == "failed" and st.get("at"):
                age = time.time() - dt.datetime.fromisoformat(st["at"].replace("Z", "+00:00")).timestamp()
                if age < RETRY_AFTER_MIN * 60:
                    continue
        todo.append((slug, rec, why))
    if not todo:
        return 0
    if published_today(state) >= DAILY_CAP:
        log(f"daily cap of {DAILY_CAP} reached; {len(todo)} waiting")
        return 0
    slug, rec, why = todo[0]
    try:
        publish(slug, rec, why, titles.get(slug, slug), state)
    except Exception:  # noqa: BLE001
        pass  # already emailed and Telegrammed; a non-zero exit would make the cron wrapper alert again
    return 0


def cmd_publish(args) -> int:
    reviews, _sha, approvers, titles = studio()
    rec = reviews.get(args.slug)
    if not rec or rec.get("status") != "approved":
        print(f"{args.slug} is not approved in the studio")
        return 1
    why = cleared(rec, approvers)
    if not why and not args.ok and not args.dry_run:
        print(f"{args.slug} is not cleared to publish by itself (approved by "
              f"{rec.get('reviewedBy') or 'the shared link'}). Add --ok to publish it on 3P's say-so.")
        return 1
    if rec.get("liveUrl") and not args.force and not args.dry_run:
        print(f"already live: {rec['liveUrl']} (use --force to rebuild)")
        return 0
    why = why or f"approved by {rec.get('reviewedBy') or 'the shared studio link'}, publish OK'd by 3P on the VPS"
    state = load_state()
    if args.force and args.slug in state:
        state[args.slug]["attempts"] = 0
    try:
        publish(args.slug, rec, why, titles.get(args.slug, args.slug), state, dry=args.dry_run)
    except Exception:  # noqa: BLE001
        return 1
    return 0


def cmd_status(_args) -> int:
    reviews, _sha, approvers, titles = studio()
    state = load_state()
    print(f"auto-publish approvers: {', '.join(approvers) or '(none)'}; paused: {PAUSE.exists()}")
    for slug, rec in sorted(reviews.items(), key=lambda kv: kv[1].get("approvedAt") or ""):
        if rec.get("status") != "approved":
            continue
        st = state.get(slug) or {}
        if rec.get("liveUrl"):
            where = f"live {rec['liveUrl']}"
        elif cleared(rec, approvers):
            where = f"cleared, {st.get('status') or 'queued'}" + (f": {st.get('error', '')[:120]}" if st.get("error") else "")
        else:
            where = f"held: approved by {rec.get('reviewedBy') or 'shared link'}, waiting for 3P's OK"
        print(f"- {titles.get(slug, slug)} [{slug}] approved {brisbane(rec['approvedAt'])}: {where}")
    for art, st in (state.get("_social") or {}).items():
        print(f"- social for [{art}]: {st.get('status')}" + (f" {st.get('setId')} {st.get('dates')}" if st.get("setId")
              else "") + (f": {str(st.get('error'))[:120]}" if st.get("error") else ""))
    return 0


def cmd_pause(args) -> int:
    DATA.mkdir(parents=True, exist_ok=True)
    PAUSE.write_text(f"{now_iso()} {args.reason}\n")
    log(f"paused: {args.reason}")
    return 0


def cmd_resume(_args) -> int:
    PAUSE.unlink(missing_ok=True)
    log("resumed")
    return 0


def cmd_verbatim(args) -> int:
    score, missing = verbatim_report(Path(args.html).read_text(), Path(args.content))
    print(f"{score:.1%} word for word; {len(missing)} not found")
    for m in missing:
        print(" -", m)
    return 0


def cmd_notify(args) -> int:
    """Send the Live email and Telegram again for a published blog."""
    reviews, _sha, _approvers, _titles = studio()
    st = load_state().get(args.slug)
    if not st or st.get("status") != "published":
        print(f"{args.slug} is not published by the auto-publisher")
        return 1
    live_notice(args.slug, reviews.get(args.slug) or {"approvedAt": st["approvedAt"]}, st)
    log(f"{args.slug}: Live notice sent again")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("tick")
    p = sub.add_parser("publish")
    p.add_argument("slug")
    p.add_argument("--ok", action="store_true", help="publish even though the approver is not on the auto list")
    p.add_argument("--force", action="store_true", help="rebuild even if live, and reset the attempt count")
    p.add_argument("--dry-run", action="store_true", help="build and check everything, push nothing, email no one")
    sub.add_parser("status")
    p = sub.add_parser("pause")
    p.add_argument("reason")
    sub.add_parser("resume")
    p = sub.add_parser("verbatim", help="check a content file against approved HTML")
    p.add_argument("html")
    p.add_argument("content")
    p = sub.add_parser("notify", help="send the Live email and Telegram again for a published blog")
    p.add_argument("slug")
    p = sub.add_parser("social", help="write the social set for approved, live blogs that have none")
    p.add_argument("slug", nargs="?")
    p.add_argument("--dry-run", action="store_true", help="write and check the set, push nothing, email no one")
    args = ap.parse_args()
    if args.cmd in ("status", "verbatim", "pause", "resume", "notify"):
        return {"status": cmd_status, "verbatim": cmd_verbatim, "pause": cmd_pause, "resume": cmd_resume,
                "notify": cmd_notify}[args.cmd](args)
    DATA.mkdir(parents=True, exist_ok=True)
    with LOCK.open("w") as fh:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            log("another run holds the lock; skipping")
            return 0
        return {"tick": cmd_tick, "publish": cmd_publish, "social": cmd_social}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
