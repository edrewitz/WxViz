#!/usr/bin/env python3

# This script plots ECMWF IFS 850 MB Temperature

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
import metpy.calc as mpcalc
import gc
import shutil

from matplotlib.colors import LinearSegmentedColormap
from datetime import(
    datetime, 
    timedelta, 
    UTC
)
from pathlib import Path
from wxdata import ecmwf_ifs

mpl.rcParams['font.weight'] = 'bold'
plt.rcParams['figure.dpi'] = 200
plt.rcParams['savefig.dpi'] = 200

# Get the absolute directory where this python script is located in the WxViz GitHub Repository
repo_root = Path(os.environ.get("GITHUB_WORKSPACE") or Path(__file__).resolve().parents[1])

### CREATE CUSTOM COLORMAP ###

colors = ['indigo',
          'darkblue',
          'dodgerblue',
          'cyan',
          'green',
          'yellowgreen',
          'darkgoldenrod',
          'darkorange',
          'orangered',
          'crimson',
          'darkred',
          'violet']

cmap = LinearSegmentedColormap.from_list("temperature", colors)

################################################
#### DOWNLOAD ECMWF IFS 850 MB TEMPERATURE #####
################################################

### SOURCE: ECMWF Open-Data ###

# Ingest our data (Default Settings in WxData ECMWF IFS Client)
# Western Bound = -180 (180°W)
# Eastern Bound = 180 (180°E)
# Southern Bound = -90 (90°S)
# Northern Bound = 90 (90°N)


ds = ecmwf_ifs(variables=['temperature'],
                        levels=[850],
                        source='ecmwf',
                        clear_data=True,
                        custom_directory=f"{repo_root}/ECMWF_IFS/T_850")


runtime = pd.to_datetime(ds['valid_time'].values)

### IMAGE PATHS ###

target_folder_global = os.path.join(repo_root, f"Graphics/ECMWF IFS/Temperature/850/Global/{runtime.strftime('%m %d %Y')}/{runtime.strftime('%H')}")
target_folder_na = os.path.join(repo_root, f"Graphics/ECMWF IFS/Temperature/850/North America/{runtime.strftime('%m %d %Y')}/{runtime.strftime('%H')}")
target_folder_conus = os.path.join(repo_root, f"Graphics/ECMWF IFS/Temperature/850/CONUS/{runtime.strftime('%m %d %Y')}/{runtime.strftime('%H')}")
target_folder_eu = os.path.join(repo_root, f"Graphics/ECMWF IFS/Temperature/850/Europe/{runtime.strftime('%m %d %Y')}/{runtime.strftime('%H')}")
target_folder_sa = os.path.join(repo_root, f"Graphics/ECMWF IFS/Temperature/850/South America/{runtime.strftime('%m %d %Y')}/{runtime.strftime('%H')}")
target_folder_af = os.path.join(repo_root, f"Graphics/ECMWF IFS/Temperature/850/Africa/{runtime.strftime('%m %d %Y')}/{runtime.strftime('%H')}")
target_folder_me = os.path.join(repo_root, f"Graphics/ECMWF IFS/Temperature/850/Middle East/{runtime.strftime('%m %d %Y')}/{runtime.strftime('%H')}")
target_folder_as = os.path.join(repo_root, f"Graphics/ECMWF IFS/Temperature/850/Asia/{runtime.strftime('%m %d %Y')}/{runtime.strftime('%H')}")
target_folder_ausnz = os.path.join(repo_root, f"Graphics/ECMWF IFS/Temperature/850/Australia New Zealand/{runtime.strftime('%m %d %Y')}/{runtime.strftime('%H')}")


# Extract the current time in UTC
now = datetime.now(UTC)

