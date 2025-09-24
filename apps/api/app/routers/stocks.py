from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import datetime as dt
import os
from ..services.cache import cache
from ..services.ml.model_service import model_service

try:
    import yfinance as yf
except Exception:
    yf = None

router = APIRouter()

class QuoteResponse(BaseModel):
    symbol: str
    price: float
    currency: Optional[str] = None
    as_of: str

class HistoryPoint(BaseModel):
    date: str
    close: float

class HistoryResponse(BaseModel):
    symbol: str
    points: List[HistoryPoint]

class PredictPoint(BaseModel):
    date: str
    close: float

class PredictResponse(BaseModel):
    symbol: str
    history: List[HistoryPoint]
    forecast: List[PredictPoint]

@router.get("/quote", response_model=QuoteResponse)
def get_quote(symbol: str):
    key = f"quote:{symbol.upper()}"
    cached = cache.get(key)
    if cached:
        return QuoteResponse(**cached)
    if os.getenv("YFINANCE_ENABLED", "false").lower() == "true" and yf is not None:
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.history(period="1d")
            if info.empty:
                raise HTTPException(status_code=404, detail="No data")
            price = float(info["Close"].iloc[-1])
            currency = getattr(ticker, "fast_info", {}).get("currency", None) if hasattr(ticker, "fast_info") else None
            resp = QuoteResponse(symbol=symbol.upper(), price=price, currency=currency, as_of=dt.datetime.utcnow().isoformat())
            cache.set(key, resp.model_dump(), ttl=120)
            return resp
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    # Fallback stub
    resp = QuoteResponse(symbol=symbol.upper(), price=100.0, currency="INR", as_of=dt.datetime.utcnow().isoformat())
    cache.set(key, resp.model_dump(), ttl=60)
    return resp

@router.get("/predict", response_model=PredictResponse)
def predict(symbol: str, horizon_days: int = 14, range: str = "3mo"):
    """Return recent history and a short-horizon forecast overlay.
    Uses model_service when available; otherwise a naive drift model.
    """
    hist = get_history(symbol=symbol, range=range)
    history = hist.points
    # naive fallback forecast
    def naive_forecast() -> List[PredictPoint]:
        if len(history) < 2:
            return []
        last = history[-1].close
        prev = history[-2].close
        drift = last - prev
        out: List[PredictPoint] = []
        base_date = dt.date.fromisoformat(history[-1].date)
        for i in range(1, horizon_days + 1):
            out.append(PredictPoint(date=(base_date + dt.timedelta(days=i)).isoformat(), close=last + drift * i))
        return out

    forecast: List[PredictPoint] = []
    try:
        if model_service.ready():
            import pandas as pd
            df = pd.DataFrame([{ 'date': p.date, 'close': p.close } for p in history])
            X = model_service.features_from_history(df)
            yhat = model_service.forecast(horizon_days=horizon_days, features=X)
            if yhat is not None:
                base_date = dt.date.fromisoformat(history[-1].date)
                for i, v in enumerate(yhat, start=1):
                    forecast.append(PredictPoint(date=(base_date + dt.timedelta(days=i)).isoformat(), close=float(v)))
    except Exception:
        forecast = []
    if not forecast:
        forecast = naive_forecast()
    return PredictResponse(symbol=symbol.upper(), history=history, forecast=forecast)

@router.get("/history", response_model=HistoryResponse)
def get_history(symbol: str, range: str = "1mo"):
    key = f"history:{symbol.upper()}:{range}"
    cached = cache.get(key)
    if cached:
        return HistoryResponse(**cached)
    if os.getenv("YFINANCE_ENABLED", "false").lower() == "true" and yf is not None:
        try:
            data = yf.download(symbol, period=range, interval="1d", progress=False)
            if data.empty:
                raise HTTPException(status_code=404, detail="No data")
            points = [HistoryPoint(date=index.strftime("%Y-%m-%d"), close=float(row["Close"])) for index, row in data.iterrows()]
            resp = HistoryResponse(symbol=symbol.upper(), points=points)
            cache.set(key, resp.model_dump(), ttl=600)
            return resp
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    # Fallback stub
    today = dt.date.today()
    import builtins as _b
    points = [HistoryPoint(date=(today - dt.timedelta(days=i)).isoformat(), close=100 + i * 0.5) for i in _b.range(30)][::-1]
    resp = HistoryResponse(symbol=symbol.upper(), points=points)
    cache.set(key, resp.model_dump(), ttl=300)
    return resp
