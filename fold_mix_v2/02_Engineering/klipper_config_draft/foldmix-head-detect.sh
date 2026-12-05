#!/usr/bin/env bash
# Fold Mix v2.1 / R2 — Pre-Klipper CAN Toolhead Auto-Detection Script
# Scans Klipper CAN bus for known toolhead UUIDs and updates toolhead_active.cfg symlink.
# Falls back safely to toolheads/toolhead_none.cfg if no toolhead or an unknown UUID is found.

set -euo pipefail

CONFIG_DIR="${FOLDMIX_CONFIG_DIR:-/home/biqu/printer_data/config}"
CAN_IFACE="${FOLDMIX_CAN_IFACE:-can0}"
PYTHON_BIN="${FOLDMIX_PYTHON_BIN:-/home/biqu/klippy-env/bin/python}"
QUERY_SCRIPT="${FOLDMIX_QUERY_SCRIPT:-/home/biqu/klipper/scripts/canbus_query.py}"

# Replace placeholders with actual 12-hex CAN UUIDs after flashing EBB36 toolhead boards
UUID_PLA="${FOLDMIX_UUID_PLA:-__TBD_PLA_EBB36_UUID__}"
UUID_WAX="${FOLDMIX_UUID_WAX:-__TBD_WAX_EBB36_UUID__}"

PLA_CFG="toolheads/toolhead_pla.cfg"
WAX_CFG="toolheads/toolhead_wax.cfg"
NONE_CFG="toolheads/toolhead_none.cfg"

MOCK_FILE=""
DRY_RUN=0

usage() {
    cat <<EOF
Usage: $(basename "$0") [OPTIONS]
  --config-dir <dir>    Klipper config directory (default: $CONFIG_DIR)
  --iface <iface>       CAN interface name (default: $CAN_IFACE)
  --mock-output <file>  Read simulated canbus_query.py output from file instead of querying CAN
  --dry-run             Print decision without modifying toolhead_active.cfg symlink
  -h, --help            Show help
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --config-dir)
            CONFIG_DIR="$2"; shift 2 ;;
        --iface)
            CAN_IFACE="$2"; shift 2 ;;
        --mock-output)
            MOCK_FILE="$2"; shift 2 ;;
        --dry-run)
            DRY_RUN=1; shift ;;
        -h|--help)
            usage; exit 0 ;;
        *)
            echo "Unknown option: $1" >&2
            usage >&2
            exit 2 ;;
    esac
done

QUERY_OUT=""
if [[ -n "$MOCK_FILE" ]]; then
    if [[ -f "$MOCK_FILE" ]]; then
        QUERY_OUT="$(cat "$MOCK_FILE")"
    else
        echo "[foldmix-head-detect] ERROR: mock file not found: $MOCK_FILE" >&2
        exit 1
    fi
else
    if [[ -x "$PYTHON_BIN" && -f "$QUERY_SCRIPT" ]] && ip link show "$CAN_IFACE" >/dev/null 2>&1; then
        QUERY_OUT="$("$PYTHON_BIN" "$QUERY_SCRIPT" "$CAN_IFACE" 2>&1 || true)"
    else
        echo "[foldmix-head-detect] WARN: CAN interface '$CAN_IFACE' or query tool unavailable; defaulting to unloaded mode."
    fi
fi

# Extract 12-hex canbus_uuid tokens from lines such as:
# Found canbus_uuid=a1b2c3d4e5f6, Application: Klipper
DETECTED_UUIDS="$(printf '%s\n' "$QUERY_OUT" | grep -oE 'canbus_uuid=[0-9a-fA-F]{12}' | cut -d= -f2 | tr '[:upper:]' '[:lower:]' || true)"

TARGET_CFG="$NONE_CFG"
DETECTED_ROLE="none"

PLA_LOWER="$(printf '%s' "$UUID_PLA" | tr '[:upper:]' '[:lower:]')"
WAX_LOWER="$(printf '%s' "$UUID_WAX" | tr '[:upper:]' '[:lower:]')"

HAS_PLA=0
HAS_WAX=0
for u in $DETECTED_UUIDS; do
    if [[ "$u" == "$PLA_LOWER" ]]; then
        HAS_PLA=1
    elif [[ "$u" == "$WAX_LOWER" ]]; then
        HAS_WAX=1
    fi
done

if [[ "$HAS_PLA" -eq 1 && "$HAS_WAX" -eq 1 ]]; then
    echo "[foldmix-head-detect] WARN: Both PLA and WAX UUIDs detected simultaneously! Falling back to safe unloaded mode." >&2
    TARGET_CFG="$NONE_CFG"
    DETECTED_ROLE="conflict_fallback_none"
elif [[ "$HAS_PLA" -eq 1 ]]; then
    TARGET_CFG="$PLA_CFG"
    DETECTED_ROLE="pla"
elif [[ "$HAS_WAX" -eq 1 ]]; then
    TARGET_CFG="$WAX_CFG"
    DETECTED_ROLE="wax"
elif [[ -n "$DETECTED_UUIDS" ]]; then
    echo "[foldmix-head-detect] WARN: Unrecognized CAN UUID(s) [$(printf '%s' "$DETECTED_UUIDS" | tr '\n' ' ')]; falling back to safe unloaded mode."
    TARGET_CFG="$NONE_CFG"
    DETECTED_ROLE="unknown_fallback_none"
else
    echo "[foldmix-head-detect] INFO: No CAN toolhead detected; using safe unloaded mode."
    TARGET_CFG="$NONE_CFG"
    DETECTED_ROLE="none"
fi

echo "[foldmix-head-detect] role=$DETECTED_ROLE target=$TARGET_CFG"

if [[ "$DRY_RUN" -eq 0 ]]; then
    mkdir -p "$CONFIG_DIR"
    ln -sfn "$TARGET_CFG" "$CONFIG_DIR/toolhead_active.cfg"
    echo "[foldmix-head-detect] Updated symlink: $CONFIG_DIR/toolhead_active.cfg -> $TARGET_CFG"
fi
