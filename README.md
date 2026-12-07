# Aitherium Plugin for Antigravity

One flagship Antigravity plugin connecting agents on **macOS, Windows, Linux, and Remote Agents** to Aitherium's **2,000+ MCP tools**, **`aw*` intelligence stack**, **`awpack` toolpacks**, and **metered GPU/media engines** via Streamable HTTP (`https://mcp.aitherium.com/mcp`).

## Install

```bash
agy plugin install https://github.com/Aitherium/aitherium-plugin
```

Sign in with your **Aitherium** account when prompted (OAuth 2.1). Your active **Aitherium Shop** `awpack` entitlements and credit balance apply automatically—no reinstall required when unlocking new packs.

## Meta-Tool Surface (Context-Safe)

Instead of loading 2,000+ tool schemas into context, the gateway exposes 5 progressive-discovery and metering tools:

| Tool | Purpose |
| :--- | :--- |
| `aither_find_tools` | Semantic & keyword search across 2,000+ tools with schema, tier, and credit cost |
| `aither_call` | Metered, entitlement-checked invocation of any discovered tool |
| `awpack_catalog` | Browse available `awpack` toolpacks (Starter, Pro, Vertical, Compute/GPU) |
| `awpack_status` | List packs unlocked on the authenticated account |
| `usage_balance` | Inspect remaining monthly quota, credit balance, and Fusion Center spend cap |

## Architecture & Gateway Spec

See [docs/GATEWAY_SPEC.md](docs/GATEWAY_SPEC.md) for the full `mcp.aitherium.com` Streamable HTTP, OAuth 2.1, metering, autoscaling, and Aitherium Shop entitlement architecture, plus the runnable reference gateway in [gateway/server.py](gateway/server.py).

## Support

- Website: https://aitherium.com
- Support: support@aitherium.com
