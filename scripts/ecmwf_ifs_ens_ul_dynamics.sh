#!/bin/bash

# This shell script is the pipeline for ECMWF IFS upper-level dynamics Python scripts for the WxViz Repository

# This script is written and maintained by Eric J. Drewitz

# Exit immediately if a command exits with a non-zero status
set -e

# Define environment name
ENV_NAME="ecmwf_ifs_ens_ul_dynamics"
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

# Create the Conda environment
conda create -n "$ENV_NAME" python=3.13 -y

# Activate the new environment
conda activate "$ENV_NAME"

pip uninstall wxdata

# Install the wxdata package
echo "========================================="
echo "Installing wxdata package..."
echo "========================================="
pip install wxdata --no-cache-dir

echo "========================================="
echo "Setup complete! Environment '$ENV_NAME' is ready."
echo "To use it in your terminal, run: conda activate $ENV_NAME"
echo "========================================="

### PATHS ###

set -euo pipefail

# Always resolves to the top-level WxViz/ folder
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

python plotting/ECMWF_IFS_ENS/Dynamics/Global/geopotential_height.py
python plotting/ECMWF_IFS_ENS/Dynamics/North_America/geopotential_height.py
python plotting/ECMWF_IFS_ENS/Dynamics/CONUS/geopotential_height.py
python plotting/ECMWF_IFS_ENS/Dynamics/Europe/geopotential_height.py