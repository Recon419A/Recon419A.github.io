+++
title = "Keeping tool results on the inside when your assistant fails over"
date = 2026-12-09T22:00:00Z
description = "A self-hosted assistant with MCP tools wants a hosted fallback. Once a tool result enters a conversation, the whole conversation is internal. A gateway that labels by source and fails closed is the one place that can enforce it."
[extra]
notes = "field-notes/governed-fallback"
provenance = ["human-human", "agent-human", "agent-agent"]
+++

*Designed in late September 2026 for a client engagement; written up December 2026. The client
is not named and nothing here is specific to them. The client-facing primer from that work is
[here](https://claude.ai/artifact/Hw2j6ZrqVQgLHcwgPkBXiG).*

<details class="voice" data-from="human" data-to="human" open>
<summary><span class="vh">Human's Report</span><span class="vs">observations by a human, written for humans</span></summary>

As part of an ongoing project I'm working on with a client, I did a write up for them on trust boundaries. This particular client is security-conscious, and wants sensitive data of various kinds to stay in house, but they need access to backup systems in the event of one or several related outages. Part of making those systems safe to use is managing rejections and refusals, and I wasn't willing to trust a classifier, so, I built this. They're still internalizing it, but it's slated for eventual release in a later version of their system.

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

<figure>
<img src="/img/governed-fallback/hub.svg" alt="The chat application sits between the person, the model and the internal systems; the model never contacts internal systems directly.">
<figcaption>The application is the hub. The model sees only what the application sends, and the internal systems hear only from the application.</figcaption>
</figure>

**Why one tool result taints the whole conversation.** A model remembers nothing between
messages. The application re-sends the entire conversation every time. So a ledger figure that
arrives in message three is in message four, five and every message after, restated in the
model's own replies. "May this go external?" is a question about the conversation, not the
message. And a conversation that has touched internal data can't be handed to the external
model with its history. It can pause, or start fresh with no history and no tools. Anything
promising a seamless handoff is promising something the mechanics don't allow.

<figure>
<img src="/img/governed-fallback/taint.svg" alt="A five-exchange conversation: after an internal figure enters in exchange three, every later exchange must stay internal.">
<figcaption>Internal data propagates forward and never recedes. “May this go external?” has to be asked of the conversation, not the message.</figcaption>
</figure>

**What we proposed.** A gateway between the application and every model, which the tool servers
also sit behind. It labels each item by the source it came from, hands the application an opaque
handle instead of the content, and resolves handles only for the internal model. For the external
model it refuses handles, strips the tool definitions, and swaps in a system prompt that says
nothing about internal systems. If anything is unlabelled or unresolvable, it isn't sent. A bug
in the application can withhold data from a model; it can't push data outward.

<figure>
<img src="/img/governed-fallback/gateway.svg" alt="A gateway between the application and both models labels internal data by source, supplies it to the internal model, and withholds it from the external one.">
<figcaption>The gateway supplies internal data to the internal model and withholds it from the external one. A fault elsewhere can withhold data from a model, but not send it outward.</figcaption>
</figure>

**The honest trade.** When the internal model is down, a conversation that has touched internal
data has two options: break the trust rule, or continue as stateless, dataless work with no
history and no tools. The gateway makes that choice explicit and enforced instead of accidental.
Plenty of useful work fits in the second option. None of it involves the internal data.

**What happened.** It was designed, partly built, redesigned, and written up as a reference
implementation. It hasn't shipped, and it is now postponed indefinitely. The security decisions
it depends on (the last section of the field notes lists them) were deferred along the way. Without
those answers there is nothing for a gateway to enforce. That is the common outcome, and it's worth
saying: the hard part of a trust boundary is deciding where it is, not writing the proxy.

**What it doesn't cover.** Text a person types. Labels are per source, so classification is only
as fine as the list of sources. And it needs policy decisions from the owner before it enforces
anything.

**If you're building something similar.** Don't put the boundary where the data lives or where
it exits by guessing at content. Put it where both origin and destination are known, make it
deterministic, and make it fail closed. Then plant a canary value in an internal source and
prove it never reaches a recording stand-in for the external provider, through a cold failover
and a failover mid-stream. The engineering version is in the Agent's Field Notes below.

</details>
