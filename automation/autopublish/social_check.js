#!/usr/bin/env node
// Reads and checks the weekly social sets in the content studio's
// public/social/posts.js for the auto-publisher (3 Dec 2026).
//
//   node social_check.js list   <posts.js>                 -> [{id, label, dates, link}]
//   node social_check.js get    <posts.js> <set id>        -> the set, link resolved
//   node social_check.js others <posts.js> <set id>        -> every other set (to prove they were not touched)
//   node social_check.js check  <posts.js> <set id> <spec.json> <assets dir>
//        spec.json: {"link": "...", "dates": "...", "days": ["Monday 14 December", ...], "blog": "..."}
//        prints one problem per line and exits 1 if there are any.
"use strict";
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const [mode, postsPath, setId, specPath, assetsDir] = process.argv.slice(2);

function load(file) {
  const ctx = {};
  vm.createContext(ctx);
  vm.runInContext(fs.readFileSync(file, "utf8") + "\n;globalThis.__out = { LINKS, WEEKS };", ctx);
  return JSON.parse(JSON.stringify(ctx.__out));
}

const { WEEKS } = load(postsPath);

if (mode === "list") {
  console.log(JSON.stringify(WEEKS.map((w) => ({ id: w.id, label: w.label, dates: w.dates, link: w.link }))));
  process.exit(0);
}
if (mode === "get") {
  console.log(JSON.stringify(WEEKS.find((w) => w.id === setId) || null));
  process.exit(0);
}
if (mode === "others") {
  console.log(JSON.stringify(WEEKS.filter((w) => w.id !== setId)));
  process.exit(0);
}
if (mode !== "check") {
  console.error("usage: social_check.js list|get|others|check ...");
  process.exit(2);
}

const spec = JSON.parse(fs.readFileSync(specPath, "utf8"));
const problems = [];
const matches = WEEKS.filter((w) => w.id === setId);
if (matches.length !== 1) {
  console.log(`expected exactly one set with id ${setId}, found ${matches.length}`);
  process.exit(1);
}
const set = matches[0];
const TYPES = new Set(["overlay", "split", "photo", "white", "list", "blue", "matrix"]);
const PLATFORMS = {
  linkedin: { min: 250, max: 1600, tail: /Read the full (article|guide)[^\n]*→/ },
  facebook: { min: 60, max: 450, tail: /Read the full (article|guide)[^\n]*→/ },
  instagram: { min: 50, max: 400, tail: /Link in bio/ },
};

if (!set.label) problems.push("set has no label");
if (set.dates !== spec.dates) problems.push(`dates is "${set.dates}", should be "${spec.dates}"`);
if (set.blog !== spec.blog) problems.push(`blog is "${set.blog}", should be the approved headline "${spec.blog}"`);
if (set.link !== spec.link) problems.push(`link resolves to "${set.link}", should be "${spec.link}"`);
if (!set.blogStatus) problems.push("set has no blogStatus");
if (!Array.isArray(set.days) || set.days.length !== 5) {
  problems.push(`set has ${Array.isArray(set.days) ? set.days.length : 0} days, needs 5 (Monday to Friday)`);
}

(set.days || []).forEach((d, i) => {
  const where = `day ${i + 1}`;
  if (spec.days[i] && d.day !== spec.days[i]) problems.push(`${where}: day is "${d.day}", should be "${spec.days[i]}"`);
  if (!d.theme) problems.push(`${where}: no theme`);
  if (!Array.isArray(d.slides) || d.slides.length < 1 || d.slides.length > 5) {
    problems.push(`${where}: needs 1 to 5 slides (3 is usual)`);
  }
  (d.slides || []).forEach((s, j) => {
    if (!TYPES.has(s.type)) problems.push(`${where} slide ${j + 1}: unknown type "${s.type}"`);
    if (!s.text && !(Array.isArray(s.items) && s.items.length)) problems.push(`${where} slide ${j + 1}: no text`);
    if (s.img) {
      if (!s.img.startsWith("/social/assets/")) problems.push(`${where} slide ${j + 1}: image must be under /social/assets/`);
      else if (!fs.existsSync(path.join(assetsDir, s.img.slice("/social/assets/".length)))) {
        problems.push(`${where} slide ${j + 1}: image ${s.img} does not exist`);
      }
    }
    if (["overlay", "split", "photo"].includes(s.type) && !s.img) problems.push(`${where} slide ${j + 1}: ${s.type} needs an img`);
  });
  for (const [name, rule] of Object.entries(PLATFORMS)) {
    const p = (d.posts || {})[name];
    if (!p || typeof p.text !== "string") {
      problems.push(`${where}: no ${name} post`);
      continue;
    }
    if (p.status !== "new") problems.push(`${where} ${name}: status must be "new"`);
    if (p.text.length < rule.min || p.text.length > rule.max) {
      problems.push(`${where} ${name}: ${p.text.length} characters, keep it between ${rule.min} and ${rule.max}`);
    }
    if (!rule.tail.test(p.text)) problems.push(`${where} ${name}: missing its closing line (${rule.tail})`);
  }
});

const all = JSON.stringify(set);
if (/[–—]/.test(all)) problems.push("contains an en or em dash; use commas, colons or 'to'");
if (/\blawyers?\b/i.test(all)) problems.push("mentions lawyers; Lyall does not want the legal/PR relationship in public content");
if (/https?:\/\//.test(JSON.stringify((set.days || []).map((d) => d.posts)))) {
  problems.push("a post carries a URL; the review site adds the link itself");
}

for (const p of problems) console.log(p);
process.exit(problems.length ? 1 : 0);
