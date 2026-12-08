#!/bin/bash

# This script downloads the latest GFS 0.25x0.25 Pressure and Surface Levels from different servers.
# GFS Pressure - Amazon Web Services
# GFS Surface - Google Cloud

# This script was written by Eric J. Drewitz

# Exit immediately if a command exits with a non-zero status
set -e

# Define environment name
ENV_NAME="download_gfs"
current_dir=$(pwd)

echo "========================================="
echo "Creating new Conda environment: $ENV_NAME"
echo "========================================="

# 1. Initialize Conda for this script session
# This replicates how conda init injects conda commands into your shell
if [ -f "$HOME/miniconda3/etc/profile.d/conda.sh" ]; then
    source "$HOME/miniconda3/etc/profile.d/conda.sh"
elif [ -f "$HOME/anaconda3/etc/profile.d/conda.sh" ]; then
    source "$HOME/anaconda3/etc/profile.d/conda.sh"
else
    echo "Error: Conda installation not found in your home directory."
    exit 1
fi

# 2. Create the Conda environment
conda create -n "$ENV_NAME" python=3.14 -y

# 3. Activate the new environment
conda activate "$ENV_NAME"

pip uninstall wxdata

# 4. Install the wxdata package
echo "========================================="
echo "Installing wxdata package..."
echo "========================================="
pip install wxdata

echo "========================================="
echo "Setup complete! Environment '$ENV_NAME' is ready."
echo "To use it in your terminal, run: conda activate $ENV_NAME"
echo "========================================="

# Define Paths

pressure_grib="$current_dir/Data/GFS0P25/PRESSURE/GRIB2"
surface_grib="$current_dir/Data/GFS0P25/SURFACE/GRIB2"

pressure_netcdf="$current_dir/Data/GFS0P25/PRESSURE/NETCDF"
surface_netcdf="$current_dir/Data/GFS0P25/SURFACE/NETCDF"

wxdata-gfs 0p25 latest -lt pressure -v geopotential_height -cdir=$pressure_grib \
--netcdf True --ncdir=$pressure_netcdf --ncfname gfs_pressure.nc &
wxdata-gfs 0p25 latest -lt surface -v pressure -cdir=$surface_grib \
--netcdf True --ncdir=$surface_netcdf --ncfname gfs_surface.nc
