"""Unit tests for AxiomDesk standalone MCP server."""

from __future__ import annotations

import httpx

import mcp_server


def test_initialize_and_tools_list() -> None:
    init = mcp_server.handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init is not None
    assert init["result"]["serverInfo"]["name"] == "axiomdesk-mcp"

    tl = mcp_server.handle_rpc_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert tl is not None
    names = {t["name"] for t in tl["result"]["tools"]}
    assert {
        "get_public_market_pulse",
        "get_live_arbitrage_signals",
        "get_deribit_iv_surface",
        "claim_trial_key",
        "get_pricing_and_checkout",
        "create_onchain_order",
    }.issubset(names)


def test_tool_calls_with_mock_transport() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/public/teaser":
            return httpx.Response(200, json={"market_snapshot": {"btc_iv_30d_pct": 42.1}})
        if request.url.path == "/api/v1/trial":
            return httpx.Response(200, json={"raw_key": "axm_trial_123456", "credits_remaining": 10})
        if request.url.path == "/api/v1/signals":
            if request.headers.get("X-API-Key") == "axm_trial_123456":
                return httpx.Response(200, json={"count": 1, "credits_remaining": 9, "signals": []})
            return httpx.Response(402, json={"error": "payment_required"})
        if request.url.path == "/api/v1/orders":
            return httpx.Response(200, json={"order": {"order_id": "ord_test", "chain": "bsc_usdt"}})
        return httpx.Response(404, json={"error": "not_found"})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    mcp_server.API_KEY = ""
    res_pulse = mcp_server.call_tool("get_public_market_pulse", {}, client=client)
    assert res_pulse["status"] == 200
    assert res_pulse["data"]["market_snapshot"]["btc_iv_30d_pct"] == 42.1

    res_402 = mcp_server.call_tool("get_live_arbitrage_signals", {}, client=client)
    assert res_402["status"] == 402

    res_trial = mcp_server.call_tool("claim_trial_key", {}, client=client)
    assert res_trial["status"] == 200
    assert mcp_server.API_KEY == "axm_trial_123456"

    res_ok = mcp_server.call_tool("get_live_arbitrage_signals", {}, client=client)
    assert res_ok["status"] == 200
    assert res_ok["data"]["credits_remaining"] == 9

    res_ord = mcp_server.call_tool("create_onchain_order", {"plan": "pro", "chain": "bsc_usdt"}, client=client)
    assert res_ord["status"] == 200
    assert res_ord["data"]["order"]["chain"] == "bsc_usdt"
