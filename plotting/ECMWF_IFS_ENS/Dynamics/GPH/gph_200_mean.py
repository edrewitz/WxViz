#!/usr/bin/env python3

# This script plots the 50-Member ECMWF IFS Ensemble Mean 200 MB Geopotential Height Graphics

# This script was written by Eric J. Drewitz

###############
### IMPORTS ###
###############

import os
import matplotlib as mpl
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import numpy as np
import pandas as pd


from datetime import datetime, timedelta, UTC
from pathlib import Path
from wxdata import(
    ecmwf_ifs_ens,
    commit_and_push
)

# Get the absolute directory where this python script is located in the WxViz GitHub Repository
repo_root = Path(os.environ.get("GITHUB_WORKSPACE") or Path(__file__).resolve().parents[1])

### IMAGE PATHS ###

target_folder_global = os.path.join(repo_root, "Graphics/ECMWF IFS ENSEMBLE MEAN/Dynamics/Geopotential Height/200/Global")
target_folder_na = os.path.join(repo_root, "Graphics/ECMWF IFS ENSEMBLE MEAN/Dynamics/Geopotential Height/200/North America")
target_folder_conus = os.path.join(repo_root, "Graphics/ECMWF IFS ENSEMBLE MEAN/Dynamics/Geopotential Height/200/CONUS")
target_folder_eu = os.path.join(repo_root, "Graphics/ECMWF IFS ENSEMBLE MEAN/Dynamics/Geopotential Height/200/Europe")


# Extract the current time in UTC
now = datetime.now(UTC)

# Set all of our text to bold using matplotlib rcParams
mpl.rcParams['font.weight'] = 'bold'

# Create our graphics directories
os.makedirs(target_folder_global, exist_ok=True)
os.makedirs(target_folder_na, exist_ok=True)
os.makedirs(target_folder_conus, exist_ok=True)
os.makedirs(target_folder_eu, exist_ok=True)

############################################################################
#### DOWNLOAD ECMWF IFS ENSEMBLE 50-MEMBERS 200 MB GEOPOTENTIAL HEIGHT #####
############################################################################

### SOURCE: Google Cloud ###

# Ingest our data (Default Settings in WxData ECMWF IFS Client)
# Western Bound = -180 (180°W)
# Eastern Bound = 180 (180°E)
# Southern Bound = -90 (90°S)
# Northern Bound = 90 (90°N)


ds = ecmwf_ifs_ens(variables=['geopotential height'],
                        levels=[200],
                        source='google',
                        clear_data=True,
                        custom_directory=f"{repo_root}/ECMWF_IFS_ENS/GPH_200")



# Find 50-Member Ensemble Mean
ds = ds.mean(dim='number')

#### GLOBAL ####
# Clears out old image files if they exist
try:
    for file in os.listdir(f"{target_folder_global}"):
        os.remove(f"{target_folder_global}/{file}")
except Exception as e:
    pass

