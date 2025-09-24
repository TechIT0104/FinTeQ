import os
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any

MODEL_PATH = Path(os.getenv("MODEL_PATH", "ml/models/risk_model.json")).resolve()
MODEL_ENABLED = os.getenv("MODEL_ENABLED", "false").lower() == "true"

FEATURES = ['ret_1d','ret_5d','vol_5d','mom_5d']
RISK_LEVELS = ['Very Safe','Safe','Moderate','Risky','Very Risky']

class ModelService:
    def __init__(self) -> None:
        self.model = None
        self.explainer = None
        if MODEL_ENABLED and MODEL_PATH.exists():
            try:
                import xgboost as xgb  # type: ignore
                import shap  # type: ignore
                self._xgb = xgb
                self._shap = shap
                self.model = xgb.XGBClassifier()
                self.model.load_model(str(MODEL_PATH))
                self.explainer = shap.TreeExplainer(self.model)
            except Exception:
                self.model = None
                self.explainer = None

    def ready(self) -> bool:
        return self.model is not None

    def features_from_history(self, history: pd.DataFrame) -> pd.DataFrame:
        df = history.copy()
        df = df.sort_values('date')
        df['ret_1d'] = df['close'].pct_change(1)
        df['ret_5d'] = df['close'].pct_change(5)
        df['vol_5d'] = df['ret_1d'].rolling(5).std()
        df['mom_5d'] = df['close'].pct_change(5)
        df = df.dropna()
        if df.empty:
            return pd.DataFrame(columns=FEATURES)
        return df[FEATURES].tail(1)

    def predict_with_shap(self, X: pd.DataFrame) -> Dict[str, Any]:
        proba = self.model.predict_proba(X)[0]
        label_id = int(np.argmax(proba))
        label = RISK_LEVELS[label_id]
        shap_vals = self.explainer.shap_values(X)
        vals = np.abs(shap_vals[0]).ravel() if isinstance(shap_vals, list) else np.abs(shap_vals[0])
        idx = np.argsort(vals)[-3:][::-1]
        top3 = [(X.columns[j], float(vals[j])) for j in idx]
        conf = float(np.max(proba))
        return {"label": label, "confidence": round(conf, 2), "top_features": top3}

model_service = ModelService()