# Create our graphics directories
os.makedirs(target_folder_global, exist_ok=True)
os.makedirs(target_folder_na, exist_ok=True)
os.makedirs(target_folder_conus, exist_ok=True)
os.makedirs(target_folder_eu, exist_ok=True)
os.makedirs(target_folder_sa, exist_ok=True)
os.makedirs(target_folder_af, exist_ok=True)
os.makedirs(target_folder_me, exist_ok=True)
os.makedirs(target_folder_as, exist_ok=True)
os.makedirs(target_folder_ausnz, exist_ok=True)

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
    
    # 850mb Temperature Contours
    c = ax.contour(ds['longitude'], 
                   ds['latitude'], 
                   mpcalc.smooth_gaussian(ds['air_temperature'][i, :, :], 8),
                   levels=np.arange(-20, 25, 5), 
                   transform=ccrs.PlateCarree(), 
                   colors='black', 
                   linewidths=0.75)
    
    # Contour labels
    ax.clabel(c, fontsize=6, inline=True)
    
    # 850mb Temperature Filled Contours
    cs = ax.contourf(ds['longitude'], 
                   ds['latitude'], 
                   ds['air_temperature'][i, :, :], 
                   levels=np.arange(-20, 21, 1), 
                   transform=ccrs.PlateCarree(),
                   alpha=0.25,
                   cmap=cmap,
                   extend='both')
    
    # Create our colorbar for our filled contours
    fig.colorbar(cs, 
                 shrink=0.4, 
                 pad=0.01,
                 ticks=np.arange(-20, 25, 5))
    

    # Plot title
    plt.title(f"ECMWF IFS 0.25x0.25 DEGREE 850 MB TEMPERATURE [°C]", 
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
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f00{int(times[i])}.png"
    elif int(times[i]) >= 10 and int(times[i]) < 100:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f0{int(times[i])}.png"
    else:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f{int(times[i])}.png"
    
    # Saves our frame to our graphics directory
    fig.savefig(f"{target_folder_global}/{filename}", bbox_inches='tight')
    
    fig.clf()
    plt.close('all')
    gc.collect()
        
print(f"ECMWF IFS 0.25x0.25 Degree 850mb Temperature Global Saved To: f:{target_folder_global}")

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
    
    # 850mb Temperature Contours
    c = ax.contour(ds['longitude'], 
                   ds['latitude'], 
                   mpcalc.smooth_gaussian(ds['air_temperature'][i, :, :], 8),
                   levels=np.arange(-20, 25, 5), 
                   transform=ccrs.PlateCarree(), 
                   colors='black', 
                   linewidths=0.75)
    
    # Contour labels
    ax.clabel(c, fontsize=6, inline=True)
    
    # 850mb Temperature Filled Contours
    cs = ax.contourf(ds['longitude'], 
                   ds['latitude'], 
                   ds['air_temperature'][i, :, :], 
                   levels=np.arange(-20, 21, 1), 
                   transform=ccrs.PlateCarree(),
                   alpha=0.25,
                   cmap=cmap,
                   extend='both')
    
    # Create our colorbar for our filled contours
    fig.colorbar(cs, 
                 shrink=0.4, 
                 pad=0.01,
                 ticks=np.arange(-20, 25, 5))
    

    # Plot title
    plt.title(f"ECMWF IFS 0.25x0.25 DEGREE 850 MB TEMPERATURE [°C]", 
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
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f00{int(times[i])}.png"
    elif int(times[i]) >= 10 and int(times[i]) < 100:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f0{int(times[i])}.png"
    else:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f{int(times[i])}.png"
    
    # Saves our frame to our graphics directory
    fig.savefig(f"{target_folder_na}/{filename}", bbox_inches='tight')
    
    fig.clf()
    plt.close('all')
    gc.collect()
        
print(f"ECMWF IFS 0.25x0.25 Degree 850mb Temperature North America Saved To: f:{target_folder_na}")

#### CONUS ####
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
    
    # 850mb Temperature Contours
    c = ax.contour(ds['longitude'], 
                   ds['latitude'], 
                   mpcalc.smooth_gaussian(ds['air_temperature'][i, :, :], 8),
                   levels=np.arange(-20, 25, 5), 
                   transform=ccrs.PlateCarree(), 
                   colors='black', 
                   linewidths=0.75)
    
    # Contour labels
    ax.clabel(c, fontsize=6, inline=True)
    
    # 850mb Temperature Filled Contours
    cs = ax.contourf(ds['longitude'], 
                   ds['latitude'], 
                   ds['air_temperature'][i, :, :], 
                   levels=np.arange(-20, 21, 1), 
                   transform=ccrs.PlateCarree(),
                   alpha=0.25,
                   cmap=cmap,
                   extend='both')
    
    # Create our colorbar for our filled contours
    fig.colorbar(cs, 
                 shrink=0.4, 
                 pad=0.01,
                 ticks=np.arange(-20, 25, 5))
    

    # Plot title
    plt.title(f"ECMWF IFS 0.25x0.25 DEGREE 850 MB TEMPERATURE [°C]", 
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
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f00{int(times[i])}.png"
    elif int(times[i]) >= 10 and int(times[i]) < 100:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f0{int(times[i])}.png"
    else:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f{int(times[i])}.png"
    
    # Saves our frame to our graphics directory
    fig.savefig(f"{target_folder_conus}/{filename}", bbox_inches='tight')
    
    fig.clf()
    plt.close('all')
    gc.collect()
        
print(f"ECMWF IFS 0.25x0.25 Degree 850mb Temperature CONUS Saved To: f:{target_folder_conus}")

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
    
    # 850mb Temperature Contours
    c = ax.contour(ds['longitude'], 
                   ds['latitude'], 
                   mpcalc.smooth_gaussian(ds['air_temperature'][i, :, :], 8),
                   levels=np.arange(-20, 25, 5), 
                   transform=ccrs.PlateCarree(), 
                   colors='black', 
                   linewidths=0.75)
    
    # Contour labels
    ax.clabel(c, fontsize=6, inline=True)
    
    # 850mb Temperature Filled Contours
    cs = ax.contourf(ds['longitude'], 
                   ds['latitude'], 
                   ds['air_temperature'][i, :, :], 
                   levels=np.arange(-20, 21, 1), 
                   transform=ccrs.PlateCarree(),
                   alpha=0.25,
                   cmap=cmap,
                   extend='both')
    
    # Create our colorbar for our filled contours
    fig.colorbar(cs, 
                 shrink=0.55, 
                 pad=0.01,
                 ticks=np.arange(-20, 25, 5))
    

    # Plot title
    plt.title(f"ECMWF IFS 0.25x0.25 DEGREE 850 MB TEMPERATURE [°C]", 
                   fontsize=6, 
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
                    fontsize=6, 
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
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f00{int(times[i])}.png"
    elif int(times[i]) >= 10 and int(times[i]) < 100:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f0{int(times[i])}.png"
    else:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f{int(times[i])}.png"
    
    # Saves our frame to our graphics directory
    fig.savefig(f"{target_folder_eu}/{filename}", bbox_inches='tight')
    
    fig.clf()
    plt.close('all')
    gc.collect()
        
print(f"ECMWF IFS 0.25x0.25 Degree 850mb Temperature Europe Saved To: f:{target_folder_eu}")

#### SOUTH AMERICA ####
# Clears out old image files if they exist
try:
    for file in os.listdir(f"{target_folder_sa}"):
        os.remove(f"{target_folder_sa}/{file}")
except Exception as e:
    pass

# Create our figure
for i in range(0, len(ds['step']), 1):
    fig = plt.figure(figsize=(12,12))
    
    # Create our subplot with a PlateCarree (lat/lon) projection
    ax = fig.add_subplot(1,1,1, projection=ccrs.PlateCarree())
    
    # Set our boundaries in a latlon format of [western_bound, eastern_bound, southern_bound, northern_bound] followed by our PlateCarree projection
    ax.set_extent([-88, -30, -67, 15], ccrs.PlateCarree())
    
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
    
    # 850mb Temperature Contours
    c = ax.contour(ds['longitude'], 
                   ds['latitude'], 
                   mpcalc.smooth_gaussian(ds['air_temperature'][i, :, :], 8),
                   levels=np.arange(-20, 25, 5), 
                   transform=ccrs.PlateCarree(), 
                   colors='black', 
                   linewidths=0.75)
    
    # Contour labels
    ax.clabel(c, fontsize=6, inline=True)
    
    # 850mb Temperature Filled Contours
    cs = ax.contourf(ds['longitude'], 
                   ds['latitude'], 
                   ds['air_temperature'][i, :, :], 
                   levels=np.arange(-20, 21, 1), 
                   transform=ccrs.PlateCarree(),
                   alpha=0.25,
                   cmap=cmap,
                   extend='both')
    
    # Create our colorbar for our filled contours
    fig.colorbar(cs, 
                 shrink=1, 
                 pad=0.01,
                 ticks=np.arange(-20, 25, 5))
    

    # Plot title
    plt.title(f"ECMWF IFS 0.25x0.25 DEGREE 850 MB TEMPERATURE [°C]", 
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
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f00{int(times[i])}.png"
    elif int(times[i]) >= 10 and int(times[i]) < 100:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f0{int(times[i])}.png"
    else:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f{int(times[i])}.png"
    
    # Saves our frame to our graphics directory
    fig.savefig(f"{target_folder_sa}/{filename}", bbox_inches='tight')
    
    fig.clf()
    plt.close('all')
    gc.collect()
        
print(f"ECMWF IFS 0.25x0.25 Degree 850mb Temperature South America Saved To: f:{target_folder_sa}")

#### AFRICA ####
# Clears out old image files if they exist
try:
    for file in os.listdir(f"{target_folder_af}"):
        os.remove(f"{target_folder_af}/{file}")
except Exception as e:
    pass

# Create our figure
for i in range(0, len(ds['step']), 1):
    fig = plt.figure(figsize=(12,12))
    
    # Create our subplot with a PlateCarree (lat/lon) projection
    ax = fig.add_subplot(1,1,1, projection=ccrs.PlateCarree())
    
    # Set our boundaries in a latlon format of [western_bound, eastern_bound, southern_bound, northern_bound] followed by our PlateCarree projection
    ax.set_extent([-20, 57, -37, 40], ccrs.PlateCarree())
    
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
    
    # 850mb Temperature Contours
    c = ax.contour(ds['longitude'], 
                   ds['latitude'], 
                   mpcalc.smooth_gaussian(ds['air_temperature'][i, :, :], 8),
                   levels=np.arange(-20, 25, 5), 
                   transform=ccrs.PlateCarree(), 
                   colors='black', 
                   linewidths=0.75)
    
    # Contour labels
    ax.clabel(c, fontsize=6, inline=True)
    
    # 850mb Temperature Filled Contours
    cs = ax.contourf(ds['longitude'], 
                   ds['latitude'], 
                   ds['air_temperature'][i, :, :], 
                   levels=np.arange(-20, 21, 1), 
                   transform=ccrs.PlateCarree(),
                   alpha=0.25,
                   cmap=cmap,
                   extend='both')
    
    # Create our colorbar for our filled contours
    fig.colorbar(cs, 
                 shrink=0.9, 
                 pad=0.01,
                 ticks=np.arange(-20, 25, 5))
    

    # Plot title
    plt.title(f"ECMWF IFS 0.25x0.25 DEGREE 850 MB TEMPERATURE [°C]", 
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
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f00{int(times[i])}.png"
    elif int(times[i]) >= 10 and int(times[i]) < 100:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f0{int(times[i])}.png"
    else:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f{int(times[i])}.png"
    
    # Saves our frame to our graphics directory
    fig.savefig(f"{target_folder_af}/{filename}", bbox_inches='tight')
    
    fig.clf()
    plt.close('all')
    gc.collect()
        
print(f"ECMWF IFS 0.25x0.25 Degree 850mb Temperature Africa Saved To: f:{target_folder_af}")

#### MIDDLE EAST ####
# Clears out old image files if they exist
try:
    for file in os.listdir(f"{target_folder_me}"):
        os.remove(f"{target_folder_me}/{file}")
except Exception as e:
    pass

# Create our figure
for i in range(0, len(ds['step']), 1):
    fig = plt.figure(figsize=(12,12))
    
    # Create our subplot with a PlateCarree (lat/lon) projection
    ax = fig.add_subplot(1,1,1, projection=ccrs.PlateCarree())
    
    # Set our boundaries in a latlon format of [western_bound, eastern_bound, southern_bound, northern_bound] followed by our PlateCarree projection
    ax.set_extent([25, 80, 10, 45], ccrs.PlateCarree())
    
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
    
    # 850mb Temperature Contours
    c = ax.contour(ds['longitude'], 
                   ds['latitude'], 
                   mpcalc.smooth_gaussian(ds['air_temperature'][i, :, :], 8),
                   levels=np.arange(-20, 25, 5), 
                   transform=ccrs.PlateCarree(), 
                   colors='black', 
                   linewidths=0.75)
    
    # Contour labels
    ax.clabel(c, fontsize=6, inline=True)
    
    # 850mb Temperature Filled Contours
    cs = ax.contourf(ds['longitude'], 
                   ds['latitude'], 
                   ds['air_temperature'][i, :, :], 
                   levels=np.arange(-20, 21, 1), 
                   transform=ccrs.PlateCarree(),
                   alpha=0.25,
                   cmap=cmap,
                   extend='both')
    
    # Create our colorbar for our filled contours
    fig.colorbar(cs, 
                 shrink=0.55, 
                 pad=0.01,
                 ticks=np.arange(-20, 25, 5))
    

    # Plot title
    plt.title(f"ECMWF IFS 0.25x0.25 DEGREE 850 MB TEMPERATURE [°C]", 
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
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f00{int(times[i])}.png"
    elif int(times[i]) >= 10 and int(times[i]) < 100:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f0{int(times[i])}.png"
    else:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f{int(times[i])}.png"
    
    # Saves our frame to our graphics directory
    fig.savefig(f"{target_folder_me}/{filename}", bbox_inches='tight')
    
    fig.clf()
    plt.close('all')
    gc.collect()
        
print(f"ECMWF IFS 0.25x0.25 Degree 850mb Temperature Middle East Saved To: f:{target_folder_me}")

#### ASIA ####
# Clears out old image files if they exist
try:
    for file in os.listdir(f"{target_folder_as}"):
        os.remove(f"{target_folder_as}/{file}")
except Exception as e:
    pass

# Create our figure
for i in range(0, len(ds['step']), 1):
    fig = plt.figure(figsize=(12,12))
    
    # Create our subplot with a PlateCarree (lat/lon) projection
    ax = fig.add_subplot(1,1,1, projection=ccrs.PlateCarree())
    
    # Set our boundaries in a latlon format of [western_bound, eastern_bound, southern_bound, northern_bound] followed by our PlateCarree projection
    ax.set_extent([53, 180, -10, 85], ccrs.PlateCarree())
    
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
    
    # 850mb Temperature Contours
    c = ax.contour(ds['longitude'], 
                   ds['latitude'], 
                   mpcalc.smooth_gaussian(ds['air_temperature'][i, :, :], 8),
                   levels=np.arange(-20, 25, 5), 
                   transform=ccrs.PlateCarree(), 
                   colors='black', 
                   linewidths=0.75)
    
    # Contour labels
    ax.clabel(c, fontsize=6, inline=True)
    
    # 850mb Temperature Filled Contours
    cs = ax.contourf(ds['longitude'], 
                   ds['latitude'], 
                   ds['air_temperature'][i, :, :], 
                   levels=np.arange(-20, 21, 1), 
                   transform=ccrs.PlateCarree(),
                   alpha=0.25,
                   cmap=cmap,
                   extend='both')
    
    # Create our colorbar for our filled contours
    fig.colorbar(cs, 
                 shrink=0.6, 
                 pad=0.01,
                 ticks=np.arange(-20, 25, 5))
    

    # Plot title
    plt.title(f"ECMWF IFS 0.25x0.25 DEGREE 850 MB TEMPERATURE [°C]", 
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
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f00{int(times[i])}.png"
    elif int(times[i]) >= 10 and int(times[i]) < 100:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f0{int(times[i])}.png"
    else:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f{int(times[i])}.png"
    
    # Saves our frame to our graphics directory
    fig.savefig(f"{target_folder_as}/{filename}", bbox_inches='tight')
    
    fig.clf()
    plt.close('all')
    gc.collect()
        
print(f"ECMWF IFS 0.25x0.25 Degree 850mb Temperature Asia Saved To: f:{target_folder_as}")

#### AUSTRALIA NEW ZEALAND ####
# Clears out old image files if they exist
try:
    for file in os.listdir(f"{target_folder_ausnz}"):
        os.remove(f"{target_folder_ausnz}/{file}")
except Exception as e:
    pass

# Create our figure
for i in range(0, len(ds['step']), 1):
    fig = plt.figure(figsize=(12,12))
    
    # Create our subplot with a PlateCarree (lat/lon) projection
    ax = fig.add_subplot(1,1,1, projection=ccrs.PlateCarree())
    
    # Set our boundaries in a latlon format of [western_bound, eastern_bound, southern_bound, northern_bound] followed by our PlateCarree projection
    ax.set_extent([110, 180, -50, -10], ccrs.PlateCarree())
    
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
    
    # 850mb Temperature Contours
    c = ax.contour(ds['longitude'], 
                   ds['latitude'], 
                   mpcalc.smooth_gaussian(ds['air_temperature'][i, :, :], 8),
                   levels=np.arange(-20, 25, 5), 
                   transform=ccrs.PlateCarree(), 
                   colors='black', 
                   linewidths=0.75)
    
    # Contour labels
    ax.clabel(c, fontsize=6, inline=True)
    
    # 850mb Temperature Filled Contours
    cs = ax.contourf(ds['longitude'], 
                   ds['latitude'], 
                   ds['air_temperature'][i, :, :], 
                   levels=np.arange(-20, 21, 1), 
                   transform=ccrs.PlateCarree(),
                   alpha=0.25,
                   cmap=cmap,
                   extend='both')
    
    # Create our colorbar for our filled contours
    fig.colorbar(cs, 
                 shrink=0.45, 
                 pad=0.01,
                 ticks=np.arange(-20, 25, 5))
    

    # Plot title
    plt.title(f"ECMWF IFS 0.25x0.25 DEGREE 850 MB TEMPERATURE [°C]", 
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
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f00{int(times[i])}.png"
    elif int(times[i]) >= 10 and int(times[i]) < 100:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f0{int(times[i])}.png"
    else:
        filename = f"ecmwf_ifs_temp_850_{valid_time.strftime('%m%d%Y%H')}_f{int(times[i])}.png"
    
    # Saves our frame to our graphics directory
    fig.savefig(f"{target_folder_ausnz}/{filename}", bbox_inches='tight')
    
    fig.clf()
    plt.close('all')
    gc.collect()
        
print(f"ECMWF IFS 0.25x0.25 Degree 850mb Temperature Australia New Zealand Saved To: f:{target_folder_ausnz}")

### DELETES MODEL RUNS THAT ARE OVER 24 HOURS OLD ###

cutoff = runtime - timedelta(hours=24)

base_paths = [Path(f"Graphics/ECMWF IFS/Temperature/850/Global/"),
              Path(f"Graphics/ECMWF IFS/Temperature/850/North America/"),
              Path(f"Graphics/ECMWF IFS/Temperature/850/CONUS/"),
              Path(f"Graphics/ECMWF IFS/Temperature/850/Europe/"),
              Path(f"Graphics/ECMWF IFS/Temperature/850/South America/"),
              Path(f"Graphics/ECMWF IFS/Temperature/850/Africa/"),
              Path(f"Graphics/ECMWF IFS/Temperature/850/Middle East/"),
              Path(f"Graphics/ECMWF IFS/Temperature/850/Asia/"),
              Path(f"Graphics/ECMWF IFS/Temperature/850/Australia New Zealand/")]

for base_path in base_paths:
    for date_dir in base_path.iterdir():
        if not date_dir.is_dir():
            continue

        for hour_dir in date_dir.iterdir():
            if not hour_dir.is_dir():
                continue

            try:
                # Parse folder name and explicitly set it to UTC (offset-aware)
                run_time = datetime.strptime(
                    f"{date_dir.name} {hour_dir.name}", "%m %d %Y %H"
                )
            except ValueError:
                continue

            if run_time < cutoff:
                shutil.rmtree(hour_dir)
                print(f"Deleted expired run folder: {hour_dir}")

        # Remove the date folder if all run hour subfolders inside it were deleted
        if not any(date_dir.iterdir()):
            date_dir.rmdir()
