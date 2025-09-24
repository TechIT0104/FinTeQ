import httpx
from typing import Dict, List, Tuple

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) InvestorPulse/1.0"}


async def _get(url: str, timeout: int = 12) -> str:
    async with httpx.AsyncClient(headers=UA, timeout=timeout) as client:
        r = await client.get(url)
        r.raise_for_status()
        return r.text


async def google_finance_index_quote(symbol: str) -> Tuple[float, float]:
    """Attempt to scrape Google Finance index page for last price and pct change.
    Fallback to Yahoo Finance JSON if scraping fails.
    symbol examples: '^NSEI', '^BSESN', '^NSEBANK'
    """
    # Map to Google Finance slugs
    gmap = {
        "^NSEI": "NIFTY_50:INDEXNSE",
        "^BSESN": "SENSEX:INDEXBOM",
        "^NSEBANK": "NIFTY_BANK:INDEXNSE",
    }
    slug = gmap.get(symbol)
    if slug:
        try:
            html = await _get(f"https://www.google.com/finance/quote/{slug}")
            # Heuristic parse: find occurrences of ">\n <div class=...>price" patterns
            # Keep it robust: search for "data-last-price" or aria-label markers
            import re
            m = re.search(r"data-last-price=\"([0-9.,]+)\"", html)
            price = float(m.group(1).replace(",", "")) if m else None
            m2 = re.search(r"data-change-percent=\"([-+0-9.,]+)%\"", html)
            chg = float(m2.group(1).replace(",", "")) if m2 else None
            if price is not None and chg is not None:
                return price, chg
        except Exception:
            pass
    # Fallback: Yahoo Finance quote API
    try:
        j = (await _get(f"https://query1.finance.yahoo.com/v7/finance/quote?symbols={symbol}")).strip()
        import json
        data = json.loads(j)
        r = data["quoteResponse"]["result"][0]
        price = float(r.get("regularMarketPrice") or 0.0)
        chg = float(r.get("regularMarketChangePercent") or 0.0)
        return price, chg
    except Exception:
        return 0.0, 0.0


async def yahoo_multi_quotes(symbols: List[str]) -> Dict[str, Dict[str, float]]:
    """Fast, single-call quotes for many symbols using Yahoo JSON endpoint.
    Returns mapping symbol -> { price, change_pct }
    """
    try:
        sym_str = ",".join(symbols)
        async with httpx.AsyncClient(headers=UA, timeout=12) as client:
            r = await client.get(f"https://query1.finance.yahoo.com/v7/finance/quote?symbols={sym_str}")
            r.raise_for_status()
            data = r.json()
        out: Dict[str, Dict[str, float]] = {}
        for q in data.get("quoteResponse", {}).get("result", []):
            s = q.get("symbol")
            if not s:
                continue
            out[s] = {
                "price": float(q.get("regularMarketPrice") or 0.0),
                "change_pct": float(q.get("regularMarketChangePercent") or 0.0),
            }
        return out
    except Exception:
        return {}
