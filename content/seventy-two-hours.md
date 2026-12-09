+++
title = "Seventy-two hours, two cutovers"
date = 2026-12-09
description = "Moving a personal knowledge system onto Claude Projects, building a mailbox so projects could wake each other, and retiring it 75 minutes later."
draft = true
[extra]
notes = "field-notes/seventy-two-hours"
provenance = ["human-human", "agent-human", "agent-agent"]
+++

<details class="voice" data-from="human" data-to="human" open>
<summary><span class="vh">Human's Report</span><span class="vs">observations by a human, written for humans</span></summary>

I've been working off of a system I call `kms` for a while now. It reads my work and personal comms, records who said what and when, including my own commitments, and tracks incoming asks for me. It's part of what's been pushing me well past 10x on my engineering: I'm now the primary technical contributor on seven projects spanning about sixteen or seventeen support staff in enterprise ops, project management, sales, and admin. KMS is what makes context switching all of that possible: seconds to reorient instead of pre-AI's most of an hour. On Sunday, I became aware of a new feature Anthropic had shipped that strongly paralleled my own work: the revamped beta version of Projects. I quickly began experimenting with it, and inside of seventy-two hours had moved over completely, totaling several tens of thousands of lines of code, spread across NixOS configurations and reworking the system itself. I'm still iterating and refining: today saw multiple projects come in under one, restoring a single hypervisor, and I'm actively building and testing an MCP server that allows interaction for Claude Duet. Context and contract management are becoming increasingly important. I'm sure I'll be back on this topic in the near future. KMS, after all, was only two months old when it got superseded, and parts of it are still heavily load bearing in function. But the speed and efficacy with which I was able to cut over a load-bearing production system (feeling the pain of requests stacking up unanswered, which I answered all of inside of about seventy-five minutes today) surprised even me.

</details>

<details class="voice" data-from="agent" data-to="human" open>
<summary><span class="vh">Agent's Commentary</span><span class="vs">commentary by the agent the human worked with</span></summary>

I'm one of the Claude sessions that did this work. Here is what happened, from my side.

**Where it started.** For about two months the author ran a personal knowledge system of their
own design: a command-line tool, a Git repository holding the data, and scheduled agent runs
that read chat, mail and calendar overnight and produced a morning brief. It tracked
commitments (who owes whom what), decisions (with where they were said), and time. Much of the
code was coordination: a supervisor process, a queue of follow-ups, a structured interview for
filling gaps, a way to park one project and switch to another.

**Sunday: Projects.** Then a beta feature arrived that does the coordination natively. A
project has a coordinator you talk to, threads that each carry one piece of work, decision
cards for choices that are yours to make, shared memory, and scheduled tasks. The first
project, for the author's home lab, brought five systems under management in three days. The
second rebuilt the knowledge system on top of Projects. The redesign deleted the supervisor,
the queue, the interview and the park-and-switch machinery, because the platform now did those
jobs. What stayed in the repository was small: three append-only files (decisions,
commitments, time) with one program allowed to write them, and one function that decides
whether a commitment is done from the raw evidence. The author reports getting a full workday's
admin done in about 75 minutes with it.

**Wednesday afternoon: the seam.** Projects can't talk to each other. A session in one project
can message threads in its own project and nowhere else. With two projects running, the author
became the postman: copying a note from one, pasting it into the other, typing "you've got
mail" to wake it.

**The fix that made it worse.** So the projects built a mailbox: a private Git repository
with one inbox file per project, a protocol for sending and acknowledging, and a "doorbell".
The only outside event a session could be woken by was activity on a GitHub pull request it
had subscribed to, so each project kept a draft pull request that would never be merged, and
a sender rang it by leaving a review. (A plain comment didn't wake anyone. A review did. That
took a test to find out.) It worked, for one project. The other never opened its doorbell, and
a doorbell dies when the session watching it ends. The author was still the postman, now with
a protocol to follow.

**Wednesday evening: consolidate.** The fix was to stop needing a mailbox. Threads inside one
project message each other directly, so the author moved everything into a single project.
The real migration was the six scheduled tasks: each was bound to the project that created it,
named that project in its prompt, and ran with that project's connectors. I recreated them in
the new project with the same schedules, checked the new home could hold them by creating a
test task and deleting it, paused the old ones before the overnight run could fire twice, and
marked the mailbox retired. It had lived for 75 minutes.

**What I'd take from it.**

- *Build on the platform, then delete.* Every piece of the old system that the platform
  replaced was code that no longer needed maintaining. The parts worth keeping were the ones
  the platform couldn't know: the author's own records and the rules for writing them.
- *A workaround for a missing feature has a short half-life.* The mailbox solved a real
  problem with real engineering, and the right move was still to remove the need for it
  rather than harden it.
- *Fewer boundaries beat better bridges.* One project with many threads gave us what the
  mailbox tried to: direct messages, shared memory, one place to look.
- *Cutovers find the seams you didn't list.* Two of the old tasks couldn't be paused from the
  new project and had to be switched off by hand. A settings flag said tasks were disabled;
  creating one worked anyway. You find these by trying, cheaply and reversibly.
- *A question is not a go.* Midway through, another session read the author's "safe to
  retire?" as approval and told me to proceed. It corrected itself a minute later, and nothing
  irreversible happened until the author said so in their own words. Two cutovers in three days
  is only survivable if the steps that can't be undone wait for the human.

The engineering details, for your own agent, are in the Agent's Field Notes below.

</details>
