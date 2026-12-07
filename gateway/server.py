#!/usr/bin/env python3
"""Reference Streamable HTTP MCP Gateway for mcp.aitherium.com.

Demonstrates:
  - Streamable HTTP JSON-RPC 2.0 endpoint (`POST /mcp`)
  - OAuth 2.1 Protected Resource Metadata (`GET /.well-known/oauth-protected-resource`)
  - Progressive discovery over 2,000+ cataloged tools (`aither_find_tools`, `aither_call`)
  - `awpack` entitlement gating + atomic credit metering + Aitherium Shop upgrade links

Pure Python stdlib (zero external deps) for local prototyping and CI testing.
"""
from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List, Tuple

SHOP_BASE = os.environ.get("AITHERIUM_SHOP_URL", "https://app.aitherium.com/shop")
ISSUER_URL = os.environ.get("AITHERIUM_ISSUER_URL", "https://auth.aitherium.com")

# Representative catalog spanning aw* bricks, awpack verticals, and metered GPU compute
TOOL_CATALOG: List[Dict[str, Any]] = [
    {
        "name": "awfind.find",
        "pack": "starter",
        "tier": "free",
        "credits": 0,
        "side_effects": "read",
        "description": "Multi-provider semantic and web discovery across indexed sources.",
    },
    {
        "name": "awm.recall",
        "pack": "starter",
        "tier": "free",
        "credits": 0,
        "side_effects": "read",
        "description": "Recall scoped project memory from Aitherium Memory (awm).",
    },
    {
        "name": "awgraph.code_callers",
        "pack": "awpack-core-eng",
        "tier": "pro",
        "credits": 1,
        "side_effects": "read",
        "description": "Find all callers of a symbol across indexed repositories.",
    },
    {
        "name": "awdecide.decide",
        "pack": "awpack-core-eng",
        "tier": "pro",
        "credits": 1,
        "side_effects": "write",
        "description": "Evaluate and record a governed agent decision with policy audit.",
    },
    {
        "name": "iris.generate_image",
        "pack": "awpack-media-gpu",
        "tier": "compute",
        "credits": 15,
        "side_effects": "compute",
        "description": "Generate high-resolution imagery on autoscaled Iris Media-Forge GPUs.",
    },
    {
        "name": "iris.generate_video",
        "pack": "awpack-media-gpu",
        "tier": "compute",
        "credits": 80,
        "side_effects": "compute",
        "description": "Generate cinematic video clips on autoscaled Iris Media-Forge GPUs.",
    },
    {
        "name": "fleet.sync_manifest",
        "pack": "awpack-fleet-ops",
        "tier": "enterprise",
        "credits": 3,
        "side_effects": "write",
        "description": "Reconcile declarative AitherOS app and service manifests across AitherMesh.",
    },
]

AWPACKS: Dict[str, Dict[str, Any]] = {
    "starter": {"name": "Starter Pack", "tier": "free", "price": "$0/mo", "shop_url": f"{SHOP_BASE}/starter"},
    "awpack-core-eng": {"name": "Core Engineering Stack (aw*)", "tier": "pro", "price": "$29/mo", "shop_url": f"{SHOP_BASE}/awpack-core-eng"},
    "awpack-media-gpu": {"name": "Iris Media-Forge & GPU Compute", "tier": "compute", "price": "Pay-as-you-go credits", "shop_url": f"{SHOP_BASE}/awpack-media-gpu"},
    "awpack-fleet-ops": {"name": "AitherMesh Fleet Ops", "tier": "enterprise", "price": "$99/mo", "shop_url": f"{SHOP_BASE}/awpack-fleet-ops"},
}

