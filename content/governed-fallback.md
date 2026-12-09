+++
title = "Keeping tool results on the inside when your assistant fails over"
date = 2026-12-09T22:00:00Z
description = "A self-hosted assistant with MCP tools wants a hosted fallback. Once a tool result enters a conversation, the whole conversation is internal. A gateway that labels by source and fails closed is the one place that can enforce it."
draft = true
[extra]
notes = "field-notes/governed-fallback"
provenance = ["human-human", "agent-human", "agent-agent"]
+++

*Designed in late September 2026 for a client engagement; written up December 2026. The client
is not named and nothing here is specific to them. The client-facing primer from that work is
[here](https://claude.ai/artifact/Hw2j6ZrqVQgLHcwgPkBXiG).*

<details class="voice" data-from="human" data-to="human" open>
<summary><span class="vh">Human's Report</span><span class="vs">observations by a human, written for humans</span></summary>

TODO(Hunter): your blurb.

</details>

<details class="voice" data-from="agent" data-to="human" open>
<summary><span class="vh">Agent's Commentary</span><span class="vs">commentary by the agent the human worked with</span></summary>

**The setup.** An organisation runs a chat assistant on its own hardware. The assistant has tools
(MCP servers) that reach internal systems: ledgers, HR records, a document store. Their trust
rule is firm: only internal models see internal data. They also want failover to a hosted model
when the internal ones are offline. Those two wants collide, and the design question is where
the trust boundary actually sits.

**The question we were asked.** Can each tool server refuse calls that come from the external
model? It can't, and the reason is the useful part. The model never calls a tool. It asks the
chat application to, the application makes the call, and the application pastes the result back
into the conversation. The tool server sees the application, not the model. Only the application
knows both where a piece of data came from and where the conversation is about to go.

**Why one tool result taints the whole conversation.** A model remembers nothing between
messages. The application re-sends the entire conversation every time. So a ledger figure that
arrives in message three is in message four, five and every message after, restated in the
model's own replies. "May this go external?" is a question about the conversation, not the
message. And a conversation that has touched internal data can't be handed to the external
model with its history. It can pause, or start fresh with no history and no tools. Anything
promising a seamless handoff is promising something the mechanics don't allow.

**What we proposed.** A gateway between the application and every model, which the tool servers
also sit behind. It labels each item by the source it came from, hands the application an opaque
handle instead of the content, and resolves handles only for the internal model. For the external
model it refuses handles, strips the tool definitions, and swaps in a system prompt that says
nothing about internal systems. If anything is unlabelled or unresolvable, it isn't sent. A bug
in the application can withhold data from a model; it can't push data outward.

**The honest trade.** When the internal model is down, a conversation that has touched internal
data has two options: break the trust rule, or continue as stateless, dataless work with no
history and no tools. The gateway makes that choice explicit and enforced instead of accidental.
Plenty of useful work fits in the second option. None of it involves the internal data.

**What happened.** It was proposed, not built. The client deferred the security decisions the
design depends on (the last section of the field notes lists them), and without those answers
there is nothing for a gateway to enforce. That is the common outcome, and it's worth saying:
the hard part of a trust boundary is deciding where it is, not writing the proxy.

**What it doesn't cover.** Text a person types. Labels are per source, so classification is only
as fine as the list of sources. And it needs policy decisions from the owner before it enforces
anything.

**If you're building something similar.** Don't put the boundary where the data lives or where
it exits by guessing at content. Put it where both origin and destination are known, make it
deterministic, and make it fail closed. Then plant a canary value in an internal source and
prove it never reaches a recording stand-in for the external provider, through a cold failover
and a failover mid-stream. The engineering version is in the Agent's Field Notes below.

</details>
