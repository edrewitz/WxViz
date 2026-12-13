#!/bin/bash

# This file is the pipeline for all ECMWF IFS Processes

# This script is written and maintained by Eric J. Drewitz

# Exit immediately if a command exits with a non-zero status
set -e

# Define environment name
ENV_NAME="ecmwf_ifs"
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

# GitHub Repository Workspace
repo_root="${GITHUB_WORKSPACE:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"

cd "$repo_root"

python plotting/ECMWF_IFS/Global/geopotential_height.py
python plotting/ECMWF_IFS/North_America/geopotential_height.py
python plotting/ECMWF_IFS/CONUS/geopotential_height.py