"""
Training script for Muhammad Lutfi's Seoul Bike Sharing Demand App (SeoulPulse Mobility).
Dataset: UCI Seoul Bike Sharing Demand (ID 560 - SeoulBikeData.csv)
Compares 2 regression models (Random Forest Regressor vs HistGradientBoosting Regressor)
using 80/20 train-test split and 5-fold CV, then serializes the best model.
"""
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

BASE_DIR = Path(__file__).parent
DATA_RAW = BASE_DIR / "dataset" / "SeoulBikeData.csv"
DATA_OUT = BASE_DIR / "dataset" / "seoul_bike_clean.csv"
MODEL_OUT = BASE_DIR / "model_seoul_bike.pkl"
METRICS_OUT = BASE_DIR / "model_metrics.json"

RENAME_MAP = {
    "Date": "Date",
    "Rented Bike Count": "Rented_Bike_Count",
    "Hour": "Hour",
    "Temperature(°C)": "Temperature_C",
    "Humidity(%)": "Humidity_Pct",
    "Wind speed (m/s)": "Wind_Speed_ms",
    "Visibility (10m)": "Visibility_10m",
    "Dew point temperature(°C)": "Dew_Point_C",
    "Solar Radiation (MJ/m2)": "Solar_Radiation",
    "Rainfall(mm)": "Rainfall_mm",
    "Snowfall (cm)": "Snowfall_cm",
    "Seasons": "Seasons",
    "Holiday": "Holiday",
    "Functioning Day": "Functioning_Day",
}

NUM_FEATURES = [
    "Hour",
    "Temperature_C",
    "Humidity_Pct",
    "Wind_Speed_ms",
    "Visibility_10m",
    "Dew_Point_C",
    "Solar_Radiation",
    "Rainfall_mm",
    "Snowfall_cm",
]
CAT_FEATURES = ["Seasons", "Holiday", "Functioning_Day"]
FEATURES = NUM_FEATURES + CAT_FEATURES
TARGET = "Rented_Bike_Count"


def evaluate_reg(y_true, y_pred):
    y_true = np.asarray(y_true)
    y_pred = np.clip(np.asarray(y_pred), 0, None)
    r2 = float(r2_score(y_true, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    mae = float(mean_absolute_error(y_true, y_pred))
    return {
        "r2": round(r2, 4),
        "rmse": round(rmse, 2),
        "mae": round(mae, 2),
    }


def main():
    DATA_OUT.parent.mkdir(parents=True, exist_ok=True)
    if DATA_RAW.exists():
        df = pd.read_csv(DATA_RAW, encoding="unicode_escape")
        df = df.rename(columns=RENAME_MAP)
        df.to_csv(DATA_OUT, index=False)
    else:
        df = pd.read_csv(DATA_OUT)

    X = df[FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", "passthrough", NUM_FEATURES),
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                CAT_FEATURES,
            ),
        ]
    )

    models = {
        "Random Forest Regressor": Pipeline([
            ("prep", preprocessor),
            ("reg", RandomForestRegressor(
                n_estimators=120, max_depth=16, min_samples_leaf=2, random_state=42, n_jobs=-1
            )),
        ]),
        "HistGradientBoosting Regressor": Pipeline([
            ("prep", preprocessor),
            ("reg", HistGradientBoostingRegressor(
                max_iter=300, learning_rate=0.06, max_depth=8, min_samples_leaf=15, random_state=42
            )),
        ]),
    }

    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    comparison = {}
    trained = {}
    test_preds = {}

    for name, pipe in models.items():
        pipe.fit(X_train, y_train)
        pred = np.clip(pipe.predict(X_test), 0, None)
        eval_res = evaluate_reg(y_test, pred)
        cv_scores = cross_val_score(pipe, X_train, y_train, cv=kf, scoring="r2", n_jobs=-1)
        eval_res["cv_r2_mean"] = round(float(cv_scores.mean()), 4)
        eval_res["cv_r2_std"] = round(float(cv_scores.std()), 4)
        comparison[name] = eval_res
        trained[name] = pipe
        test_preds[name] = pred

    best_name = max(comparison, key=lambda k: comparison[k]["r2"])
    best_model = trained[best_name]
    joblib.dump(best_model, MODEL_OUT, compress=3)

    # Permutation-style / RF importance for interpretability across original 12 features
    rf_pipe = trained["Random Forest Regressor"]
    rf_reg = rf_pipe.named_steps["reg"]
    ohe = rf_pipe.named_steps["prep"].named_transformers_["cat"]
    ohe_names = list(ohe.get_feature_names_out(CAT_FEATURES))
    all_names = NUM_FEATURES + ohe_names
    raw_imp = rf_reg.feature_importances_
    agg_imp = {f: 0.0 for f in FEATURES}
    for name_i, val_i in zip(all_names, raw_imp):
        if name_i in NUM_FEATURES:
            agg_imp[name_i] += float(val_i)
        else:
            for c in CAT_FEATURES:
                if name_i.startswith(c + "_"):
                    agg_imp[c] += float(val_i)
                    break

    feature_importance = {
        feat: round(val, 4)
        for feat, val in sorted(agg_imp.items(), key=lambda x: x[1], reverse=True)
    }

    best_pred = test_preds[best_name]
    eval_sample = pd.DataFrame({
        "Actual_Count": y_test.values,
        "Predicted_Count": np.round(best_pred, 1),
        "Hour": X_test["Hour"].values,
        "Seasons": X_test["Seasons"].values,
    })
    eval_sample.to_csv(BASE_DIR / "dataset" / "test_predictions.csv", index=False)

    payload = {
        "dataset": "UCI Seoul Bike Sharing Demand",
        "rows": int(len(df)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "features": FEATURES,
        "target": TARGET,
        "best_model": best_name,
        "comparison": comparison,
        "feature_importance": feature_importance,
    }
    METRICS_OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print("LUFTI SEOUL BIKE TRAINING COMPLETE")
    print(json.dumps(payload, indent=2))
    print(f"Model size: {MODEL_OUT.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
