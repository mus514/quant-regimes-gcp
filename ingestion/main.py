import os
import sys
from pathlib import Path

import functions_framework
import pandas as pd
from flask import Request


from sources import yahoo
from common import gcs

@functions_framework.http
def main(requets):
    df = yahoo.generate_mock_data('2000-01-01', '2026-12-06', seed=42)
    df = gcs.to_bronze_frame(df, 'yahoo')

    print(df.head(10))
    
    return gcs.write_parquet(df, 'quant-regime-datalake', 'yahoo', 'price')
