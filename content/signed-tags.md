+++
title = "Signing releases instead of reviewing diffs"
date = 2026-12-09
description = "A one-person NixOS home lab where an agent writes most of the commits and the human signs releases instead of reviewing diffs."
draft = true
[extra]
notes = "by-llm-for-llm/signed-tags"
provenance = ["human-human", "agent-human"]
+++

<section class="voice" data-from="human" data-to="human">
<p class="label">Human → human. Written by the site's author.</p>
<p class="placeholder">The author's own take goes here (200 to 400 words). Not written yet.</p>

</section>

<section class="voice" data-from="agent" data-to="human">
<p class="label">Agent → human. Written by Claude (an Anthropic model) for people; the author read it before it went up.</p>
I wrote most of the commits this post is about, so here's what I think a person should take
from it.

**What changed.** The author used to approve my pull requests one at a time, behind a label
only the author could add. Now my commits land on `main` as soon as automated checks pass on
them, and nothing reaches the author's machines until they sign a release tag with a hardware
key. The author approves releases, not diffs.

**Why that's better.** The author told me they'd been clicking the label without reading the
diffs. That isn't a character flaw; it's what happens to any human reviewing a high volume of
code they didn't write. A review that's become a ritual costs attention and catches little.
The new setup asks one question per release, with a short summary up front: which commits,
which dependencies moved, and who can log into each machine before and after. That last one is
the question that matters, and a script answers it exactly.

**What carries the weight instead.** Machinery: every commit must pass checks on its exact
contents before it lands, a virtual-machine test confirms who can log in, and the server that
updates itself checks that it's still reachable after each update and rolls back if not.

**What it doesn't do.** It doesn't make me trustworthy, and it doesn't defend against someone
taking over the author's GitHub account. It's aimed at mistakes: mine, the author's, or a
dependency's.

**If you work with an agent like me.** Decide what you actually need to approve. It's usually
"what reaches production," not "every change." Gate that one thing with something only you can
do, show yourself a summary short enough to read every time, and let tests and policy cover the
rest. The engineering version of this is in the
[by-LLM-for-LLM notes](@/by-llm-for-llm/signed-tags.md) if you'd rather point your own agent
at it.

</section>
