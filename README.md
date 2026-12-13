# AxiomDesk MCP Server
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-420358249q-hub-axiomdesk-mcp-ad5c53a8/badge.svg)](https://www.tensorblock.co/mcp/servers/github-420358249q-hub-axiomdesk-mcp-ad5c53a8)


Official Model Context Protocol (MCP) server (both **Hosted Streamable HTTP** and local **stdio** transport) for **AxiomDesk** — real-time prediction market & crypto options arbitrage intelligence.

## Hosted Streamable HTTP (Zero Install)

- **Endpoint**: `https://opponent-ntsc-guy-hiking.trycloudflare.com/mcp`
- **MCP Server Card**: [`/.well-known/mcp/server-card.json`](https://opponent-ntsc-guy-hiking.trycloudflare.com/.well-known/mcp/server-card.json)
- **Auth**: Optional `X-API-Key` header (no key needed for `get_public_market_pulse`, `claim_trial_key`, and `create_onchain_order`).

```json
{
  "mcpServers": {
    "axiomdesk": {
      "type": "streamable-http",
      "url": "https://opponent-ntsc-guy-hiking.trycloudflare.com/mcp"
    }
  }
}
```

## Capabilities

- **Deribit Options IV Bridge**: Compares live Deribit 2D implied volatility surfaces (Black-Scholes digitals, Breeden-Litzenberger call-spread replication, and GBM reflection-principle one-touch barriers) against Polymarket CLOB & Kalshi orderbooks.
- **Cross-Venue Polymarket ↔ Kalshi Arbitrage**: Fee-adjusted spreads with 2026 parabolic taker/maker fee math.
- **NegRisk & Bucket Structural Parity**: Complete-set Dutch books and monotonicity implication spreads.
- **Deribit Cash-and-Carry & Perpetual Funding**: Delta-neutral annualized basis yields.
- **HTTP 402 + Autonomous On-Chain Settlement**: Supports instant 10-call free developer trial (`/api/v1/trial`) and automated BEP20 (USDT/USDC), Polygon (USDC/USDT), and Base (USDC) checkout.

## Local Stdio Quickstart

```bash
pip install -e .
export AXIOM_API_BASE="https://opponent-ntsc-guy-hiking.trycloudflare.com"
# Optional: supply your key, or call the `claim_trial_key` MCP tool for 10 free live calls
export AXIOM_API_KEY="axm_..."
python3 mcp_server.py
```

## Tools Exposed

1. `get_public_market_pulse()` — Free zero-auth Deribit BTC/ETH 30d IV, venue health, and top redacted spread previews
2. `claim_trial_key()` — Instant 10-credit free API key (`axm_...`) per IP every 24h
3. `get_live_arbitrage_signals(engine, min_edge_pct)` — Full fee-adjusted multi-leg arbitrage & EV signals (`X-API-Key` / 1 credit)
4. `get_deribit_iv_surface(asset)` — Live Deribit BTC or ETH implied volatility smile (`X-API-Key` / 1 credit)
5. `create_onchain_order(plan, chain, customer_label)` — Self-serve invoice on `bsc_usdt`, `bsc_usdc`, `polygon_usdc`, `polygon_usdt`, or `base_usdc`
6. `get_pricing_and_checkout()` — HTTP 402 tier metadata & supported rails (stdio client)

## License

MIT
