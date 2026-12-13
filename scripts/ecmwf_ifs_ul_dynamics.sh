#!/bin/bash

# This shell script is the pipeline for ECMWF IFS upper-level dynamics Python scripts for the WxViz Repository

# This script is written and maintained by Eric J. Drewitz

# Exit immediately if a command exits with a non-zero status
set -euo pipefail

# Define environment name
ENV_NAME="ecmwf_ifs_ul_dynamics"
current_dir=$(pwd)

echo "========================================="
echo "Creating new Conda environment: $ENV_NAME"
echo "========================================="

# Initialize Conda for this script session
# This replicates how conda init injects conda commands into your shell
if [ -f "$HOME/miniconda3/etc/profile.d/conda.sh" ]; then
    source "$HOME/miniconda3/etc/profile.d/conda.sh"
elif [ -f "$HOME/anaconda3/etc/profile.d/conda.sh" ]; then
    source "$HOME/anaconda3/etc/profile.d/conda.sh"
else
    echo "Error: Conda installation not found in your home directory."
    exit 1
fi

# Create the Conda environment using mamba
echo "========================================="
echo "Creating "$ENV_NAME" Environment..."
echo "Installing wxdata package..."
echo "========================================="

mamba create -y -n "$ENV_NAME" -c conda-forge --override-channels python=3.13 wxdata

# Activate the new environment
mamba activate "$ENV_NAME"

echo "========================================="
echo "Setup complete! Environment '$ENV_NAME' is ready."
echo "========================================="

### PATHS ###

# Always resolves to the top-level WxViz/ folder
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

mamba run -n "$ENV_NAME"  plotting/ECMWF_IFS/Dynamics/Global/geopotential_height.py
mamba run -n "$ENV_NAME"  plotting/ECMWF_IFS/Dynamics/North_America/geopotential_height.py
mamba run -n "$ENV_NAME"  plotting/ECMWF_IFS/Dynamics/CONUS/geopotential_height.py
mamba run -n "$ENV_NAME"  plotting/ECMWF_IFS/Dynamics/Europe/geopotential_height.py