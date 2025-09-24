import httpx
from typing import Dict, Tuple, List

UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://www.nseindia.com/",
}


async def _nse_client() -> httpx.AsyncClient:
    client = httpx.AsyncClient(headers=UA, timeout=12)
    # Prime cookies by visiting homepage
    try:
        await client.get("https://www.nseindia.com/")
    except Exception:
        pass
    return client


async def nse_indices_prices() -> Dict[str, Tuple[float, float]]:
    """Return mapping for key indices: {'^NSEI': (last, chg_pct), '^NSEBANK': (...)}"""
    out: Dict[str, Tuple[float, float]] = {}
    client = await _nse_client()
    try:
        r = await client.get("https://www.nseindia.com/api/allIndices?currency=INR")
        r.raise_for_status()
        data = r.json().get("data", [])
        for item in data:
            name = item.get("index") or item.get("indexSymbol") or ""
            last = float(item.get("last") or 0.0)
            pct = item.get("percentChange")
            if pct is None:
                # Some payloads use 'variation' (absolute) and 'previousClose'
                prev = float(item.get("previousClose") or 0.0)
                var = float(item.get("variation") or 0.0)
                pct = (var / prev * 100.0) if prev else 0.0
            pct = float(pct or 0.0)
            lname = str(name).upper()
            if "NIFTY 50" in lname:
                out["^NSEI"] = (last, pct)
            if "NIFTY BANK" in lname:
                out["^NSEBANK"] = (last, pct)
    except Exception:
        return out
    finally:
        await client.aclose()
    return out


async def nse_nifty50_movers() -> List[Dict[str, float]]:
    """Return NIFTY 50 constituents with price/change_pct.
    Items have keys: symbol, price, change_pct
    """
    client = await _nse_client()
    items: List[Dict[str, float]] = []
    try:
        r = await client.get("https://www.nseindia.com/api/equity-stockIndices?index=NIFTY%2050")
        r.raise_for_status()
        for row in r.json().get("data", []):
            sym = row.get("symbol")
            price = float((row.get("lastPrice") or 0.0))
            chg = float((row.get("pChange") or 0.0))
            if sym:
                items.append({"symbol": f"{sym}.NS", "price": price, "change_pct": chg})
    except Exception:
        return []
    finally:
        await client.aclose()
    return items
