from __future__ import annotations
import asyncio
import datetime as dt
from typing import Any, Dict, List, Optional
import pandas as pd

from .model_service import model_service
from .sentiment.pipeline import sentiment_score
from ...routers.stocks import get_history


class FusionModel:
    """Combines price features (XGBoost/your model_service) with sentiment signal.
    Placeholder for a future FinRL + DQN online update pipeline.
    """

    async def build_features(self, symbol: str, lookback: str = "3mo") -> pd.DataFrame:
        hist = get_history(symbol=symbol, range=lookback)
        df = pd.DataFrame([{"date": p.date, "close": p.close} for p in hist.points])
        df["date"] = pd.to_datetime(df["date"])  # type: ignore
        df = df.sort_values("date")
        # Momentum/volatility features
        df["ret1"] = df["close"].pct_change()
        df["ret5"] = df["close"].pct_change(5)
        df["vol14"] = df["close"].pct_change().rolling(14).std()
        # Attach (broadcast) sentiment score
        sent = await sentiment_score(symbol)
        df["sentiment"] = sent
        return df.dropna().reset_index(drop=True)

    async def predict(self, symbol: str, horizon_days: int = 14) -> List[float]:
        X = await self.build_features(symbol)
        yhat: Optional[List[float]] = None
        if model_service.ready():
            try:
                xx = model_service.features_from_history(X[["date", "close"]].rename(columns={"date": "date", "close": "close"}))
                y = model_service.forecast(horizon_days=horizon_days, features=xx)
                if y is not None:
                    yhat = [float(v) for v in y]
            except Exception:
                yhat = None
        if not yhat:
            # naive: last price drift adjusted by sentiment
            if len(X) < 2:
                return []
            last = float(X["close"].iloc[-1])
            prev = float(X["close"].iloc[-2])
            drift = (last - prev)
            sent = float(X["sentiment"].iloc[-1])
            boost = 1.0 + (sent * 0.1)  # small adjustment
            return [last + drift * boost * i for i in range(1, horizon_days + 1)]
        return yhat

fusion_model = FusionModel()
