import os
import sys
from pathlib import Path

import functions_framework
import pandas as pd
from flask import Request


from sources import yahoo
from common import gcs

@functions_framework.http
def main(request):

    df = yahoo.fetch('2000-01-01', '2026-12-06')
    df = gcs.to_bronze_frame(df, 'yahoo')
    
    return gcs.write_parquet(df, 'quant-regimes-datalake', 'yahoo', 'price')


print(main())