# Create our figure
for i in range(0, len(ds['step']), 1):
    fig = plt.figure(figsize=(12,12))
    
    # Create our subplot with a PlateCarree (lat/lon) projection
    ax = fig.add_subplot(1,1,1, projection=ccrs.PlateCarree())
    
    # Set our boundaries in a latlon format of [western_bound, eastern_bound, southern_bound, northern_bound] followed by our PlateCarree projection
    ax.set_extent([-180, 180, -90, 90], ccrs.PlateCarree())
    
    # Add our features to the map 
    # Add our coastlines
    ax.add_feature(cfeature.COASTLINE.with_scale('50m'), 
                   linewidth=0.75, 
                   zorder=3)
    
    # Add the oceans, land, states, lakes and Canadian provinces and color them light cyan
    ax.add_feature(cfeature.OCEAN, 
                   color='lightcyan', 
                   zorder=1)
    
    ax.add_feature(cfeature.LAKES, 
                   color='lightcyan', 
                   zorder=1)
    
    ax.add_feature(cfeature.LAND, 
                   color='navajowhite', 
                   zorder=1)
    
    # 200mb Geopotential Height Contours
    c = ax.contour(ds['longitude'], 
                   ds['latitude'], 
                   (ds['geopotential_height'][i, :, :])/10, 
                   levels=np.arange(1080, 1264, 4), 
                   transform=ccrs.PlateCarree(), 
                   colors='black', 
                   linewidths=0.75)
    
    # Contour labels
    ax.clabel(c, fontsize=6, inline=True)
    
    # 200mb Geopotential Height Filled Contours
    cs = ax.contourf(ds['longitude'], 
                   ds['latitude'], 
                   (ds['geopotential_height'][i, :, :])/10, 
                   levels=np.arange(1080, 1264, 4), 
                   transform=ccrs.PlateCarree(),
                   alpha=0.25,
                   cmap='jet',
                   extend='both')
    
    # Create our colorbar for our filled contours
    fig.colorbar(cs, 
                 shrink=0.45, 
                 pad=0.01,
                 ticks=np.arange(1080, 1270, 10))
    

    # Plot title
    plt.title(f"ECMWF IFS 0.25x0.25 DEGREE ENSEMBLE MEAN 200 MB GEOPOTENTIAL HEIGHT", 
                   fontsize=8, 
                   fontweight='bold',
                   bbox=dict(boxstyle='round', 
                                facecolor='bisque'),
                   loc='left')
    
    # Extract our valid time as a datetime object
    valid_time = pd.to_datetime(ds['valid_time'].values)
    
    # Gets our new forecast hour (eventhough we are plotting the initial frame)
    times = ds['step'].values
    forecast_time = valid_time + timedelta(hours=int(times[i]))
    
    # Secondary title for our model runtime
    plt.title(f"Forecast Valid: {forecast_time.strftime('%m/%d/%Y %H:00')} (t+{int(times[i])} HR)\nModel Initialization: {valid_time.strftime('%m/%d/%Y %H:00')} UTC", 
                    fontsize=7, 
                    fontweight='bold',
                    bbox=dict(boxstyle='round', 
                                facecolor='bisque'),
                    loc='right')
    
    # Adding my signature on the plot
    ax.text(0, 
            -0.001, 
            f"Plot Created by Eric J. Drewitz at {now.strftime('%m/%d %H:%M')} UTC - Powered by WxData", 
            transform=ax.transAxes, 
            fontsize=6, 
            fontweight='bold', 
            bbox=dict(boxstyle='round', 
                    facecolor='bisque'),
            zorder=15)
    
    # Filename
    if int(times[i]) < 10:
        filename = f"ecmwf_ifs_ens_mean_gph_200_{valid_time.strftime('%m%d%Y%H')}_f00{int(times[i])}.png"
    elif int(times[i]) >= 10 and int(times[i]) < 100:
        filename = f"ecmwf_ifs_ens_mean_gph_200_{valid_time.strftime('%m%d%Y%H')}_f0{int(times[i])}.png"
    else:
        filename = f"ecmwf_ifs_ens_mean_gph_200_{valid_time.strftime('%m%d%Y%H')}_f{int(times[i])}.png"
    
    # Saves our frame to our graphics directory
    fig.savefig(f"{target_folder_global}/{filename}", bbox_inches='tight')
    
    plt.close(fig)
    
commit_and_push(target_folder_global, "ECMWF IFS Ensemble Mean 200mb Geopotential Height Global Updated")
    
print(f"ECMWF IFS 0.25x0.25 Degree Ensemble Mean 200mb Geopotential Height Global Saved To: f:{target_folder_global}")

#### NORTH AMERICA ####
# Clears out old image files if they exist
try:
    for file in os.listdir(f"{target_folder_na}"):
        os.remove(f"{target_folder_na}/{file}")
except Exception as e:
    pass

