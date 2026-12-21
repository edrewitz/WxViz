#!/bin/bash

# This shell script is the pipeline for ECMWF IFS 500 MB Geopotential Height Python scripts for the WxViz Repository
# This script is written and maintained by Eric J. Drewitz

# Exit immediately if a command exits with a non-zero status
set -euo pipefail

# Define environment name
ENV_NAME="ecmwf_ifs_gph_500"

echo "========================================="
echo "Setting up Micromamba & environment: $ENV_NAME"
echo "========================================="

# Bootstrap micromamba if not already available
if ! command -v micromamba &> /dev/null; then
  mkdir -p "$HOME/.local/bin"
  BASE_URL="https://github.com"
  RELEASE_PATH="mamba-org/micromamba-releases/releases/latest/download/micromamba-linux-64.tar.bz2"
  curl -fsSL --retry 5 --retry-delay 2 "${BASE_URL}/${RELEASE_PATH}" \
    | tar -xj -C "$HOME/.local/bin" --strip-components=1 bin/micromamba
  export PATH="$HOME/.local/bin:$PATH"
fi

export MAMBA_ROOT_PREFIX="${RUNNER_TEMP:-$HOME}/micromamba"

# Create the environment and install packages from conda-forge
echo "========================================="
echo "Creating $ENV_NAME Environment..."
echo "Installing wxdata package..."
echo "========================================="

micromamba create -y -n "$ENV_NAME" -c conda-forge --override-channels python=3.13 wxdata

echo "========================================="
echo "Setup complete! Environment '$ENV_NAME' is ready."
echo "========================================="

### PATHS ###

# Always resolves to the top-level WxViz/ folder
REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "$REPO_ROOT"

### Running Python Scripts ###

micromamba run -n "$ENV_NAME" python -u plotting/ECMWF_IFS/Dynamics/GPH/gph_500.py