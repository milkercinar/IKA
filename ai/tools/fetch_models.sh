#!/usr/bin/env bash
# Put the detector ONNX files where rover_perception's launch files look for them and check each one
# against the sha256 in its model card (ai/models/*.yaml). ONNX files are not in Git (113 MB > GitHub's
# 100 MB file limit). Host side, repository root:
#   bash ai/tools/fetch_models.sh [finetuned|zeroshot|all]                # download from the GitHub release
#   bash ai/tools/fetch_models.sh [finetuned|zeroshot|all] --from DIR     # copy from a folder (USB, shared drive)
#   bash ai/tools/fetch_models.sh all --export DIR                        # owner: write the files for --from / upload
# Default model: finetuned. Target root: $IKA_DATA_ROOT (default ~/ika_data). An existing file with the
# right sha256 is kept; a file with a wrong sha256 is never installed (the node would refuse it anyway).
# Release: GitHub pre-release ai-models-v1 (model files only, not a software release; ADR 2026-11-24).
set -euo pipefail
cd "$(dirname "$0")/../.."
DATA="${IKA_DATA_ROOT:-$HOME/ika_data}"
RELEASE_TAG="ai-models-v1"

# name | model card | file name in the release / exchange folder | path under $IKA_DATA_ROOT (= launch default)
MODELS="finetuned|rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2.yaml|rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2.onnx|experiments/EXP_AI_009/onnx/rfdetr-nano.onnx
zeroshot|rfdetr-nano-coco-zeroshot-onnx-fp32-v0.1.yaml|rfdetr-nano-coco-zeroshot-onnx-fp32-v0.1.onnx|experiments/EXP_AI_004/onnx/rfdetr-nano.onnx"

WHICH="${1:-finetuned}"; shift || true
MODE=release; DIR=""
case "${1:-}" in
  --from) MODE=from; DIR="${2:?--from needs a folder}" ;;
  --export) MODE=export; DIR="${2:?--export needs a folder}" ;;
  "") ;;
  *) echo "unknown option $1"; exit 2 ;;
esac
case "$WHICH" in finetuned|zeroshot|all) ;; *) echo "model must be finetuned, zeroshot or all"; exit 2 ;; esac

card_sha() { awk '/^onnx_sha256:/ {print $2}' "ai/models/$1"; }
file_sha() { sha256sum "$1" | awk '{print $1}'; }

status=0
while IFS='|' read -r name card asset rel; do
  [ "$WHICH" = all ] || [ "$WHICH" = "$name" ] || continue
  want="$(card_sha "$card")"
  [ -n "$want" ] || { echo "$name: no onnx_sha256 in ai/models/$card"; status=1; continue; }
  target="$DATA/$rel"
  if [ "$MODE" = export ]; then
    [ -f "$target" ] && [ "$(file_sha "$target")" = "$want" ] || { echo "$name: $target missing or sha256 differs from card"; status=1; continue; }
    mkdir -p "$DIR"; cp "$target" "$DIR/$asset"; echo "$name: exported $DIR/$asset"; continue
  fi
  if [ -f "$target" ] && [ "$(file_sha "$target")" = "$want" ]; then
    echo "$name: already in place ($target)"; continue
  fi
  tmp="$(mktemp -d)"
  if [ "$MODE" = from ]; then
    [ -f "$DIR/$asset" ] || { echo "$name: $DIR/$asset not found"; rm -rf "$tmp"; status=1; continue; }
    cp "$DIR/$asset" "$tmp/$asset"
  else
    command -v gh >/dev/null || { echo "gh (GitHub CLI) is needed for the release download; or use --from DIR"; rm -rf "$tmp"; exit 1; }
    gh release download "$RELEASE_TAG" --pattern "$asset" --dir "$tmp" \
      || { echo "$name: download from release $RELEASE_TAG failed (not published yet? use --from DIR)"; rm -rf "$tmp"; status=1; continue; }
  fi
  got="$(file_sha "$tmp/$asset")"
  if [ "$got" != "$want" ]; then
    echo "$name: sha256 $got does not match card $want; not installed"; rm -rf "$tmp"; status=1; continue
  fi
  mkdir -p "$(dirname "$target")"; mv "$tmp/$asset" "$target"; rm -rf "$tmp"
  echo "$name: installed $target (sha256 ok)"
done <<< "$MODELS"
exit $status
