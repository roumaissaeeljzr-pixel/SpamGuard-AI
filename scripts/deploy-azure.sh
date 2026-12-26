#!/usr/bin/env bash
set -euo pipefail

if [[ ! "$IMAGE_REF" =~ ^ghcr\.io/roumaissaeeljzr-pixel/spamguard-ai@sha256:[a-f0-9]{64}$ ]]; then
  echo "Invalid image reference"
  exit 1
fi

MANIFEST=$( {
  cat k8s/namespace.yaml
  echo "---"
  sed -E "s|^([[:space:]]*image:).*|\1 $IMAGE_REF|" k8s/deployment.yaml
  echo "---"
  cat k8s/service.yaml
} | base64 -w0)

RESULT=$(az vm run-command invoke \
  -g rg-spamguard-ai \
  -n vm-spamguard-k3s \
  --command-id RunShellScript \
  --scripts "set -e
    echo '$MANIFEST' | base64 -d > /tmp/spamguard.yaml
    k3s kubectl apply -f /tmp/spamguard.yaml
    k3s kubectl -n spamguard rollout status deployment/spamguard --timeout=300s
    k3s kubectl -n spamguard get deployment,pods,svc
    k3s kubectl -n spamguard rollout history deployment/spamguard
    echo SPAMGUARD_DEPLOY_OK" \
  --query 'value[].message' -o tsv)

printf '%s\n' "$RESULT"
grep -q '^SPAMGUARD_DEPLOY_OK$' <<< "$RESULT"
