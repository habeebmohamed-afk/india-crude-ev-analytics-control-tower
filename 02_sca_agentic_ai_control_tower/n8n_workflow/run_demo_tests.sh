#!/usr/bin/env bash
set -euo pipefail

WEBHOOK_URL="${N8N_WEBHOOK_URL:-https://YOUR-N8N-INSTANCE.app.n8n.cloud/webhook/sca-cia4-control-tower}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PAYLOAD_FILE="${SCRIPT_DIR}/n8n_test_shipments.json"

if [[ "$WEBHOOK_URL" == *"YOUR-N8N-INSTANCE"* ]]; then
  echo "Set N8N_WEBHOOK_URL first, e.g.:"
  echo '  export N8N_WEBHOOK_URL="https://<your-instance>/webhook/sca-cia4-control-tower"'
  exit 1
fi

for KEY in test_A_critical_ev_eligible test_B_elevated_longhaul_ice test_C_normal_low_risk; do
  echo "============================================================"
  echo "Running scenario: ${KEY}"
  echo "============================================================"
  PAYLOAD=$(python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(json.dumps(d[sys.argv[2]]))" "$PAYLOAD_FILE" "$KEY")
  curl -sS -X POST "$WEBHOOK_URL" -H "Content-Type: application/json" -d "$PAYLOAD" | python3 -m json.tool
  echo ""
done
