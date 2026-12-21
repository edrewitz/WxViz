#!/bin/bash

# This shell script is the pipeline for GFS0P25 500 MB Geopotential Height Python scripts for the WxViz Repository
# This script is written and maintained by Eric J. Drewitz

# Exit immediately if a command exits with a non-zero status
set -euo pipefail

# Define environment name
ENV_NAME="gfs_gph_500"

echo "========================================="
echo "Setting up Micromamba & environment: $ENV_NAME"
echo "========================================="

# Bootstrap micromamba if not already available
if ! command -v micromamba &> /dev/null; then
  mkdir -p "$HOME/.local/bin"
  curl -fsSL --retry 5 --retry-delay 2 --connect-timeout 15 --max-time 60 \
    "https://micro.mamba.pm/api/micromamba/linux-64/latest" \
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

micromamba run -n "$ENV_NAME" python -u plotting/GFS/Dynamics/GPH/gph_500.py