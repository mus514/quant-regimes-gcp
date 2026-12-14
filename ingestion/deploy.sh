#!/usr/bin/env bash

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# --- Defaults ---------------------------------------------------------------

DEFAULT_MEMORY="512Mi"
DEFAULT_CPU="1"
DEFAULT_TIMEOUT="540s"
DEFAULT_MAX_INSTANCES="10"

# --- Parse arguments --------------------------------------------------------

if [ $# -eq 1 ]; then
    ENV="$1"
    DEPLOY_ALL=true

elif [ $# -eq 2 ]; then
    FUNCTION_NAME="$1"
    ENV="$2"
    DEPLOY_ALL=false

else
    echo "Usage:"
    echo "  ./deploy.sh <env>                  # Deploy all functions"
    echo "  ./deploy.sh <function_name> <env>  # Deploy a single function"
    exit 1
fi

PROJECT_ID="lg2-test-mus-2026"
REGION="northamerica-northeast1"
REGION="northamerica-northeast1"
ENTRY_POINT="main"
SERVICE_ACCOUNT="cf-runner@${PROJECT_ID}.iam.gserviceaccount.com"

# --- Read function-level config ---------------------------------------------

read_config(){
    local source_dir="$1"
    local key="$2"
    local default="$3"
    local config_file="${source_dir}/deploy.json"

    

    if [ -f "$config_file" ]; then
        local value=""
        if command -v jq &>/dev/null; then
            value=$(jq -r ".${key} // empty" "$config_file" 2>/dev/null)
        elif command -v python3 &>/dev/null; then
            value=$(python3 -c "
                    import json, functools
                    with open('${config_file}') as f:
                    cfg = json.load(f)
                    keys = '${key}'.split('.')
                    try:
                        result = functools.reduce(lambda d, k: d[k], keys, cfg)
                        print(result)
                    except (KeyError, TypeError):
                        pass" 2>/dev/null)

        fi
        if [ -n "$value" ]; then
            echo "$value"
            return
        fi
    fi    
    echo "$default"
}


echo $(read_config functions/yahoo_ingestion/ scheduler.cron "")
