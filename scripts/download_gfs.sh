#!/bin/bash

# This file is the pipeline for all Global Forecast System (GFS) Processes

# This script is written and maintained by Eric J. Drewitz

# Exit immediately if a command exits with a non-zero status
set -e

# Define environment name
ENV_NAME="gfs"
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

# GFS 0.25x0.25 Degree Directories by type of level surface
gfs_pressure_fields="$repo_root/Data/GFS0P25/PRESSURE/GRIB2"
gfs_surface_fields="$repo_root/Data/GFS0P25/SURFACE/GRIB2"
gfs_2m_height_fields="$repo_root/Data/GFS0P25/2_METER_HEIGHT/GRIB2"
gfs_10m_height_fields="$repo_root/Data/GFS0P25/10_METER_HEIGHT/GRIB2"

### DOWNLOADS ###
echo "========================================="
echo "Downloading Data..."
echo "========================================="

# Pressure Fields - Source Server: Google Cloud
# Surface Fields - Source Server: NCEP/NOMADS
# Downloads are in parallel - We can have 2 parallel downloads at once given we have 2 cores per repository for each job. 
wxdata-gfs 0p25 latest -lt pressure \
-v geopotential_height -v absolute_vorticity -v relative_humidity -v temperature -v u-component_of_wind -v v-component_of_wind \
-l 1000 -l 925 -l 850 -l 700 -l 500 -l 300 -l 250 -l 200 -l 100 -l 50 -l 10 \
-cdir=$gfs_pressure_fields -s google -cd True --process False & 
wxdata-gfs 0p25 latest -lt surface \
-v pressure -v precipitation_rate -cdir=$gfs_surface_fields -s noaa -cd True --process False

wait

# Height Above Ground Fields - Source Server: Amazon Web Services [2m] and Google Cloud [10m]
wxdata-gfs 0p25 latest -lt height_above_ground -l 2 -v temperature -v dew_point -v relative_humidity -cdir=$gfs_2m_height_fields -s aws -cd True --process False &
wxdata-gfs 0p25 latest -lt height_above_ground -l 10 -v u-component_of_wind -v v-component_of_wind -cdir=$gfs_10m_height_fields -s google -cd True --process False

#wait

echo "========================================="
echo "GFS0P25 Download Complete"
echo "========================================="