import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd


import functions_framework
import pandas as pd
from flask import Request

from shared import gcs


TICKERS = [
    "SPY", "XIU.TO", "EFA", "EEM", "TLT", "XBB.TO", "HYG", "GLD", "DBC", "VNQ",
    "^VIX", "^MOVE", "CL=F", "GC=F", "HG=F", "KRBN",
]

ATTRIBUTES = ["open", "high", "low", "close", "adj_close", "volume"]


def generate_mock_data(start: str, end: str, seed: int | None = None) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range(start=start, end=end, freq="B")  # Business days

    if dates.empty:
        return pd.DataFrame(columns=["obs_date", "attribute", "value", "series_id"])

    frames = []
    for t in TICKERS:
        n = len(dates)
        base_prices = rng.uniform(20.0, 500.0, size=n)
        spread = rng.uniform(0.5, 5.0, size=n)

        open_px = np.round(base_prices, 2)
        high_px = np.round(base_prices + spread, 2)
        low_px = np.round(np.maximum(1.0, base_prices - spread), 2)
        close_px = np.round(rng.uniform(low_px, high_px), 2)
        adj_close_px = np.round(close_px * rng.uniform(0.98, 1.02, size=n), 2)
        volumes = rng.integers(100_000, 50_000_000, size=n).astype(float)

        wide = pd.DataFrame(
            {
                "obs_date": dates,
                "open": open_px,
                "high": high_px,
                "low": low_px,
                "close": close_px,
                "adj_close": adj_close_px,
                "volume": volumes,
            }
        )

        long = wide.melt(id_vars="obs_date", var_name="attribute", value_name="value")
        long["series_id"] = t
        frames.append(long[["obs_date", "attribute", "value", "series_id"]])

    return pd.concat(frames, ignore_index=True)

@functions_framework.http
def main(requets):
    df = generate_mock_data('2000-01-01', '2026-12-06', seed=42)
    df = gcs.to_bronze_frame(df, 'yahoo')

    print(df.head(10))
    
    return gcs.write_parquet(df, 'quant-regime-datalake', 'yahoo', 'price')
