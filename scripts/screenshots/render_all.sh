#!/usr/bin/env bash
# Regenerate all matched Rev B screenshots: ISO, bottom showerhead, XZ section,
# XZ section isometric, and isolated fluid-domain views for baffled and unbaffled
# baseline and thick-plate variants.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUT_ROOT="${1:-$ROOT/screenshots}"
CLI="${SOLIDCRAFT_CLI:-/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli}"
SHOTS="$ROOT/scripts/screenshots"

BASELINE="$ROOT/rocket_injector_baseline.sc"
THICK="$ROOT/rocket_injector_thick_plate.sc"

mkdir -p "$OUT_ROOT"

render_solid() {
  local NAME="$1"
  local DESIGN="$2"
  local MIDZ="$3"
  "$CLI" snapshot "$SHOTS/show_assembled.json" --in "$DESIGN" \
    --out "$OUT_ROOT/${NAME}_iso.png" --view iso --no-grid --no-axes \
    --width 1600 --height 1200 --quality fine >/dev/null
  "$CLI" snapshot "$SHOTS/show_faceplate_only.json" --in "$DESIGN" \
    --out "$OUT_ROOT/${NAME}_bottom.png" --view bottom --no-grid --no-axes \
    --width 1600 --height 1200 --quality fine >/dev/null
  "$CLI" snapshot "$SHOTS/show_assembled.json" --in "$DESIGN" \
    --out "$OUT_ROOT/${NAME}_section_xz.png" \
    --section "y=0,flip" \
    --camera "{\"target\":[0,0,$MIDZ],\"yaw\":0,\"pitch\":0,\"distance\":420}" \
    --no-grid --no-axes --width 1600 --height 1200 --quality fine >/dev/null
  "$CLI" snapshot "$SHOTS/show_assembled.json" --in "$DESIGN" \
    --out "$OUT_ROOT/${NAME}_section_xz_iso.png" \
    --section "y=-0.5,flip" \
    --camera "{\"target\":[0,0,$MIDZ],\"yaw\":0.65,\"pitch\":0.35,\"distance\":380}" \
    --no-grid --no-axes --width 1600 --height 1200 --quality fine >/dev/null
}

render_fluid() {
  local NAME="$1"
  local DESIGN="$2"
  "$CLI" snapshot "$SHOTS/show_fluid_only.json" --in "$DESIGN" \
    --out "$OUT_ROOT/${NAME}_fluid.png" --view iso --no-grid --no-axes \
    --width 1600 --height 1200 --quality fine >/dev/null
}

render_solid "rocket_injector_baseline" "$BASELINE" "45"
render_solid "rocket_injector_thick_plate" "$THICK" "47"
render_fluid "injector_baffled_baseline" "$ROOT/variants/fluid_baffled_baseline.sc"
render_fluid "injector_unbaffled" "$ROOT/variants/fluid_unbaffled_baseline.sc"
render_fluid "injector_baffled_thick_plate" "$ROOT/variants/fluid_baffled_thick_plate.sc"
render_fluid "injector_unbaffled_thick_plate" "$ROOT/variants/fluid_unbaffled_thick_plate.sc"

echo "Rendered screenshots to $OUT_ROOT"
ls -1 "$OUT_ROOT"
