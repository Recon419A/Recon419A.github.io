+++
title = "I stopped reviewing my agent's code. I sign its releases instead."
date = 2026-12-09
description = "A one-person home lab, a cloud agent that writes most of the commits, and why a YubiKey-signed tag beat a review gate."
draft = true
[extra]
notes = "notes/signed-tags"
+++

I run a small home lab: a handful of NixOS machines, one repo that describes all of them, and a cloud
agent that writes most of the commits. It takes hundreds of commits a month. I read very few of them.

This is about what I put in place of reading them.

## The gate I built first

The obvious move was a review gate. I added a CI check that blocked merging any PR touching
authentication (SSH keys, sudo, PAM, users) until I put an approval label on it. The
agent couldn't add the label; only I could. Everything else auto-merged.

It lasted two days. The check matched on keywords, so a PR that added Windows to the boot menu
tripped it because a comment said "password." Each new commit stripped the label, so I'd approve
something, the branch would update, and I'd approve it again. And I wasn't reading the diffs. I was
clicking the label.

That's the part worth being honest about. Code review is eyewitness testimony: it feels like
evidence, and it mostly isn't. A tired person glancing at a diff they didn't write, on the
twentieth PR of the day, is attesting to very little. The gate wasn't buying safety. It was
buying a ritual, and charging me attention for it.

The SRE answer is the boring one: take the guarantee out of a person's attention and put it in
machinery. Required checks, a VM test of who can log in, health checks that roll back on their
own. Then spend the human on the one decision machinery can't make.

## What I actually wanted to approve

I don't care which commits land on `main`. I care what runs on my machines. Those are different
events, and the label gate conflated them.

So we split them:

- **`main` moves freely.** The agent commits on a branch, CI evaluates every host's
  configuration and boots a VM to check who can log in, and if that exact commit is green it
  fast-forwards `main`. The ruleset enforces this for everyone, me included: linear history,
  required checks, no bypass. No PRs unless I want to look.
- **Machines run only signed tags.** Nothing reaches a host until I sign a `deploy/*` tag with
  a YubiKey. One touch.

## What a tag carries

Before I sign, a `release` command shows me three things: the commits since the last release, an
*access diff* (who can get into each host, before and after), and every pinned dependency that
moved, flagged if any moved anywhere other than forward.

The access diff is the review I was pretending to do. Not "does this code look right," but "after
this, who can get in." That's a question I can answer in ten seconds, and it's the one that
matters.

Pins only move at release time, so a tag is a complete snapshot of the world: every input,
locked. A fat jar for a whole computer.

## How the machines check

Each host picks the newest `deploy/*` tag that:

1. verifies against a list of allowed signing keys, and
2. is at or ahead of the commit it's already running.

The allowed-signers list comes from the system that's *already running*, never from the commit
being checked. A commit can't vouch for itself, and changing who may sign takes a signed tag. The
second rule means an old signed tag can't be replayed to roll a machine back.

The always-on server polls every fifteen minutes, builds the tag, switches to it
without making it the boot default, checks that I can still reach it over SSH, and only then
commits to it. If anything fails, it switches back. Everything else deploys when I run
`rebuild`, which picks the same tag.

The first signed release went out a few hours after we designed it.

## What this buys, and what it doesn't

The threat I'm guarding against is mistakes: a bad merge, scope creep, an agent doing something
plausible and wrong. The signature doesn't make the agent trustworthy. It makes my attention
land in the one place it does any good, once per release instead of once per commit.

It does not stop someone who owns my GitHub account. Nothing inside the account does; the
account is the root of trust, and hardening it is a separate job.

The general shape, I think, holds beyond one person's home lab. Once an agent writes the code, a
human approving each diff is theater. Put the human where a staff engineer sits: sign off on
what ships, with a short, specific summary of what changes, and let tests and policy carry
the rest.
