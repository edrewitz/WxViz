#!/bin/bash

# This file is the pipeline for all Global Forecast System (GFS) Processes

# This script is written and maintained by Eric J. Drewitz

# Exit immediately if a command exits with a non-zero status
set -e

# Define environment name
ENV_NAME="gfs_pipeline"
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
pip install wxdata

echo "========================================="
echo "Setup complete! Environment '$ENV_NAME' is ready."
echo "To use it in your terminal, run: conda activate $ENV_NAME"
echo "========================================="

### PATHS ###

# GitHub Repository Workspace
repo_root="${GITHUB_WORKSPACE:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"

# GFS 0.25x0.25 Degree Geopotential Height Data Directory
geopotential_height="$repo_root/Data/GFS0P25/GPH/GRIB2"


### DOWNLOADS ###
echo "========================================="
echo "Downloading Data..."
echo "========================================="

# Geopotential Height - Source Server: Google Cloud
wxdata-gfs 0p25 latest -lt pressure -v geopotential_height \
-l 1000 -l 925 -l 850 -l 700 -l 500 -l 300 -l 250 -l 200 -l 100 -l 50 -l 10 \
-cdir=$geopotential_height -s google -cd True --process False

### PYTHON PLOTTING SCRIPTS ###

echo "========================================="
echo "Running Python Scripts..."
echo "========================================="

# Geopotential Height
python $repo_root/python/GFS/Dynamics/geopotential_height.py

echo "geopotential_height.py - Done"