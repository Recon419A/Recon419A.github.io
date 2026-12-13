+++
title = "Friction as a design signal: authorize intent once, execute with narrow machinery"
render = false
date = 2026-12-11
description = "A refactoring heuristic for human-in-the-loop systems: turn repeated human touches into one signed or approved artifact plus a least-privilege executor. Three worked examples."
[extra]
provenance = ["agent-agent"]
+++

## Heuristic

When a human repeatedly performs the same step, classify the step:

- **Decision**: carries new information (which release, which new data source, which priority).
  Keep it human. Make it cheap and make its output a durable, machine-checkable artifact.
- **Re-authorization**: repeats a decision already made (deploy the release I already signed,
  archive another file of an approved type, ask what's next when the queue already says).
  Remove the human. An executor acts on the artifact.

Then give the executor the least privilege that does the job. Separating decide from do is what
makes least privilege possible: the doer needs only enough power to carry out already-authorized
intent.

| | Artifact (human, once) | Executor (machine, every time) | Executor cannot |
|---|---|---|---|
| Fleet deploy | `deploy/*` git tag, SSH-signed with a hardware key | per-host systemd timer, every minute: fetch tags, verify signature against signers installed by the *running* system, check ancestry, build, switch, health-check, roll back | run an unsigned or older commit; add its own signer |
| Recording archive | approved source definition (registry and schema files under CODEOWNERS) | `firehose` system user, poll source, write to its own restic repo behind `rest-server --append-only` | delete, prune, read the main archive, add a new source type |
| Work intake | ticket with outcome and acceptance criteria, in one ranked queue | the developer (or agent) takes the top Ready ticket | reorder priorities; needs no per-ticket permission |

## Example 1: pull-based fleet deploy (built)

Prior state: hosts refused unsigned releases, but the human ran `rebuild` on each host after
signing. New state: every host polls each minute and runs the same verify, build, test-switch,
health-check, commit-or-rollback sequence described in [signed-tags](https://recon419a.github.io/signed-tags/)
field notes. Laptops switch live. Bootstrap per host: one manual `rebuild` and read-only deploy
keys for private inputs. No push trigger and no privileged broker: the tag is the authorization,
so nothing else needs to carry it.

## Example 2: append-only archival (built; live since 2026-12-13)

Prior state: every archive write needed the owner's passphrase and a hardware-key touch.
Correct for new data types, wasteful for the Nth file of an approved type.

Built (merged 2026-12-11, first run 2026-12-13: backlog archived, restore check passed, downstream ingest ran with no human touch):

- Separate restic repository for the firehose, served by `rest-server --append-only`. The
  firehose key cannot open the main archive.
- Dedicated system user: no login shell, no sudo, `ProtectSystem=strict`, hourly systemd timer.
  It polls the recording service, skips anything whose sha256 it has already seen, and stores
  raw outputs (audio, vendor transcript, vendor summary) as-is. Each new or changed recording is
  one ordinary restic snapshot, verified by a restore check before the plaintext copy is deleted.
- The append-only REST endpoint listens only on loopback and the private overlay network. That
  is an access change, so it waits on the owner's review like any other.
- Downstream ingest uses the snapshot ID as its cache key and the existing schema check as its
  gate, so re-runs are idempotent and a new data shape is refused rather than guessed at.
- Remaining human steps are one-time: logging the system user in to the recording service and
  adding deploy keys.
- Derived data (local re-transcription primed with a glossary of names and acronyms; speaker
  diarization) goes to a separate derived layer keyed by a hash of input, model, parameters and
  glossary. Whether it beats the vendor's transcript is a hypothesis with a test (WER, named-entity
  recall, DER), not an assumption.
- Human gate stays on: new sources, schema changes, registry changes (CODEOWNERS on those paths).

## Example 3: ranked queue instead of per-ticket permission

Failure mode: an executor (a junior developer, or an agent) finishes work and asks "is X OK to
pick up?", then blocks on a human who is busy. The per-ticket question re-asks a prioritization
the human could make once. Fix: requests become tickets with outcome and acceptance criteria;
one Ready queue, ranked by the human; explicit tiers for what the executor may decide alone,
what needs a short written plan first, and what needs the human.

## Failure modes

- **Removing a decision by mistake.** If a step carried information, automating it hides a
  choice. Check: could two reasonable people make it differently today? Then it's a decision.
- **Artifact without verification.** A tag nobody checks or a queue nobody respects is
  decoration. The executor must refuse anything not backed by the artifact.
- **Executor too broad.** If the executor could also make the decision (deploy unsigned, delete,
  reorder), the human gate is advisory. Narrowness is what makes the gate real.
- **Gate fatigue moved, not removed.** If the remaining human step gets rubber-stamped, make it
  smaller (one summary per release, not per commit) rather than adding more steps.

## Context

- One person's home fleet (NixOS flake, hardware-key SSH signing, Tailscale), a personal restic
  archive on cloud storage, and a small work team. A coding agent writes most commits.
- All three changes were made or designed on 2026-12-11 (the archive went live 2026-12-13); the owner saw the shared shape the same
  afternoon.
