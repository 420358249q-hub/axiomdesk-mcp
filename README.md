# AxiomDesk MCP Server

Official Model Context Protocol (MCP) stdio server & Python client for **AxiomDesk** — real-time prediction market & crypto options arbitrage intelligence.

## Capabilities

- **Deribit Options IV Bridge**: Compares live Deribit 2D implied volatility surfaces (Black-Scholes digitals, Breeden-Litzenberger call-spread replication, and GBM reflection-principle one-touch barriers) against Polymarket CLOB & Kalshi orderbooks.
- **Cross-Venue Polymarket ↔ Kalshi Arbitrage**: Fee-adjusted spreads with 2026 parabolic taker/maker fee math.
- **NegRisk & Bucket Structural Parity**: Complete-set Dutch books and monotonicity implication spreads.
- **Deribit Cash-and-Carry & Perpetual Funding**: Delta-neutral annualized basis yields.
- **HTTP 402 + Autonomous On-Chain Settlement**: Supports instant 10-call free developer trial (`/api/v1/trial`) and automated BEP20 (USDT/USDC), Polygon (USDC/USDT), and Base (USDC) checkout.

## Quickstart

```bash
pip install -r requirements.txt
export AXIOM_API_BASE="https://opponent-ntsc-guy-hiking.trycloudflare.com"
# Optional: supply your key, or call the `claim_trial_key` MCP tool for 10 free live calls
export AXIOM_API_KEY="axm_..."
python3 mcp_server.py
```

## Claude Desktop / Cursor MCP Config

```json
{
  "mcpServers": {
    "axiomdesk": {
      "command": "python3",
      "args": ["/path/to/axiomdesk-mcp/mcp_server.py"],
      "env": {
        "AXIOM_API_BASE": "https://opponent-ntsc-guy-hiking.trycloudflare.com",
        "AXIOM_API_KEY": "axm_optional_or_use_claim_trial_key"
      }
    }
  }
}
```

## Tools Exposed

1. `get_live_arbitrage_signals(engine, min_edge_pct)`
2. `get_deribit_iv_surface(asset)`
3. `claim_trial_key()` — 10 free calls per IP every 24h
4. `get_pricing_and_checkout()`
5. `create_onchain_order(plan, chain, customer_label)` — supports `bsc_usdt`, `bsc_usdc`, `polygon_usdc`, `polygon_usdt`, `base_usdc`

## License

MIT
