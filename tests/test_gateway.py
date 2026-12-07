"""Tests for the Aitherium plugin manifest and reference Streamable HTTP MCP gateway."""
from __future__ import annotations

import json
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gateway.server import MeteredGateway

ROOT = Path(__file__).resolve().parent.parent


def test_plugin_manifest_and_mcp_config():
    allowed = {
        "name", "displayName", "version", "description", "logo",
        "suggestedPrompts", "author", "homepage", "repository", "disabled",
    }
    manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    assert not (set(manifest) - allowed)
    assert manifest["name"] == "aitherium"
    assert (ROOT / manifest["logo"]).is_file()

    mcp = json.loads((ROOT / "mcp_config.json").read_text(encoding="utf-8"))
    assert mcp["mcpServers"]["aitherium"]["url"] == "https://mcp.aitherium.com/mcp"


def test_free_tier_entitlement_gate_returns_shop_url():
    gw = MeteredGateway()
    acct = gw.authenticate("Bearer demo-free-token")
    assert acct is not None

    resp = gw.handle_rpc(acct, {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": "aither_call", "arguments": {"tool": "iris.generate_video"}},
    })
    body = json.loads(resp["result"]["content"][0]["text"])
    assert body["ok"] is False
    assert body["code"] == "ENTITLEMENT_REQUIRED"
    assert body["required_pack"] == "awpack-media-gpu"
    assert "app.aitherium.com/shop/awpack-media-gpu" in body["shop_url"]


def test_pro_tier_credit_metering_and_idempotency():
    gw = MeteredGateway()
    acct = gw.authenticate("Bearer demo-pro-token")
    assert acct is not None
    start_credits = acct["credits"]

    req = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {
            "name": "aither_call",
            "arguments": {"tool": "iris.generate_image", "arguments": {"prompt": "neon owl"}, "idempotency_key": "req-123"},
        },
    }
    r1 = json.loads(gw.handle_rpc(acct, req)["result"]["content"][0]["text"])
    r2 = json.loads(gw.handle_rpc(acct, req)["result"]["content"][0]["text"])
    assert r1["ok"] is True
    assert r1["credits_charged"] == 15
    assert r2 == r1
    assert acct["credits"] == start_credits - 15
