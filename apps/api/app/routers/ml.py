from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
import datetime as dt

from ..services.ml.fusion_model import fusion_model
from .stocks import get_history, PredictPoint


router = APIRouter(prefix="/api/ml", tags=["ml"])


class SentimentResponse(BaseModel):
    symbol: str
    score: float


@router.get("/sentiment", response_model=SentimentResponse)
async def sentiment(symbol: str):
    try:
        score = await fusion_model.build_features(symbol)  # build to trigger sentiment fetch
        # Recompute only sentiment to avoid leaking features; use last row sentiment
        if len(score) == 0:
            return {"symbol": symbol.upper(), "score": 0.0}
        s = float(score["sentiment"].iloc[-1])
        return {"symbol": symbol.upper(), "score": s}
    except Exception:
        return {"symbol": symbol.upper(), "score": 0.0}


class PredictResponse(BaseModel):
    symbol: str
    history: List[PredictPoint]
    forecast: List[PredictPoint]


@router.get("/predict", response_model=PredictResponse)
async def ml_predict(symbol: str, horizon_days: int = 14, range: str = "3mo"):
    try:
        hist = get_history(symbol=symbol, range=range)
        history = [PredictPoint(date=p.date, close=p.close) for p in hist.points]
        yhat = await fusion_model.predict(symbol=symbol, horizon_days=horizon_days)
        base_date = dt.date.fromisoformat(history[-1].date) if history else dt.date.today()
        forecast = [
            PredictPoint(date=(base_date + dt.timedelta(days=i)).isoformat(), close=float(v))
            for i, v in enumerate(yhat, start=1)
        ]
        return {"symbol": symbol.upper(), "history": history, "forecast": forecast}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
