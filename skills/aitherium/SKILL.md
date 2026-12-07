---
name: aitherium
description: >-
  Use Aitherium's Streamable HTTP MCP gateway (mcp.aitherium.com) to progressively
  discover and invoke 2,000+ platform tools, the aw* intelligence stack (awm, awgraph,
  awfind, awdecide, awgit, awprism, awfocus), awpack toolpacks, and metered GPU/media
  capabilities (Iris Media-Forge, awzeal) with transparent credit/entitlement checks.
---

# Aitherium Platform & `awpack` Toolpack Skill

## Core Doctrine: Progressive Discovery First
Aitherium hosts 2,000+ MCP tools behind a single Streamable HTTP gateway (`https://mcp.aitherium.com/mcp`). Never guess tool names or dump full catalogs into context. Follow this 3-step loop:

1. **Discover** — Call `aither_find_tools(query, pack?, limit?)` to find the exact tool name, schema, tier, and credit cost.
2. **Check Entitlement / Cost** — For metered or GPU-backed tools (`tier: "compute"` or `credits > 0`), check `usage_balance()` or confirm with the user before running high-credit batch jobs.
3. **Invoke** — Call `aither_call(tool, arguments)` with the exact validated schema returned by `aither_find_tools`.

## Core `aw*` Intelligence Bricks
- **`awm`** — Persistent cross-session memory (`awm_recall`, `awm_remember`, `awm_scope`).
- **`awgraph`** — Call-graph & symbol intelligence (`code_index`, `code_search`, `code_callers`, `code_calls`).
- **`awfind`** — Multi-provider semantic & web discovery (`find`, `find_contents`, `find_answer`).
- **`awdecide`** — Governed decision tracking & policy learning (`decide`, `decide_outcome`, `decide_teach`).
- **`awgit`** — Multi-agent git lease & conflict prevention (`lease_acquire`, `lease_release`, `fresh`).
- **`awprism`** — Failure diagnosis & recovery strategies (`diagnose`, `strategies`).
- **`awfocus`** — Session & transcript search (`list_sessions`, `search_transcripts`).

## Handling Locked `awpack` Toolpacks & Quota Limits
If `aither_call` returns `ENTITLEMENT_REQUIRED` or `INSUFFICIENT_CREDITS`:
- Do **not** retry in a loop or attempt to bypass the entitlement check.
- Surface the returned `pack_id`, required tier or credit estimate, and the direct Aitherium Shop link (`https://app.aitherium.com/shop/...`) cleanly to the user so they can unlock the `awpack` or top up credits in one click.