# Create our figure
for i in range(0, len(ds['step']), 1):
    fig = plt.figure(figsize=(12,12))
    
    # Create our subplot with a PlateCarree (lat/lon) projection
    ax = fig.add_subplot(1,1,1, projection=ccrs.PlateCarree())
    
    # Set our boundaries in a latlon format of [western_bound, eastern_bound, southern_bound, northern_bound] followed by our PlateCarree projection
    ax.set_extent([-180, -40, 20, 85], ccrs.PlateCarree())
    
    # Add our features to the map 
    # Add our coastlines
    ax.add_feature(cfeature.COASTLINE.with_scale('50m'), 
                   linewidth=0.75, 
                   zorder=3)
    
    # Add Borders
    ax.add_feature(
        cfeature.BORDERS.with_scale('50m'),
        edgecolor='black',
        facecolor='none',
        linewidth=0.75,
        zorder=10
    )
    
    ax.add_feature(
        cfeature.STATES.with_scale('50m'),
        edgecolor='black',
        facecolor='none',
        linewidth=0.75,
        zorder=10
    )
    
    # Add the oceans, land, states, lakes and Canadian provinces and color them light cyan
    ax.add_feature(cfeature.OCEAN, 
                   color='lightcyan', 
                   zorder=1)
    
    ax.add_feature(cfeature.LAKES, 
                   color='lightcyan', 
                   zorder=1)
    
    ax.add_feature(cfeature.LAND, 
                   color='navajowhite', 
                   zorder=1)
    
    # 200mb Geopotential Height Contours
    c = ax.contour(ds['longitude'], 
                   ds['latitude'], 
                   (ds['geopotential_height'][i, :, :])/10, 
                   levels=np.arange(1080, 1264, 4), 
                   transform=ccrs.PlateCarree(), 
                   colors='black', 
                   linewidths=0.75)
    
    # Contour labels
    ax.clabel(c, fontsize=6, inline=True)
    
    # 200mb Geopotential Height Filled Contours
    cs = ax.contourf(ds['longitude'], 
                   ds['latitude'], 
                   (ds['geopotential_height'][i, :, :])/10, 
                   levels=np.arange(1080, 1264, 4), 
                   transform=ccrs.PlateCarree(),
                   alpha=0.25,
                   cmap='jet',
                   extend='both')
    
    # Create our colorbar for our filled contours
    fig.colorbar(cs, 
                 shrink=0.45, 
                 pad=0.01,
                 ticks=np.arange(1080, 1270, 10))
    

    # Plot title
    plt.title(f"ECMWF IFS 0.25x0.25 DEGREE 200 MB GEOPOTENTIAL HEIGHT", 
                   fontsize=8, 
                   fontweight='bold',
                   bbox=dict(boxstyle='round', 
                                facecolor='bisque'),
                   loc='left')
    
    # Extract our valid time as a datetime object
    valid_time = pd.to_datetime(ds['valid_time'].values)
    
    # Gets our new forecast hour (eventhough we are plotting the initial frame)
    times = ds['step'].values
    forecast_time = valid_time + timedelta(hours=int(times[i]))
    
    # Secondary title for our model runtime
    plt.title(f"Forecast Valid: {forecast_time.strftime('%m/%d/%Y %H:00')} (t+{int(times[i])} HR)\nModel Initialization: {valid_time.strftime('%m/%d/%Y %H:00')} UTC", 
                    fontsize=7, 
                    fontweight='bold',
                    bbox=dict(boxstyle='round', 
                                facecolor='bisque'),
                    loc='right')
    
    # Adding my signature on the plot
    ax.text(0, 
            -0.001, 
            f"Plot Created by Eric J. Drewitz at {now.strftime('%m/%d %H:%M')} UTC - Powered by WxData", 
            transform=ax.transAxes, 
            fontsize=6, 
            fontweight='bold', 
            bbox=dict(boxstyle='round', 
                    facecolor='bisque'),
            zorder=15)
    
    # Filename
    if int(times[i]) < 10:
        filename = f"ecmwf_ifs_ens_mean_gph_200_{valid_time.strftime('%m%d%Y%H')}_f00{int(times[i])}.png"
    elif int(times[i]) >= 10 and int(times[i]) < 100:
        filename = f"ecmwf_ifs_ens_mean_gph_200_{valid_time.strftime('%m%d%Y%H')}_f0{int(times[i])}.png"
    else:
        filename = f"ecmwf_ifs_ens_mean_gph_200_{valid_time.strftime('%m%d%Y%H')}_f{int(times[i])}.png"
    
    # Saves our frame to our graphics directory
    fig.savefig(f"{target_folder_na}/{filename}", bbox_inches='tight')
    
    plt.close(fig)
    
commit_and_push(target_folder_na, "ECMWF IFS 200mb Geopotential Height North America Updated")
    
print(f"ECMWF IFS 0.25x0.25 Degree 200mb Geopotential Height North America Saved To: f:{target_folder_na}")

#### 200 MB ####
# Clears out old image files if they exist
try:
    for file in os.listdir(f"{target_folder_conus}"):
        os.remove(f"{target_folder_conus}/{file}")
except Exception as e:
    pass

