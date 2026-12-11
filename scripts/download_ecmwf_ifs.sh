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
pip install wxdata

echo "========================================="
echo "Setup complete! Environment '$ENV_NAME' is ready."
echo "To use it in your terminal, run: conda activate $ENV_NAME"
echo "========================================="

### PATHS ###

# GitHub Repository Workspace
repo_root="${GITHUB_WORKSPACE:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"

# ECMWF IFS Geopotential Height Data Directory
ifs_pressure_fields="$repo_root/ECMWF_IFS/PRESSURE/GRIB2"
ifs_surface_fields="$repo_root/ECMWF_IFS/SURFACE/GRIB2"


### DOWNLOADS ###
echo "========================================="
echo "Downloading Data..."
echo "========================================="

# Pressure Fields - Source Server: Google Cloud
# Surface Fields - Source Server: ECMWF Open-Data
wxdata-ecmwf ifs latest -t d -lt pressure -v geopotential_height -v relative_vorticity -v relative_humidity -v temperature -v u-component_of_wind -v v-component_of_wind -l 1000 -l 925 -l 850 -l 700 -l 500 -l 300 -l 250 -l 200 -l 100 -l 50 -cdir "Data/ECMWF_IFS/PRESSURE/GRIB2" -s google -cd True --process False 

wxdata-ecmwf ifs latest -t d -lt surface -v 2-meter_temperature -v 2-meter_dewpoint_temperature -v total_precipitation_rate -v mean_sea_level_pressure -v surface_pressure -v 10-meter_u-wind_component -v 10-meter_v-wind_component -cdir "Data/ECMWF_IFS/SURFACE/GRIB2" -s google -cd True --process False

echo "Searching for .grib2 files..."

# Print each full file path
find "$PWD" "$HOME" /tmp -type f -name "*.grib2" 2>/dev/null

# Print only the unique parent directories (for upload-artifact)
echo "--- Unique Directories ---"
find "$PWD" "$HOME" /tmp -type f -name "*.grib2" -exec dirname {} + 2>/dev/null | sort -u