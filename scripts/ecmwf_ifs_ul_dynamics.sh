#!/bin/bash

# This shell script is the pipeline for ECMWF IFS upper-level dynamics Python scripts for the WxViz Repository
# This script is written and maintained by Eric J. Drewitz

# Exit immediately if a command exits with a non-zero status
set -euo pipefail

# Define environment name
ENV_NAME="ecmwf_ifs_ul_dynamics"

echo "========================================="
echo "Setting up Micromamba & environment: $ENV_NAME"
echo "========================================="

# Bootstrap micromamba if not already available
if ! command -v micromamba &> /dev/null; then
    mkdir -p "$HOME/.local/bin"
    curl -fsSL "https://micro.mamba.pm/api/micromamba/linux-64/latest" | tar -xvj -C "$HOME/.local/bin" --strip-components=1 bin/micromamba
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
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

# Run Python scripts (using --no-capture-output for live GitHub Actions logs)
micromamba run --no-capture-output -n "$ENV_NAME" python plotting/ECMWF_IFS/Dynamics/Global/geopotential_height.py
micromamba run --no-capture-output -n "$ENV_NAME" python plotting/ECMWF_IFS/Dynamics/North_America/geopotential_height.py
micromamba run --no-capture-output -n "$ENV_NAME" python plotting/ECMWF_IFS/Dynamics/CONUS/geopotential_height.py
micromamba run --no-capture-output -n "$ENV_NAME" python plotting/ECMWF_IFS/Dynamics/Europe/geopotential_height.py