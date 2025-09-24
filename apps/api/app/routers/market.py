from fastapi import APIRouter
from pydantic import BaseModel
from typing import List
import datetime as dt
from ..services.cache import cache
from ..services.scrapers.google_finance import google_finance_index_quote, yahoo_multi_quotes
from ..services.scrapers.nse import nse_indices_prices, nse_nifty50_movers

router = APIRouter()


class IndexItem(BaseModel):
    symbol: str
    name: str
    last: float
    change_pct: float


class Mover(BaseModel):
    symbol: str
    name: str | None = None
    last: float
    change_pct: float
    spark: List[float]


class MarketSummary(BaseModel):
    indices: List[IndexItem]
    gainers: List[Mover]
    losers: List[Mover]


def _sparkline(hist) -> List[float]:
    closes = [float(v) for v in hist['Close'].tail(20).values]
    return closes


@router.get("/market/summary", response_model=MarketSummary)
async def market_summary():
    cached = cache.get("market:summary")
    if cached:
        return cached

    # Indices: NIFTY 50, Sensex, Bank NIFTY
    index_map = {
        "^NSEI": "NIFTY 50",
        "^BSESN": "BSE Sensex",
        "^NSEBANK": "Bank NIFTY",
    }
    indices: List[IndexItem] = []
    nse_idx = await nse_indices_prices()
    for sym, name in index_map.items():
        last, chg = nse_idx.get(sym, (0.0, 0.0))
        if last == 0.0:
            last, chg = await google_finance_index_quote(sym)
        indices.append(IndexItem(symbol=sym, name=name, last=round(last, 2), change_pct=round(chg, 2)))

    # Gainers/Losers from NIFTY 50 components
    # Use one fast multi-quote call to avoid per-symbol latency
    symbols = [
        "RELIANCE.NS","TCS.NS","INFY.NS","HDFCBANK.NS","ICICIBANK.NS","SBIN.NS","ITC.NS","BHARTIARTL.NS","LT.NS","HINDUNILVR.NS",
        "AXISBANK.NS","HCLTECH.NS","WIPRO.NS","TITAN.NS","MARUTI.NS","BAJFINANCE.NS","ASIANPAINT.NS","ONGC.NS","ULTRACEMCO.NS","KOTAKBANK.NS"
    ]
    # Prefer NSE movers when available (faster, official); fallback to Yahoo
    movers: List[Mover] = []
    try:
        nse_movers = await nse_nifty50_movers()
        if nse_movers:
            for it in nse_movers:
                s = it["symbol"]
                last = float(it.get("price", 0.0))
                chg = float(it.get("change_pct", 0.0))
                spark = [last * (1 + chg/100 * i/20.0) for i in range(20)] if last else []
                movers.append(Mover(symbol=s, name=None, last=round(last,2), change_pct=round(chg,2), spark=spark))
    except Exception:
        pass
    if not movers:
        q = await yahoo_multi_quotes(symbols)
        for s in symbols:
            info = q.get(s)
            if not info:
                continue
            last = float(info.get("price", 0.0))
            chg = float(info.get("change_pct", 0.0))
            spark = [last * (1 + chg/100 * i/20.0) for i in range(20)] if last else []
            movers.append(Mover(symbol=s, name=None, last=round(last,2), change_pct=round(chg,2), spark=spark))

    gainers = sorted(movers, key=lambda m: m.change_pct, reverse=True)[:5]
    losers = sorted(movers, key=lambda m: m.change_pct)[:5]

    data = MarketSummary(indices=indices, gainers=gainers, losers=losers).model_dump()
    cache.set("market:summary", data, ttl=120)
    return data
