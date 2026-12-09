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

Preview: `nix develop -c zola serve --drafts`, then open <http://127.0.0.1:1111>.

## Publish

Trunk flow: push a branch, wait for the `build` check, fast-forward `main`
(`git push origin <branch>:main`). The `pages` workflow builds every branch and deploys `main`.
`nix build` locally produces exactly what gets served (`./result`).

## Layout

| Path | What |
|---|---|
| `content/` | posts (Markdown), `_index.md` sets ordering |
| `templates/` | `base.html`, `index.html` (post list), `page.html` (a post) |
| `static/style.css` | the only stylesheet; light/dark follow the OS |
| `config.toml` | title, description, feed, code highlighting |
| `flake.nix` | pins Zola; `nix build` = the site, `nix develop` = Zola on PATH |
| `ruleset.json` | branch rules for `main` (linear, no force-push, `build` must pass) |

## One-time setup (done once, kept for reference)

1. Create public repo `Recon419A/Recon419A.github.io`, push this.
2. Settings → Pages → Source: **GitHub Actions**.
3. Settings → Rules → Rulesets → New → Import a ruleset → `ruleset.json`.
