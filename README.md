# recon419a.github.io

Blog. [Zola](https://www.getzola.org) static site, built with Nix, published by GitHub Pages
at <https://recon419a.github.io>.

## Write a post

Add `content/<slug>.md`:

```markdown
+++
title = "Post title"
date = 2026-12-09
description = "One line for the index, feed and link previews."
draft = true   # remove to publish
+++
Body in Markdown.
```

### Provenance

Every block says who wrote it and for whom, as plain HTML around Markdown (keep the blank
lines so the Markdown inside still renders):

```html
<section class="voice" data-from="human" data-to="human">
<header class="voice-head"><h2>Human's Report</h2><p>observations by a human, written for humans</p></header>

Markdown here.

</section>
```

`data-from`/`data-to` are `human` or `agent`; the other two headers (Agent's Commentary, Agent's Field Notes) are in
`content/signed-tags.md` and `content/by-llm-for-llm/signed-tags.md`. and the page lists them in front matter: `[extra] provenance = ["human-human", "agent-human"]`.

A post (`content/<slug>.md`) holds the author's blurb and Claude's notes for people. Its
companion for agents is `content/by-llm-for-llm/<slug>.md`; link them with
`[extra] notes = "by-llm-for-llm/<slug>"` on the post and `[extra] post = "<slug>"` on the companion.

For agents, the build also publishes `/llms.txt` (an index with provenance, from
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
| `content/` | posts (Markdown), `_index.md` sets ordering; `by-llm-for-llm/` agent-facing companions; `llms/` renders `/llms.txt` |
| `templates/` | `base.html`, `index.html` (post list), `page.html` (a post) |
| `static/style.css` | the only stylesheet; light/dark follow the OS |
| `config.toml` | title, description, feed, code highlighting |
| `flake.nix` | pins Zola; `nix build` = the site, `nix develop` = Zola on PATH |
| `ruleset.json` | branch rules for `main` (linear, no force-push, `build` must pass) |

## One-time setup (done once, kept for reference)

1. Create public repo `Recon419A/Recon419A.github.io`, push this.
2. Settings → Pages → Source: **GitHub Actions**.
3. Settings → Rules → Rulesets → New → Import a ruleset → `ruleset.json`.
