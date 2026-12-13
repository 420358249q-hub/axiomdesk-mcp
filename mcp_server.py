#!/usr/bin/env python3
"""AxiomDesk MCP Server — Real-Time Prediction Market & Deribit IV Arbitrage Tools for AI Agents.

Supports stdio JSON-RPC 2.0 MCP protocol for Claude Desktop, Cursor, Antigravity, and autonomous trading agents.
Default API base: https://opponent-ntsc-guy-hiking.trycloudflare.com (override with AXIOM_API_BASE).
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any

import httpx

DEFAULT_API_BASE = "https://opponent-ntsc-guy-hiking.trycloudflare.com"
API_BASE = os.environ.get("AXIOM_API_BASE", DEFAULT_API_BASE).rstrip("/")
API_KEY = os.environ.get("AXIOM_API_KEY", "").strip()

TOOLS = [
    {
        "name": "get_public_market_pulse",
        "description": (
            "Free zero-auth market pulse: live Deribit BTC/ETH 30d ATM IV, venue health, "
            "verified shadow portfolio stats, and redacted top arbitrage spreads."
        ),
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_live_arbitrage_signals",
        "description": (
            "Fetch live post-fee quantitative arbitrage signals across Deribit Options IV (One-Touch & Breeden-Litzenberger), "
            "Polymarket CLOB, Kalshi, NegRisk Dutch Books, and Futures Basis Carry."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "engine": {
                    "type": "string",
                    "enum": ["all", "options_bridge", "basis_carry", "bucket_axiom", "cross_venue", "yield_mm"],
                    "default": "all",
                },
                "min_edge_pct": {"type": "number", "default": 3.0},
            },
        },
    },
    {
        "name": "get_deribit_iv_surface",
        "description": "Fetch live Deribit BTC or ETH 2D implied volatility smile and 30-day ATM IV.",
        "inputSchema": {
            "type": "object",
            "properties": {"asset": {"type": "string", "enum": ["BTC", "ETH"], "default": "BTC"}},
            "required": ["asset"],
        },
    },
    {
        "name": "claim_trial_key",
        "description": "Claim a free 10-call AxiomDesk developer API key (1 per IP / 24h) when AXIOM_API_KEY is unset.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_pricing_and_checkout",
        "description": "Fetch HTTP 402 pricing tiers and supported BEP20 (USDT/USDC), Polygon, and Base on-chain checkout rails.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "create_onchain_order",
        "description": "Create an autonomous on-chain stablecoin invoice (BEP20 USDT/USDC, Polygon USDC/USDT, or Base USDC).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "plan": {"type": "string", "enum": ["starter", "pro", "institutional"], "default": "pro"},
                "chain": {"type": "string", "enum": ["bsc_usdt", "bsc_usdc", "polygon_usdc", "polygon_usdt", "base_usdc"], "default": "bsc_usdt"},
                "customer_label": {"type": "string", "default": "MCP-Agent"},
            },
        },
    },
]


def call_tool(name: str, args: dict[str, Any], *, client: httpx.Client | None = None) -> dict[str, Any]:
    global API_KEY
    headers = {"X-API-Key": API_KEY} if API_KEY else {}
    own_client = client is None
    http = client or httpx.Client(timeout=15.0)
    try:
        if name == "get_public_market_pulse":
            r = http.get(f"{API_BASE}/api/public/teaser")
            return {"status": r.status_code, "data": r.json()}
        if name == "get_live_arbitrage_signals":
            r = http.get(
                f"{API_BASE}/api/v1/signals",
                params={"engine": args.get("engine", "all"), "min_edge_pct": args.get("min_edge_pct", 3.0)},
                headers=headers,
            )
            return {"status": r.status_code, "data": r.json()}
        if name == "get_deribit_iv_surface":
            asset = str(args.get("asset", "BTC")).upper()
            r = http.get(f"{API_BASE}/api/v1/options-surface/{asset}", headers=headers)
            return {"status": r.status_code, "data": r.json()}
        if name == "claim_trial_key":
            r = http.post(f"{API_BASE}/api/v1/trial")
            data = r.json()
            if r.status_code == 200 and data.get("raw_key"):
                API_KEY = data["raw_key"]
            return {"status": r.status_code, "data": data}
        if name == "get_pricing_and_checkout":
            r = http.get(f"{API_BASE}/api/v1/pricing")
            return {"status": r.status_code, "data": r.json()}
        if name == "create_onchain_order":
            r = http.post(
                f"{API_BASE}/api/v1/orders",
                json={
                    "plan": args.get("plan", "pro"),
                    "chain": args.get("chain", "bsc_usdt"),
                    "customer_label": args.get("customer_label", "MCP-Agent"),
                },
            )
            return {"status": r.status_code, "data": r.json()}
        raise ValueError(f"Unknown tool: {name}")
    finally:
        if own_client:
            http.close()


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "axiomdesk-mcp", "version": "3.1.0"},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        out = call_tool(params.get("name", ""), params.get("arguments") or {})
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"content": [{"type": "text", "text": json.dumps(out, indent=2)}]},
        }
    if req_id is None:
        return None
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        resp = handle_rpc_request(json.loads(line))
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
