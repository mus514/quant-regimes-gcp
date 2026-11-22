import json
import os
from datetime import date, datetime, timedelta, timezone

import functions_framework
import pandas as pd
import yfinance as yf
from google.cloud import storage

BUCKET_NAME = os.environ.get("BUCKET_NAME", "quant-regimes-devp-lake-raw")
PREFIX = os.environ.get("GCS_PREFIX", "yfinance")

TICKERS = [
    "SPY", "XIU.TO", "EFA", "EEM", "TLT", "XBB.TO", "HYG", "GLD", "DBC", "VNQ",
    "^VIX", "^MOVE", "CL=F", "GC=F", "HG=F", "KRBN"
]

storage_client = storage.Client()


def fetch(start: str, end: str) -> pd.DataFrame:
    raw = yf.download(TICKERS, start=start, end=end, auto_adjust=False,
                      group_by="ticker", threads=True, progress=False)
    
    if raw is None or raw.empty:
        return pd.DataFrame(columns=["obs_date", "attribute", "value", "series_id"])

    frames = []
    for t in TICKERS:
        if t not in raw.columns.get_level_values(0):
            continue

        sub = raw[t].dropna(how="all").reset_index().rename(columns={"Date": "obs_date"})
        long = sub.melt(id_vars="obs_date", var_name="attribute", value_name="value")
        long["attribute"] = long["attribute"].str.lower().str.replace(" ", "_")
        long["series_id"] = t
        frames.append(long)
    
    return pd.concat(frames, ignore_index=True)


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["obs_date"] = pd.to_datetime(df["obs_date"]).dt.date
    df["value"] = pd.to_numeric(df["value"], errors="coerce").astype("float64")
    df["attribute"] = df["attribute"].astype("string")
    df["series_id"] = df["series_id"].astype("string")
    return df

def _json_response(body: dict, status: int = 200):
    return (json.dumps(body), status, {"Content-Type": "application/json"})

@functions_framework.http
def ingest_yfinance(request):
    """HTTP entry point.
    Optional JSON body or query params: start (YYYY-MM-DD), end (YYYY-MM-DD).
    Defaults: start = today - 7 days, end = today + 1 day (end is exclusive in yfinance).
    """
    body = request.get_json(silent=True) or {}
    today = date.today()
    #start = body.get("start") or request.args.get("start") or (today - timedelta(days=252)).isoformat()
    #end = body.get("end") or request.args.get("end") or (today - timedelta(days=1)).isoformat()

    start = '2025-05-06'
    end = '2026-05-06'

    try:
        df = _clean(fetch(start, end))
    except Exception as exc:
        print(f"yfinance fetch failed: {exc}")
        return _json_response({"status": "error", "message": f"fetch failed: {exc}"}, 502)

    now = datetime.now(timezone.utc)
    blob_name = (
        f"{PREFIX}/ingest_date={now:%Y-%m-%d}/"
        f"prices_1991-05-06_2026-05-06_{now:%H%M%S}.parquet"
    )
    local_path = "/tmp/prices.parquet"  # /tmp is the only writable path

    try:
        df.to_parquet(local_path, index=False, engine="pyarrow")
        blob = storage_client.bucket(BUCKET_NAME).blob(blob_name)
        blob.upload_from_filename(local_path, content_type="application/octet-stream")
    except Exception as exc:
        print(f"Upload failed: {exc}")
        return _json_response({"status": "error", "message": f"upload failed: {exc}"}, 500)
    finally:
        if os.path.exists(local_path):
            os.remove(local_path)

    return _json_response({
        "status": "ok",
        "bucket": BUCKET_NAME,
        "object": blob_name,
        "rows": int(len(df)),
        "series": int(df["series_id"].nunique()),
        "start": '1991-05-06',
        "end": '2026-05-06',
    })

