import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import joblib

def generate_synthetic_dataset(num_samples=1200):
    """
    Generate realistic dataset of rural business/household energy profiles
    reflecting real electricity tariffs, appliance distributions, and energy usage patterns.
    """
    np.random.seed(42)

    businesses = ["Grocery shop", "Food shop", "Rice or flour mill", "Workshop", "Farm or dairy", "Other"]
    biz_choice = np.random.choice(businesses, size=num_samples, p=[0.25, 0.20, 0.15, 0.15, 0.15, 0.10])

    daily_kwh_list = []
    monthly_bill_list = []
    major_consumers = []
    solar_has_list = []
    tariff_per_kwh_list = []
    efficiency_score_list = []
    savings_percent_list = []

    appliance_pool = ["Fan", "Light", "AC", "Refrigerator", "Cooler", "Water Pump", "Rice Mill", "Motor", "Computer", "TV"]

    for biz in biz_choice:
        if biz == "Grocery shop":
            base_kwh = np.random.normal(8.5, 2.5)
            major = np.random.choice(["Refrigerator", "Cooler", "Fan"], p=[0.6, 0.25, 0.15])
        elif biz == "Food shop":
            base_kwh = np.random.normal(14.0, 4.0)
            major = np.random.choice(["Refrigerator", "AC", "Cooler"], p=[0.5, 0.3, 0.2])
        elif biz == "Rice or flour mill":
            base_kwh = np.random.normal(28.0, 7.0)
            major = np.random.choice(["Rice Mill", "Motor"], p=[0.7, 0.3])
        elif biz == "Workshop":
            base_kwh = np.random.normal(18.0, 5.0)
            major = np.random.choice(["Motor", "Water Pump", "Cooler"], p=[0.6, 0.2, 0.2])
        elif biz == "Farm or dairy":
            base_kwh = np.random.normal(12.0, 3.5)
            major = np.random.choice(["Water Pump", "Motor", "Refrigerator"], p=[0.5, 0.3, 0.2])
        else: # Other
            base_kwh = np.random.normal(7.0, 2.0)
            major = np.random.choice(["Fan", "Light", "TV", "Computer"], p=[0.4, 0.3, 0.15, 0.15])

        daily_kwh = max(1.0, round(base_kwh, 2))
        monthly_kwh = daily_kwh * 30.0

        # Tiered tariff modeling (AP/Telangana rural commercial & domestic rate structures)
        if monthly_kwh <= 100:
            effective_rate = 5.20 + np.random.normal(0, 0.2)
        elif monthly_kwh <= 300:
            effective_rate = 6.80 + np.random.normal(0, 0.3)
        elif monthly_kwh <= 500:
            effective_rate = 7.90 + np.random.normal(0, 0.3)
        else:
            effective_rate = 9.20 + np.random.normal(0, 0.4)

        effective_rate = max(4.5, round(effective_rate, 2))
        monthly_bill = round(monthly_kwh * effective_rate, 2)

        has_solar = np.random.choice(["yes", "no"], p=[0.2, 0.8])

        # Efficiency and potential savings scoring
        efficiency = 100 - min(45, (daily_kwh / (np.mean(base_kwh) + 1e-5)) * 20 + np.random.uniform(-5, 10))
        efficiency_score = max(35, min(98, int(round(efficiency))))

        savings_pct = max(10, min(40, round((100 - efficiency_score) * 0.7 + np.random.uniform(2, 6), 1)))

        daily_kwh_list.append(daily_kwh)
        monthly_bill_list.append(monthly_bill)
        major_consumers.append(major)
        solar_has_list.append(has_solar)
        tariff_per_kwh_list.append(effective_rate)
        efficiency_score_list.append(efficiency_score)
        savings_percent_list.append(savings_pct)

    df = pd.DataFrame({
        "business": biz_choice,
        "daily_kwh": daily_kwh_list,
        "monthly_bill": monthly_bill_list,
        "major_consumer": major_consumers,
        "has_solar": solar_has_list,
        "tariff_per_kwh": tariff_per_kwh_list,
        "efficiency_score": efficiency_score_list,
        "savings_percent": savings_percent_list
    })

    return df

def train_and_save_model(output_path=None):
    if output_path is None:
        output_path = os.path.join(os.path.dirname(__file__), "saven_model.joblib")

    print("Generating training dataset...")
    df = generate_synthetic_dataset(1500)

    X = df[["business", "daily_kwh", "monthly_bill", "major_consumer", "has_solar"]]
    y = df[["tariff_per_kwh", "efficiency_score", "savings_percent"]]

    categorical_features = ["business", "major_consumer", "has_solar"]
    numeric_features = ["daily_kwh", "monthly_bill"]

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features)
        ],
        remainder="passthrough"
    )

    pipeline = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("regressor", RandomForestRegressor(n_estimators=100, random_state=42))
    ])

    print("Training RandomForest model for energy prediction...")
    pipeline.fit(X, y)

    joblib.dump(pipeline, output_path)
    print(f"ML Model trained successfully and saved to: {output_path}")
    return output_path

if __name__ == "__main__":
    train_and_save_model()
