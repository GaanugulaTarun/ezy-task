import os
import joblib
import pandas as pd
from typing import Dict, Any, Tuple
from backend.train_model import train_and_save_model

MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "saven_model.joblib")

_model = None

def get_model():
    global _model
    if _model is None:
        if not os.path.exists(MODEL_PATH):
            print(f"ML Model file not found at {MODEL_PATH}. Training new model...")
            train_and_save_model(MODEL_PATH)
        try:
            _model = joblib.load(MODEL_PATH)
            print("Loaded trained SAVEN ML Model successfully.")
        except Exception as e:
            print(f"Error loading model: {e}. Retraining...")
            train_and_save_model(MODEL_PATH)
            _model = joblib.load(MODEL_PATH)
    return _model

def predict_energy_insights(business: str, daily_kwh: float, monthly_bill: float, major_consumer: str, has_solar: str) -> Tuple[float, int, float]:
    """
    Returns:
    - predicted_tariff_per_kwh (float)
    - efficiency_score (int)
    - potential_savings_percent (float)
    """
    model = get_model()

    input_df = pd.DataFrame([{
        "business": business or "Grocery shop",
        "daily_kwh": float(daily_kwh),
        "monthly_bill": float(monthly_bill),
        "major_consumer": major_consumer or "Refrigerator",
        "has_solar": str(has_solar).lower()
    }])

    try:
        preds = model.predict(input_df)[0]
        tariff_per_kwh = max(3.5, round(float(preds[0]), 2))
        efficiency_score = max(30, min(99, int(round(float(preds[1])))))
        savings_percent = max(5.0, min(50.0, round(float(preds[2]), 1)))
        return tariff_per_kwh, efficiency_score, savings_percent
    except Exception as e:
        print(f"ML Prediction fallback due to error: {e}")
        # Fallback calculation
        monthly_kwh = daily_kwh * 30.0
        tariff = round(monthly_bill / max(1.0, monthly_kwh), 2) if monthly_kwh > 0 else 6.5
        tariff = max(4.0, min(12.0, tariff))
        eff = max(40, min(95, int(90 - (daily_kwh / 25.0) * 30)))
        savings_pct = round((100 - eff) * 0.6 + 5.0, 1)
        return tariff, eff, savings_pct
