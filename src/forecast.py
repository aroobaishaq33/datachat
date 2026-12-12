"""Forecast next week's revenue from Online Retail data (Ridge in NumPy)."""
import json

import numpy as np
import pandas as pd

from profiler import load_csv

LAGS = 3
ALPHAS = [0.1, 1, 10, 100]


def weekly_revenue(df):
    d = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)].copy()
    d["Revenue"] = d["Quantity"] * d["UnitPrice"]
    d["Week"] = d["InvoiceDate"].dt.to_period("W")
    weekly = d.groupby("Week")["Revenue"].sum().sort_index().iloc[1:-1]
    full = pd.period_range(weekly.index.min(), weekly.index.max(), freq="W")
    return weekly.reindex(full, fill_value=0.0)


def lag_table(y, lags=LAGS):
    X = np.array([y[i - lags:i][::-1] for i in range(lags, len(y))])
    return X, y[lags:]


def mae(actual, predicted):
    return float(np.mean(np.abs(actual - predicted)))


def fit_ridge(X, t, alpha):
    """Standardise on the given rows, then solve Ridge in closed form."""
    mean, std = X.mean(axis=0), X.std(axis=0)
    Z = (X - mean) / std
    w = np.linalg.solve(Z.T @ Z + alpha * np.eye(Z.shape[1]), Z.T @ (t - t.mean()))
    return lambda new: (new - mean) / std @ w + t.mean()


def evaluate(weekly):
    y = weekly.to_numpy(dtype=float)
    X, t = lag_table(y)
    n = len(t)
    a, b = int(0.6 * n), int(0.8 * n)
    Xtr, Xva, Xte = X[:a], X[a:b], X[b:]
    ttr, tva, tte = t[:a], t[a:b], t[b:]

    alpha = min(ALPHAS, key=lambda al: mae(tva, fit_ridge(Xtr, ttr, al)(Xva)))
    model = fit_ridge(Xtr, ttr, alpha)

    result = {
        "weeks_used": len(y),
        "rows": {"train": len(ttr), "validation": len(tva), "test": len(tte)},
        "alpha": alpha,
        "mean_weekly_revenue": round(float(y.mean()), 2),
        "mae_naive": {"train": round(mae(ttr, Xtr[:, 0]), 2),
                      "validation": round(mae(tva, Xva[:, 0]), 2),
                      "test": round(mae(tte, Xte[:, 0]), 2)},
        "mae_model": {"train": round(mae(ttr, model(Xtr)), 2),
                      "validation": round(mae(tva, model(Xva)), 2),
                      "test": round(mae(tte, model(Xte)), 2)},
    }
    result["model_beats_naive_on_test"] = bool(
        result["mae_model"]["test"] < result["mae_naive"]["test"])
    return result


def forecast_next_week(weekly, alpha):
    y = weekly.to_numpy(dtype=float)
    X, t = lag_table(y)
    return float(fit_ridge(X, t, alpha)(y[-LAGS:][::-1]))


if __name__ == "__main__":
    weekly = weekly_revenue(load_csv("data/online_retail_sample.csv"))
    print("Weeks used:", len(weekly), "|", weekly.index[0], "to", weekly.index[-1])
    result = evaluate(weekly)
    print(json.dumps(result, indent=2))
    print("Next week forecast:", round(forecast_next_week(weekly, result["alpha"]), 2))
    with open("eval/forecast_results.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)