# Create our figure
for i in range(0, len(ds['step']), 1):
    fig = plt.figure(figsize=(12,12))
    
    # Create our subplot with a PlateCarree (lat/lon) projection
    ax = fig.add_subplot(1,1,1, projection=ccrs.PlateCarree())
    
    # Set our boundaries in a latlon format of [western_bound, eastern_bound, southern_bound, northern_bound] followed by our PlateCarree projection
    ax.set_extent([-130, -65, 20, 50], ccrs.PlateCarree())
    
    # Add our features to the map 
    # Add our coastlines
    ax.add_feature(cfeature.COASTLINE.with_scale('50m'), 
                   linewidth=0.75, 
                   zorder=3)
    
    # Add Borders
    ax.add_feature(
        cfeature.BORDERS.with_scale('50m'),
        edgecolor='black',
        facecolor='none',
        linewidth=0.75,
        zorder=10
    )
    
    ax.add_feature(
        cfeature.STATES.with_scale('50m'),
        edgecolor='black',
        facecolor='none',
        linewidth=0.75,
        zorder=10
    )
    
    # Add the oceans, land, states, lakes and Canadian provinces and color them light cyan
    ax.add_feature(cfeature.OCEAN, 
                   color='lightcyan', 
                   zorder=1)
    
    ax.add_feature(cfeature.LAKES, 
                   color='lightcyan', 
                   zorder=1)
    
    ax.add_feature(cfeature.LAND, 
                   color='navajowhite', 
                   zorder=1)
    
    # 200mb Geopotential Height Contours
    c = ax.contour(ds['longitude'], 
                   ds['latitude'], 
                   (ds['geopotential_height'][i, :, :])/10, 
                   levels=np.arange(1080, 1264, 4), 
                   transform=ccrs.PlateCarree(), 
                   colors='black', 
                   linewidths=0.75)
    
    # Contour labels
    ax.clabel(c, fontsize=6, inline=True)
    
    # 200mb Geopotential Height Filled Contours
    cs = ax.contourf(ds['longitude'], 
                   ds['latitude'], 
                   (ds['geopotential_height'][i, :, :])/10, 
                   levels=np.arange(1080, 1264, 4), 
                   transform=ccrs.PlateCarree(),
                   alpha=0.25,
                   cmap='jet',
                   extend='both')
    
    # Create our colorbar for our filled contours
    fig.colorbar(cs, 
                 shrink=0.45, 
                 pad=0.01,
                 ticks=np.arange(1080, 1270, 10))
    

    # Plot title
    plt.title(f"ECMWF IFS 0.25x0.25 DEGREE ENSEMBLE MEAN 200 MB GEOPOTENTIAL HEIGHT", 
                   fontsize=8, 
                   fontweight='bold',
                   bbox=dict(boxstyle='round', 
                                facecolor='bisque'),
                   loc='left')
    
    # Extract our valid time as a datetime object
    valid_time = pd.to_datetime(ds['valid_time'].values)
    
    # Gets our new forecast hour (eventhough we are plotting the initial frame)
    times = ds['step'].values
    forecast_time = valid_time + timedelta(hours=int(times[i]))
    
    # Secondary title for our model runtime
    plt.title(f"Forecast Valid: {forecast_time.strftime('%m/%d/%Y %H:00')} (t+{int(times[i])} HR)\nModel Initialization: {valid_time.strftime('%m/%d/%Y %H:00')} UTC", 
                    fontsize=7, 
                    fontweight='bold',
                    bbox=dict(boxstyle='round', 
                                facecolor='bisque'),
                    loc='right')
    
    # Adding my signature on the plot
    ax.text(0, 
            -0.001, 
            f"Plot Created by Eric J. Drewitz at {now.strftime('%m/%d %H:%M')} UTC - Powered by WxData", 
            transform=ax.transAxes, 
            fontsize=6, 
            fontweight='bold', 
            bbox=dict(boxstyle='round', 
                    facecolor='bisque'),
            zorder=15)
    
    # Filename
    if int(times[i]) < 10:
        filename = f"ecmwf_ifs_ens_mean_gph_200_{valid_time.strftime('%m%d%Y%H')}_f00{int(times[i])}.png"
    elif int(times[i]) >= 10 and int(times[i]) < 100:
        filename = f"ecmwf_ifs_ens_mean_gph_200_{valid_time.strftime('%m%d%Y%H')}_f0{int(times[i])}.png"
    else:
        filename = f"ecmwf_ifs_ens_mean_gph_200_{valid_time.strftime('%m%d%Y%H')}_f{int(times[i])}.png"
    
    # Saves our frame to our graphics directory
    fig.savefig(f"{target_folder_conus}/{filename}", bbox_inches='tight')
    
    plt.close(fig)
    
commit_and_push(target_folder_conus, "ECMWF IFS Ensemble Mean 200mb Geopotential Height CONUS Updated")
    
print(f"ECMWF IFS 0.25x0.25 Degree Ensemble Mean 200mb Geopotential Height CONUS Saved To: f:{target_folder_conus}")

#### EUROPE ####
# Clears out old image files if they exist
try:
    for file in os.listdir(f"{target_folder_eu}"):
        os.remove(f"{target_folder_eu}/{file}")
except Exception as e:
    pass

