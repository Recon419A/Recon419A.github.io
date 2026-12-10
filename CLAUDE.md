# Working in this repository

- Commit on your `claude/**` branch and push it. Don't open a pull request and never push to main: the
  `claude-pr` workflow opens the PR as github-actions[bot] and turns on rebase auto-merge. It merges once
  main's required checks pass, or after Hunter approves when it touches a path in `.github/CODEOWNERS`.
- After your branch merges (rebase merge, so new SHAs), restart it from the latest main before the next change.
- Merging to main publishes the site, so `content/` and `config.toml` wait for Hunter.
