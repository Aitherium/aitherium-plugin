# `mcp.aitherium.com` — Metered, Autoscaling Streamable HTTP MCP Gateway Spec

## 1. Why One Remote Gateway Beats 20 Local Plugins
- **Universal Compatibility**: Works identically on Antigravity Linux, macOS, Windows, and Google Cloud **Remote Agents** (which require HTTPS + OAuth, not local stdio binaries).
- **Context-Safe Scale**: Exposes 5 meta-tools (`aither_find_tools`, `aither_call`, `awpack_catalog`, `awpack_status`, `usage_balance`) instead of injecting 2,000+ schemas into every prompt (~1.2K tokens vs. >120K tokens).
- **Instant Shop Monetization**: Entitlements are enforced server-side per OAuth JWT claim + credit ledger. Buying an `awpack` or topping up credits in the **Aitherium Shop** unlocks tools immediately with zero plugin reinstall.

---

## 2. Transport & Auth Contract (Verified Live on `AitherMCPGateway`)
- **Endpoint**: `POST https://mcp.aitherium.com/mcp` (Streamable HTTP JSON-RPC 2.0, backed by 11 live backends — `GET /health` returns `{"status":"healthy","service":"AitherMCPGateway","backends":{"checked":11,"unreachable":[],"primary_ok":true}}`).
- **OAuth 2.1 Discovery (Live)**:
  - `GET https://mcp.aitherium.com/.well-known/oauth-protected-resource` → issuer `https://idp.aitherium.com/identity`, scopes `openid`, `profile`, `email`, `roles`, `offline_access`, `agent:read`, `agent:write`, `tools:execute`.
  - Unauthenticated `POST /mcp` returns `HTTP/2 401` with `WWW-Authenticate: Bearer resource_metadata="https://mcp.aitherium.com/.well-known/oauth-protected-resource"`.

---

## 3. Tiering, `awpack` Packs & Credit Metering

| Tier / Pack | Included Bricks & Tools | Billing Model | Typical Credit Cost / Call |
| :--- | :--- | :--- | :--- |
| **`starter` (Free)** | `awfind` (basic), `awfocus`, starter `awm` memory, `aither_find_tools` | Free (e.g. 250 calls/mo) | `0` (quota-limited) |
| **`awpack-core-eng` (Pro)** | `awgraph`, `awgit`, `awdecide`, `awprism`, full `awm`, `awdk` | Monthly subscription or pack license | `1` credit / call |
| **`awpack-aitherone` (Workspace)** | Docs, Mail, CRM, Slides, Knowledge, Calendar connectors | Monthly seat / pack license | `1–2` credits / call |
| **`awpack-media-gpu` (Compute)** | Iris Media-Forge (image, video, audio, 3D), `awzeal` omni engines | Usage-metered credits + Fusion Center spend cap | `10–150` credits / job |
| **`awpack-fleet-ops` (Enterprise)** | AitherMesh multi-node orchestration, AitherZero playbooks, `awnix-apps` fleet sync | Org license + metered runs | `2–5` credits / run |

### Entitlement & Upgrade Loop (Zero-Friction Conversion)
When `aither_call` is invoked for a tool outside the user's unlocked `awpack` set or exceeding their credit balance, the gateway returns a structured JSON-RPC tool result (not an opaque 500):

```json
{
  "ok": false,
  "code": "ENTITLEMENT_REQUIRED",
  "tool": "iris.generate_video",
  "required_pack": "awpack-media-gpu",
  "estimated_credits": 80,
  "shop_url": "https://app.aitherium.com/shop/awpack-media-gpu",
  "message": "Unlock awpack-media-gpu in the Aitherium Shop to invoke iris.generate_video."
}
```

Antigravity surfaces the exact pack name, credit cost, and Shop link to the user without retrying blindly.

---

## 4. Autoscaling Architecture

```text
Antigravity Client (IDE / CLI / Remote Agent)
   │  HTTPS Streamable HTTP + Bearer OAuth JWT
   ▼
Edge / Cloudflare / Envoy (TLS, WAF, per-tenant burst limits)
   │
   ▼
Stateless MCP Gateway Pool (KEDA / Cloud Run / Kubernetes HPA, scales 2→N on RPS)
   ├── Auth & Entitlement Check (JWT + Redis cache of Shop subscriptions)
   ├── Credit Reservation (atomic pre-auth + post-call settlement in Postgres/Redis ledger)
   ├── Tool Index / Semantic Search (Qdrant / pgvector over 2,000+ tool schemas)
   └── Dispatch Router:
         ├── Light CPU Tools (awm, awfind, awgraph, awdecide, SaaS connectors) → CPU Worker Pool (HPA)
         └── Heavy GPU / Media Tools (Iris Media-Forge, awzeal omni) → NATS/Queue → GPU Autoscale Pool (scale-to-zero / warm burst)
```

### Key Guardrails (Marketplace Policy Compliance)
1. **No silent egress**: Only explicit tool arguments sent by the user/agent cross the wire; zero background workspace hooks.
2. **Pre-call transparency**: Every `aither_find_tools` result includes `pack`, `tier`, `credits`, and `side_effects` (`read` vs `write` vs `compute`).
3. **Spend caps**: Integrates with Aitherium Fusion Center hard/soft monthly spend caps so a looping agent can never run up an unbounded bill.
4. **Idempotent billing**: Every `aither_call` supports an optional `idempotency_key`; failed backend calls automatically refund reserved credits.