# Create our figure
for i in range(0, len(ds['step']), 1):
    fig = plt.figure(figsize=(12,12))
    
    # Create our subplot with a PlateCarree (lat/lon) projection
    ax = fig.add_subplot(1,1,1, projection=ccrs.PlateCarree())
    
    # Set our boundaries in a latlon format of [western_bound, eastern_bound, southern_bound, northern_bound] followed by our PlateCarree projection
    ax.set_extent([-20, 50, 30, 75], ccrs.PlateCarree())
    
    # Add our features to the map 
    # Add our coastlines
    ax.add_feature(cfeature.COASTLINE.with_scale('50m'), 
                   linewidth=0.75, 
                   zorder=3)
    
    # Add Borders
    ax.add_feature(
        cfeature.BORDERS.with_scale('50m'),
        edgecolor='black',
        facecolor='none',
        linewidth=0.75,
        zorder=10
    )
    
    # Add the oceans, land, states, lakes and Canadian provinces and color them light cyan
    ax.add_feature(cfeature.OCEAN, 
                   color='lightcyan', 
                   zorder=1)
    
    ax.add_feature(cfeature.LAKES, 
                   color='lightcyan', 
                   zorder=1)
    
    ax.add_feature(cfeature.LAND, 
                   color='navajowhite', 
                   zorder=1)
    
    # 200mb Geopotential Height Contours
    c = ax.contour(ds['longitude'], 
                   ds['latitude'], 
                   (ds['geopotential_height'][i, :, :])/10, 
                   levels=np.arange(1080, 1264, 4), 
                   transform=ccrs.PlateCarree(), 
                   colors='black', 
                   linewidths=0.75)
    
    # Contour labels
    ax.clabel(c, fontsize=6, inline=True)
    
    # 200mb Geopotential Height Filled Contours
    cs = ax.contourf(ds['longitude'], 
                   ds['latitude'], 
                   (ds['geopotential_height'][i, :, :])/10, 
                   levels=np.arange(1080, 1264, 4), 
                   transform=ccrs.PlateCarree(),
                   alpha=0.25,
                   cmap='jet',
                   extend='both')
    
    # Create our colorbar for our filled contours
    fig.colorbar(cs, 
                 shrink=0.45, 
                 pad=0.01,
                 ticks=np.arange(1080, 1270, 10))
    

    # Plot title
    plt.title(f"ECMWF IFS 0.25x0.25 DEGREE ENSEMBLE MEAN 200 MB GEOPOTENTIAL HEIGHT", 
                   fontsize=10, 
                   fontweight='bold',
                   bbox=dict(boxstyle='round', 
                                facecolor='bisque'),
                   loc='left')
    
    # Extract our valid time as a datetime object
    valid_time = pd.to_datetime(ds['valid_time'].values)
    
    # Gets our new forecast hour (eventhough we are plotting the initial frame)
    times = ds['step'].values
    forecast_time = valid_time + timedelta(hours=int(times[i]))
    
    # Secondary title for our model runtime
    plt.title(f"Forecast Valid: {forecast_time.strftime('%m/%d/%Y %H:00')} (t+{int(times[i])} HR)\nModel Initialization: {valid_time.strftime('%m/%d/%Y %H:00')} UTC", 
                    fontsize=7, 
                    fontweight='bold',
                    bbox=dict(boxstyle='round', 
                                facecolor='bisque'),
                    loc='right')
    
    # Adding my signature on the plot
    ax.text(0, 
            -0.001, 
            f"Plot Created by Eric J. Drewitz at {now.strftime('%m/%d %H:%M')} UTC - Powered by WxData", 
            transform=ax.transAxes, 
            fontsize=6, 
            fontweight='bold', 
            bbox=dict(boxstyle='round', 
                    facecolor='bisque'),
            zorder=15)
    
    # Filename
    if int(times[i]) < 10:
        filename = f"ecmwf_ifs_ens_mean_gph_200_{valid_time.strftime('%m%d%Y%H')}_f00{int(times[i])}.png"
    elif int(times[i]) >= 10 and int(times[i]) < 100:
        filename = f"ecmwf_ifs_ens_mean_gph_200_{valid_time.strftime('%m%d%Y%H')}_f0{int(times[i])}.png"
    else:
        filename = f"ecmwf_ifs_ens_mean_gph_200_{valid_time.strftime('%m%d%Y%H')}_f{int(times[i])}.png"
    
    # Saves our frame to our graphics directory
    fig.savefig(f"{target_folder_eu}/{filename}", bbox_inches='tight')
    
    plt.close(fig)
    
commit_and_push(target_folder_eu, "ECMWF IFS Ensemble Mean 200mb Geopotential Height Europe Updated")
    
print(f"ECMWF IFS 0.25x0.25 Degree Ensemble Mean 200mb Geopotential Height Europe Saved To: f:{target_folder_eu}")