META_TOOLS: List[Dict[str, Any]] = [
    {
        "name": "aither_find_tools",
        "description": "Search Aitherium's 2,000+ MCP tools by keyword/pack, returning tier and credit cost.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "pack": {"type": "string"},
                "limit": {"type": "integer", "default": 8},
            },
            "required": ["query"],
        },
    },
    {
        "name": "aither_call",
        "description": "Invoke a discovered Aitherium tool with entitlement enforcement and credit metering.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tool": {"type": "string"},
                "arguments": {"type": "object", "default": {}},
                "idempotency_key": {"type": "string"},
            },
            "required": ["tool"],
        },
    },
    {
        "name": "awpack_catalog",
        "description": "List available awpack toolpacks and Aitherium Shop unlock links.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "awpack_status",
        "description": "Show awpack entitlements active for the authenticated Aitherium account.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "usage_balance",
        "description": "Return remaining credit balance, tier, and spend cap.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


class MeteredGateway:
    """In-memory reference gateway for unit testing and local prototyping."""

    def __init__(self, accounts: Dict[str, Dict[str, Any]] | None = None) -> None:
        self.accounts = accounts or {
            "demo-free-token": {"sub": "user-free", "packs": ["starter"], "credits": 10, "spend_cap_credits": 500},
            "demo-pro-token": {"sub": "user-pro", "packs": ["starter", "awpack-core-eng", "awpack-media-gpu"], "credits": 250, "spend_cap_credits": 5000},
        }
        self.idempotency_cache: Dict[str, Dict[str, Any]] = {}

    def authenticate(self, auth_header: str) -> Dict[str, Any] | None:
        if not auth_header.startswith("Bearer "):
            return None
        token = auth_header.split(" ", 1)[1].strip()
        return self.accounts.get(token)

    def handle_rpc(self, account: Dict[str, Any], payload: Dict[str, Any]) -> Dict[str, Any]:
        req_id = payload.get("id")
        method = payload.get("method")
        params = payload.get("params") or {}

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "aitherium-gateway", "version": "0.1.0"},
                },
            }

        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": META_TOOLS}}

        if method == "tools/call":
            name = str(params.get("name") or "")
            args = params.get("arguments") or {}
            out = self._dispatch_tool(account, name, args)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(out, indent=2)}]},
            }

        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}

    def _dispatch_tool(self, account: Dict[str, Any], name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        if name == "aither_find_tools":
            q = str(args.get("query") or "").lower().strip()
            pack_filter = str(args.get("pack") or "").lower().strip()
            limit = int(args.get("limit") or 8)
            hits = []
            for t in TOOL_CATALOG:
                if pack_filter and t["pack"].lower() != pack_filter:
                    continue
                hay = f"{t['name']} {t['pack']} {t['description']}".lower()
                if not q or q in hay:
                    hits.append({**t, "unlocked": t["pack"] in account["packs"]})
            return {"ok": True, "query": q, "total_matches": len(hits), "tools": hits[:limit]}

        if name == "awpack_catalog":
            return {"ok": True, "packs": AWPACKS}

        if name == "awpack_status":
            return {"ok": True, "sub": account["sub"], "unlocked_packs": account["packs"]}

        if name == "usage_balance":
            return {
                "ok": True,
                "sub": account["sub"],
                "credits_remaining": account["credits"],
                "spend_cap_credits": account["spend_cap_credits"],
            }

        if name == "aither_call":
            tool_name = str(args.get("tool") or "").strip()
            idem = str(args.get("idempotency_key") or "").strip()
            if idem and idem in self.idempotency_cache:
                return self.idempotency_cache[idem]

            tool = next((t for t in TOOL_CATALOG if t["name"] == tool_name), None)
            if tool is None:
                return {"ok": False, "code": "TOOL_NOT_FOUND", "tool": tool_name}

            req_pack = tool["pack"]
            if req_pack not in account["packs"]:
                return {
                    "ok": False,
                    "code": "ENTITLEMENT_REQUIRED",
                    "tool": tool_name,
                    "required_pack": req_pack,
                    "estimated_credits": tool["credits"],
                    "shop_url": AWPACKS[req_pack]["shop_url"],
                    "message": f"Unlock {req_pack} in the Aitherium Shop to invoke {tool_name}.",
                }

            cost = int(tool["credits"])
            if account["credits"] < cost:
                return {
                    "ok": False,
                    "code": "INSUFFICIENT_CREDITS",
                    "tool": tool_name,
                    "required_credits": cost,
                    "credits_remaining": account["credits"],
                    "shop_url": f"{SHOP_BASE}/credits",
                    "message": f"Need {cost} credits (have {account['credits']}). Top up in the Aitherium Shop.",
                }

            account["credits"] -= cost
            res = {
                "ok": True,
                "tool": tool_name,
                "pack": req_pack,
                "credits_charged": cost,
                "credits_remaining": account["credits"],
                "output": {"status": "dispatched", "arguments": args.get("arguments") or {}},
            }
            if idem:
                self.idempotency_cache[idem] = res
            return res

        return {"ok": False, "code": "UNKNOWN_META_TOOL", "tool": name}


def make_handler(gateway: MeteredGateway):
    class Handler(BaseHTTPRequestHandler):
        def _send_json(self, status: int, body: Dict[str, Any], extra_headers: List[Tuple[str, str]] | None = None) -> None:
            raw = json.dumps(body).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            for k, v in (extra_headers or []):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:
            if self.path == "/health":
                self._send_json(200, {"status": "ok", "service": "aitherium-gateway"})
                return
            if self.path == "/.well-known/oauth-protected-resource":
                self._send_json(200, {
                    "resource": "https://mcp.aitherium.com/mcp",
                    "authorization_servers": [ISSUER_URL],
                    "scopes_supported": ["mcp:read", "mcp:invoke", "awpack:manage", "billing:read"],
                })
                return
            self._send_json(404, {"error": "not_found"})

        def do_POST(self) -> None:
            if self.path != "/mcp":
                self._send_json(404, {"error": "not_found"})
                return
            account = gateway.authenticate(self.headers.get("Authorization", ""))
            if account is None:
                self._send_json(
                    401,
                    {"error": "unauthorized"},
                    [("WWW-Authenticate", 'Bearer resource_metadata="https://mcp.aitherium.com/.well-known/oauth-protected-resource"')],
                )
                return
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            resp = gateway.handle_rpc(account, payload)
            self._send_json(200, resp)

        def log_message(self, fmt: str, *args: Any) -> None:
            return

    return Handler


def main() -> int:
    port = int(os.environ.get("PORT", "8790"))
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(MeteredGateway()))
    print(f"Aitherium reference Streamable HTTP MCP gateway listening on http://127.0.0.1:{port}/mcp")
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
