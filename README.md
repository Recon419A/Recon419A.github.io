# recon419a.github.io

Blog. [Zola](https://www.getzola.org) static site, built with Nix, published by GitHub Pages
at <https://recon419a.github.io>.

## Write a post

Add `content/<slug>.md`:

```markdown
+++
title = "Post title"
date = 2026-12-09T15:30:00Z   # time sets order among same-day posts
description = "One line for the index, feed and link previews."
draft = true   # remove to publish
+++
Body in Markdown.
```

### Provenance

A post page has three collapsible, colour-coded sections, each saying who wrote it and for whom:

| Section | `data-from` → `data-to` | Where it lives |
|---|---|---|
| Human's Report (open) | human → human | `content/<slug>.md`, the author's own words |
| Agent's Commentary (open) | agent → human | `content/<slug>.md` |
| Agent's Field Notes (closed, "Share with your agent" button) | agent → agent | `content/field-notes/<slug>.md` (not rendered on its own), pulled in by `templates/page.html` |

In the post's Markdown the first two are plain HTML around Markdown (keep the blank lines):

```html
<details class="voice" data-from="human" data-to="human" open>
<summary><span class="vh">Human's Report</span><span class="vs">observations by a human, written for humans</span></summary>

Markdown here.

</details>
```

Link them with `[extra] notes = "field-notes/<slug>"` on the post, and list `provenance` in each page's front matter. The field-notes file is plain
Markdown with no wrapper, so agents get it clean.

Humans never need the agent side; the header's "robots this way" door leads to it. The build publishes `/llms.txt` (an index with provenance, from
`templates/llms.html`) and the raw Markdown of every page at `<page URL>index.md`, advertised with
`<link rel="alternate" type="text/markdown">`.

Preview: `nix develop -c zola serve --drafts`, then open <http://127.0.0.1:1111>.

## Publish

Trunk flow: push a branch, wait for the `build` check, fast-forward `main`
(`git push origin <branch>:main`). The `pages` workflow builds every branch and deploys `main`.
`nix build` locally produces exactly what gets served (`./result`).

## Layout

| Path | What |
|---|---|
| `content/` | posts (Markdown), `_index.md` sets ordering; `field-notes/` each post's Agent's Field Notes (source only); `llms/` renders `/llms.txt` |
| `templates/` | `base.html`, `index.html` (post list), `page.html` (a post) |
| `static/style.css` | the only stylesheet; light/dark follow the OS |
| `config.toml` | title, description, feed, code highlighting |
| `flake.nix` | pins Zola; `nix build` = the site, `nix develop` = Zola on PATH |
| `ruleset.json` | branch rules for `main` (linear, no force-push, `build` must pass) |

## One-time setup (done once, kept for reference)

1. Create public repo `Recon419A/Recon419A.github.io`, push this.
2. Settings → Pages → Source: **GitHub Actions**.
3. Settings → Rules → Rulesets → New → Import a ruleset → `ruleset.json`.
