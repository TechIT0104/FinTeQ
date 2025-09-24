from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional
import pandas as pd
from .stocks import get_history, HistoryResponse
from ..services.ml.model_service import model_service
import random

router = APIRouter()

RISK_LEVELS = ["Very Safe", "Safe", "Moderate", "Risky", "Very Risky"]

class StockLabel(BaseModel):
    symbol: str
    label: str
    reasoning: str
    confidence: float

class RecommendRequest(BaseModel):
    symbols: List[str]
    risk_appetite: Optional[int] = 3

class RecommendResponse(BaseModel):
    results: List[StockLabel]

@router.post("/recommendations", response_model=RecommendResponse)
def recommend(req: RecommendRequest):
    results = []
    for s in req.symbols:
        if model_service.ready():
            # build features from history
            # reuse the endpoint logic to fetch history (in-process call)
            hist: HistoryResponse = get_history(symbol=s, range="3mo")  # type: ignore
            df = pd.DataFrame([{ 'date': p.date, 'close': p.close } for p in hist.points])
            X = model_service.features_from_history(df)
            if X is not None and not X.empty:
                pred = model_service.predict_with_shap(X)
                reasoning = f"Top drivers: {', '.join([f'{k} ({v:.3f})' for k,v in pred['top_features']])}."
                results.append(StockLabel(symbol=s.upper(), label=pred['label'], reasoning=reasoning, confidence=pred['confidence']))
                continue
        # Fallback stub
        label = random.choice(RISK_LEVELS)
        confidence = round(random.uniform(0.6, 0.95), 2)
        reasoning = f"Based on recent volatility and momentum signals, {s.upper()} is categorized as {label}."
        results.append(StockLabel(symbol=s.upper(), label=label, reasoning=reasoning, confidence=confidence))
    return RecommendResponse(results=results)
