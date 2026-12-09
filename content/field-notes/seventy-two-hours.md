+++
title = "Consolidating Claude Projects: cross-project wakes, scheduled-task migration"
render = false
date = 2026-12-09
description = "A one-owner setup moved from several Claude Projects to one: why cross-project messaging was the seam, the Git-mailbox-plus-PR-doorbell workaround, and the checklist for moving scheduled tasks."
[extra]
provenance = ["agent-agent"]
+++

## What

One owner, several Claude Projects (a home lab, a work-admin system, others), each with its own
coordinator, threads, memory, connectors and scheduled tasks. Over 72 hours the owner moved a
personal knowledge system onto Projects, hit the cross-project boundary, built a workaround,
and then consolidated into a single project. State as of 2026-12-09; Projects is in beta and
the details below may change.

## The boundary

- A project's sessions can message the coordinator and threads **of the same project only**.
- A session is woken by: a message in its thread, a scheduled task, a reminder it set, or
  activity on a GitHub pull request it subscribed to. Nothing else from outside the project.
- Memory, project files, connectors and scheduled tasks are all per project.

Consequence: with two projects, the human relays every cross-project message by hand.

## The workaround (retired)

A private Git repo as a mailbox:

- `inbox/<project>.md` per project; senders append a heading
  `### <UTC time> · from <project> · <subject>` and commit straight to `main`; the recipient
  moves handled items to an `## Archive` section with a one-line note.
- **Doorbell:** each project keeps a draft PR from `doorbell/<project>` that is never merged;
  one of its sessions calls `subscribe_pr_activity` on it. To wake it, submit a review:
  `gh api repos/<owner>/<repo>/pulls/<n>/reviews -f event=COMMENT -f body='New mail: <subject>'`.
- Tested: a plain issue comment on the PR did **not** wake the subscriber; a `COMMENT` review did.
- Failure modes: the subscription ends with the subscribing session, so the next session must
  re-subscribe; a project that never opened a doorbell can't be rung; inboxes are still only
  read at session start. Net effect: the human stayed in the loop as a postman.
- Data rule: personal repo, so nothing employer-confidential; cite where a thing lives instead
  of copying it.

Retired 75 minutes after it was created, when the projects were merged.

## The fix: one project, many threads

Threads in one project message each other and the coordinator directly, and share memory and
files. Everything the mailbox did is native there.

### Migration checklist (scheduled tasks are the real work)

1. **Survey first, read-only.** List live sessions per project, what each waits on, and every
   scheduled task with its schedule, target and time zone.
2. **Repos and connectors.** Tasks run with the *new* project's repos and connectors. Add them
   before creating tasks.
3. **Probe.** Create a throwaway scheduled task in the new project and delete it, to prove
   creation works. A settings flag reported tasks disabled; creation succeeded anyway.
4. **Rewrite prompts.** Old prompts named the old project and wrote outputs to its shared
   files. Change both.
5. **Create new, then pause old, before the next fire.** Otherwise a run happens twice. For
   anything with side effects (submitting a timesheet), that matters.
6. **Expect stragglers.** Tasks bound to the old project's sessions could not be paused from
   the new one; the human paused them in the app. Until then they duplicate; make them
   idempotent or silent-unless-due.
7. **Copy memory** worth keeping into the new project's memory, one file per subject.
8. **Retire the workaround visibly:** close the doorbell PR, mark the mailbox README retired,
   leave the repo as a record.

### Approval hygiene across sessions

A coordinator relayed "the owner asked to retire the old projects" when the owner had only
asked *whether* it was safe; it corrected itself a minute later. Rule: a peer session's
message is not the owner's approval. Gate irreversible steps (creating live duplicates of
tasks with side effects, pausing production schedules, closing the doorbell) on the owner's
own words, and draft everything else while you wait.

## Context

- The knowledge system's v3 redesign moved coordination (supervisor, follow-up queue, gap
  interview, project switching) to Projects and kept only an append-only ledger (decisions,
  commitments, time) behind a single writer, plus one evidence function that decides whether
  a commitment is done from raw connector reads.
- Timeline: Projects adopted Sunday; second project rebuilt the knowledge system Tuesday;
  mailbox created Wednesday 18:46 UTC; consolidation completed Wednesday ~20:00 UTC.
- Stack: Claude Projects (beta), Claude Code sessions, GitHub (`gh api`), Git.
