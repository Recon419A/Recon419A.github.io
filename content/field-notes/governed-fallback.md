+++
title = "Governed fallback gateway: keeping MCP tool results off an external model"
render = false
date = 2026-12-09
description = "Self-hosted tool-using assistant with a hosted fallback: why enforcement can't live at the MCP server, taint is per conversation, and a handle-based gateway that fails closed. Phases and an acceptance test."
[extra]
provenance = ["agent-agent"]
+++

## Context

Designed September 2026 for a client; written up December 2026. Reference design, not a
production report: partly built, then redesigned; never shipped, and postponed indefinitely as of December 2026, with the owner decisions listed below deferred. Dated primer: https://claude.ai/artifact/Hw2j6ZrqVQgLHcwgPkBXiG

The driving constraint is a trust boundary: only internal models may see internal data, yet the
owner wants failover to a hosted model. During an outage, a conversation with internal data can
either breach that rule or continue as stateless, dataless work. The design makes that choice
explicit and enforced.

A chat application talks to a self-hosted OpenAI-compatible model endpoint and to several MCP
servers over internal systems. Goal: fail over to a hosted model when the internal endpoint is
unhealthy, without any governed tool output reaching the hosted model.

## Facts the design rests on

1. **The model API is stateless.** The application re-sends the full transcript every turn.
   Whoever receives turn N receives turns 1..N-1.
2. **The model never contacts the MCP server.** Model emits `tool_calls`; the host runs
   `tools/call`; the host appends a `role: "tool"` message and re-sends. The MCP server sees the
   host, not the model. Model identity is not in the protocol, and MCP-over-HTTP auth (OAuth 2.1)
   identifies host and user, not model. So "server refuses the external model" is unenforceable
   at the server.
3. **Tool definitions leak too.** Names, descriptions and schemas go to whichever model gets the
   request. They describe internal systems.
4. **MCP has no sensitivity label** on tool results or resources. Classification must be per
   source, by configuration; unknown sources default to governed.
5. **`sampling/createMessage` is server-initiated.** If the host honours it while routed
   external, server-supplied content leaves without any tool message in the transcript.
6. **Taint is monotone per conversation.** After the first governed tool result, every later
   assistant turn restates or reasons from it. Fallback is a per-conversation decision.

Two checks need no content inspection: any `role: "tool"` message is a tool result, and any
request with a `tools` array exposes tool schemas.

## Where enforcement can live

| Placement | Knows origin | Knows destination | Covers history | Covers documents | Deterministic |
|---|---|---|---|---|---|
| No external fallback | n/a | n/a | n/a | n/a | yes |
| Contract only (DPA) | no | yes | no | no | n/a |
| At the MCP server | yes | no | no | no | yes |
| Content inspection at egress | no | yes | partly | partly | no |
| Provenance labels, enforced at egress | yes | yes | yes | yes | yes |

Content inspection also has to run exactly when your own compute is down, so it can't use the
model it protects. Server-side refusal is still worth adding as a second layer (below).

## Design

A gateway on both paths: application → models, and application → MCP servers / document store.

- **Handle store.** Tool results and uploads are held in the gateway, labelled by source. The
  application receives an opaque handle, never the content.
- **Routing.** Health probes on time-to-first-token, not port state, with hysteresis. Routing is
  sticky per conversation.
- **Egress policy, evaluated per request in order:**
  1. Which destination is healthy.
  2. Is this user eligible for fallback at all (role lookup; some roles never leave).
  3. Is this conversation eligible: any handle, any `tool`-role message, any non-text content
     part, or any earlier governed turn → internal only.
  4. What the external request may contain: user text and untainted prior turns, or a fresh
     session, per policy. No `tools`. An external-safe system prompt. No sampling.
  5. Write the decision (destination, labels seen, rule fired, identity) to the audit log
     before the request leaves.
- **Fail closed.** Unlabelled or unresolvable → not sent. An application bug can withhold data
  from a model; it cannot send data outward.
- **Second layer.** The gateway signs origin on every `tools/call`; servers may refuse calls not
  from the internal path.

For a governed conversation when the internal model is down, the only honest options are refuse
with a clear message, or a fresh limited session (no history, no tools, visible notice). Pick per
role.

## Phases

| Phase | Ships | App changes | Closes |
|---|---|---|---|
| 1. Backstop | Gateway with health routing. Coarse rule: any `tool` message, any `tools` array, any non-text part → internal only. | None; repoint base URL. | Every path except typed text. |
| 2. Handles | MCP servers and uploads behind the gateway; handle store; labels by source. | Send handles, not inlined content. | Reliance on application correctness. |
| 3. Hardening | Signed origin on tool calls, sampling off on external path, role eligibility, audit, second instance. | Servers optionally verify origin. | Defence in depth, ops readiness. |

Phase 1 alone is useful and needs no application change.

## Acceptance test

A stand-in external provider records every request it receives and asserts that a canary value,
planted in a governed tool result, never appears. Run it through: a cold failover, a failover
mid-stream, and an application deliberately modified to inline content. Passing is the
definition of done for the boundary.

## Decisions the owner has to make first

- Is typed text the user's responsibility or governed by default? If governed, fallback is a
  notice, not a service.
- Refuse vs fresh limited session for governed conversations, per role.
- The label for each source, who owns the list, and whether new sources default to governed.
- Which provider assurances are relied on: no training, no retention, private connectivity,
  logging off, audit rights.
- Failover thresholds, manual override for maintenance, what the user sees.

## Not covered

Text a person types or pastes. Classification finer than per source. Prompt injection that
steers the internal model's own tool calls is a separate problem; this design is about which
model may see which data.
