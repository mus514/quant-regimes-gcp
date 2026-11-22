#!/usr/bin/env bash
set -euo pipefail

PROJECT_ID="quant-regimes-devp"
REGION="northamerica-northeast1"
FUNCTION_NAME="ingest-yfinance"
BUCKET_NAME="quant-regimes-devp-lake-raw"
SERVICE_ACCOUNT="sa-upload-fn@${PROJECT_ID}.iam.gserviceaccount.com"

gcloud functions deploy "${FUNCTION_NAME}" \
  --gen2 \
  --project="${PROJECT_ID}" \
  --region="${REGION}" \
  --runtime=python312 \
  --source=. \
  --entry-point=ingest_yfinance \
  --trigger-http \
  --no-allow-unauthenticated \
  --service-account="${SERVICE_ACCOUNT}" \
  --set-env-vars="BUCKET_NAME=${BUCKET_NAME},GCS_PREFIX=raw/yfinance" \
  --memory=512Mi \
  --timeout=300s
