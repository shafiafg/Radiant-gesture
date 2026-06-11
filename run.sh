#!/usr/bin/env bash
# =========================================================================
#   RADIANT HAND OVERLAY - Unix (macOS & Linux) Launcher (Production-Grade)
# =========================================================================

# Strict execution controls
set -eo pipefail

# Isolate execution directory to current script parent path
cd "$(dirname "$0")"

# Define colors for native terminal output
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${CYAN}=========================================================================${NC}"
echo -e "${CYAN}  __   __  ___  ___   ___   ___   _  _ _____   _   _   _ _  _ ___   ___ ${NC}"
echo -e "${CYAN}  \\ \\ / / | _ \\| _ \\_ _|   /_\\ | \\| |_   _| | | | | | \\| |   \\ \\ / /  ${NC}"
echo -e "${CYAN}   \\ V /  |   /| _| _|    / _ \\| .\` | | |  | |_| | | .\` | |) \\ V /   ${NC}"
echo -e "${CYAN}    \\_/   |_|_\\|___|___|  /_/ \\_\\_\\_| |_|  |_____|_|_|\\_|___/ |_|    ${NC}"
echo -e "${CYAN}=========================================================================${NC}"
echo -e " [SYSTEM INDUCTION LOG] Booting high-performance Unix graphical overlay runtime..."
echo -e "${CYAN}=========================================================================${NC}"

SCRIPT_NAME="radiant_overlay.py"
MODE="${1:-default}"

# --- 1/4 VERIFY PYTHON PATH ---
echo -e " [1/4] Probing for active system Python implementations..."
PYTHON_EXEC=""
if command -v python3 >/dev/null 2>&1; then
    PYTHON_EXEC="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON_EXEC="python"
else
    echo -e "${RED}[CRITICAL SYSTEM FAULT] NATIVE PYTHON IMPLEMENTATION DISCOVERY FAILED${NC}"
    echo "Python 3 is required but could not be located in your local environmental PATH."
    echo "Please install Python 3.10+ using Homebrew (macOS) or your native packet manager (apt, pacman, dnf)."
    exit 1
fi

# --- 2/4 VIRTUAL ENVIRONMENT MANAGERS ---
if [ ! -d "venv" ]; then
    echo -e " [2/4] Allocating new isolated sandbox environment (venv) using ${GREEN}${PYTHON_EXEC}${NC}..."
    $PYTHON_EXEC -m venv venv || {
        echo -e "${RED}[CRITICAL SYSTEM FAULT] FAILED TO INDUCT LOCAL VIRTUAL ENVIRONMENT${NC}"
        echo "Please verify read/write folder administrator permissions in this workspace directory path."
        exit 1
    }
else
    echo -e " [2/4] Reusing existing cached sandbox virtual environment (venv)..."
fi

echo -e " [3/4] Tuning isolated dependencies and activating environment keys..."
# shellcheck disable=SC1091
source venv/bin/activate || {
    echo -e "${RED}[CRITICAL SYSTEM FAULT] ACTIVATION OF SANDBOX ENVIRONMENT RETRACTED${NC}"
    exit 1
}

# --- 3/4 FETCH & UPGRADE VITAL COMPILER TOOLING ---
echo -e " [4/4] Upgrading installation compiler tools (pip, setuptools, wheel)..."
# We ignore non-zero code in case user is entirely offline (non-blocking)
python -m pip install --upgrade pip setuptools wheel >/dev/null 2>&1 || {
    echo -e "${MAGENTA}[WARNING] Online core installer sync interrupted by network configuration.${NC}"
    echo "          Proceeding with offline cached local dependency wheels."
}

echo -e " [DEBUG] Synching camera hand-tracking libraries (pygame-ce/pygame, opencv-python, mediapipe, numpy)..."
python -m pip install pygame opencv-python mediapipe numpy || {
    echo -e "${RED}=========================================================================${NC}"
    echo -e "${RED}  [CRITICAL SYSTEM FAULT] HARDWARE PIPELINE COMPILATION FAILED${NC}"
    echo -e "${RED}=========================================================================${NC}"
    echo " An error occurred while upgrading or compiling requirements."
    echo " Possible remedies:"
    echo "   1. Check if Xcode CLT (macOS) or build-essential (Linux) compiler tools are installed."
    echo "   2. Delete the local 'venv' folder completely and run bash run.sh again to force full re-download."
    exit 1
}

# --- 4/4 LAUNCH TARGET MULTIPLEXER ---
echo ""
echo -e "${CYAN}=========================================================================${NC}"
echo -e " [LAUNCH CONSOLE STATE] Dispatching active Unix CPU/GPU hardware frames..."
echo -e "${CYAN}=========================================================================${NC}"

case "$MODE" in
    terminal|t)
        echo -e " [RUN] Dispatching high-verbosity terminal graphics engine diagnostics..."
        python "$SCRIPT_NAME" --terminal || {
            echo -e "${RED}[CRITICAL ENGINE FAULT] Python runtime encountered an unexpected execution fault.${NC}"
            exit 1
        }
        ;;
    build|b)
        echo -e " [RUN] Initiating binary compiler modules..."
        if [ -f "build.py" ]; then
            python build.py
        else
            echo -e "${RED}[ERROR] Static compiler module build.py does not exist in workspace.${NC}"
        fi
        ;;
    default|gui|*)
        echo -e " [RUN] Launching full hardware-accelerated computer vision canvas overlay..."
        python "$SCRIPT_NAME" || {
            echo -e "${RED}[CRITICAL ENGINE FAULT] Python application crashed or exited with non-zero code.${NC}"
            exit 1
        }
        ;;
esac

echo -e "${CYAN}=========================================================================${NC}"
echo -e " [SYSTEM TEARDOWN COMPLETE] Thank you for piloting Radiant Hand Overlay."
echo -e "${CYAN}=========================================================================${NC}"
exit 0
