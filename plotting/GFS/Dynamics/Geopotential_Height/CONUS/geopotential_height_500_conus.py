#!/usr/bin/env python3

# This script plots the GFS Geopotential Height Graphics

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
    gfs_post_processing,
    commit_and_push
)


# Get the absolute directory where this python script is located in the WxViz GitHub Repository
repo_root = Path(os.environ.get("GITHUB_WORKSPACE") or Path(__file__).resolve().parents[1])

### IMAGE PATHS ###

# Global
target_folder_500_conus = os.path.join(repo_root, "Graphics/GFS/Dynamics/Geopotential Height/500/CONUS")

# Extract the current time in UTC
now = datetime.now(UTC)

# Set all of our text to bold using matplotlib rcParams
mpl.rcParams['font.weight'] = 'bold'

# Create our graphics directories
os.makedirs(target_folder_500_conus, exist_ok=True)

# Defines our directory where the data is stored
path_to_data = f"{repo_root}/Data/GFS0P25/PRESSURE/GRIB2"

# Ingest our data
# Western Bound = -130 (130°W)
# Eastern Bound = -65 (65°W)
# Southern Bound = 20 (20°N)
# Northern Bound = 50 (50°N)

western_bound = -130
eastern_bound = -65
southern_bound = 20
northern_bound = 50

ds = gfs_post_processing.primary_gfs_post_processing(path_to_data,
                                                        western_bound,
                                                        eastern_bound,
                                                        southern_bound,
                                                        northern_bound)

# Subset the 500mb level
z500 = ds.sel(isobaricInhPa=500)


################################
### **NORTH AMERICA DOMAIN** ###
################################

#### 500 MB ####
# Clears out old image files if they exist
try:
    for file in os.listdir(f"{target_folder_500_conus}"):
        os.remove(f"{target_folder_500_conus}/{file}")
except Exception as e:
    pass

# Create our figure
for i in range(0, len(z500['step']), 1):
    fig = plt.figure(figsize=(12,12))
    
    # Create our subplot with a PlateCarree (lat/lon) projection
    ax = fig.add_subplot(1,1,1, projection=ccrs.PlateCarree())
    
    # Set our boundaries in a latlon format of [western_bound, eastern_bound, southern_bound, northern_bound] followed by our PlateCarree projection
    ax.set_extent([-130, -65, 20, 50], ccrs.PlateCarree())
    
    # Add our features to the map 
    # Add our coastlines
    ax.add_feature(cfeature.COASTLINE.with_scale('50m'), linewidth=0.75, zorder=3)
    
    # Add the oceans, land, states, lakes and Canadian provinces and color them light cyan
    ax.add_feature(cfeature.OCEAN, color='lightcyan', zorder=1)
    ax.add_feature(cfeature.LAKES, color='lightcyan', zorder=1)
    ax.add_feature(cfeature.LAND, color='navajowhite', zorder=1)
    ax.add_feature(cfeature.STATES, edgecolor='black', linewidth=0.5, zorder=5)
    province_boundaries = cfeature.NaturalEarthFeature(
        category="cultural",
        name="admin_1_states_provinces_lines",
        scale="50m",
        facecolor="none",
        edgecolor="black",
    )
    ax.add_feature(province_boundaries, linewidth=0.5, zorder=5)
    
    
    # 500mb Geopotential Height Contours
    c = ax.contour(z500['longitude'], 
                   z500['latitude'], 
                   (z500['geopotential_height'][i, :, :])/10, 
                   levels=np.arange(480, 604, 4), 
                   transform=ccrs.PlateCarree(), 
                   colors='black', 
                   linewidths=0.75)
    
    # Contour labels
    ax.clabel(c, fontsize=6, inline=True)
    
    # 500mb Geopotential Height Filled Contours
    cs = ax.contourf(z500['longitude'], 
                   z500['latitude'], 
                   (z500['geopotential_height'][i, :, :])/10, 
                   levels=np.arange(480, 604, 4), 
                   transform=ccrs.PlateCarree(),
                   alpha=0.25,
                   cmap='jet',
                   extend='both')
    
    # Create our colorbar for our filled contours
    fig.colorbar(cs, 
                 shrink=0.45, 
                 pad=0.01,
                 ticks=np.arange(480, 605, 5))
    

    # Plot title
    plt.title(f"GFS 0.25x0.25 DEGREE 500 MB GEOPOTENTIAL HEIGHT", 
                   fontsize=10, 
                   fontweight='bold',
                   bbox=dict(boxstyle='round', 
                                facecolor='bisque'),
                   loc='left')
    
    # Extract our valid time as a datetime object
    valid_time = pd.to_datetime(z500['valid_time'].values)
    
    # Gets our new forecast hour (eventhough we are plotting the initial frame)
    times = z500['step'].values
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
        filename = f"gfs_gph_500_{valid_time.strftime('%m%d%Y%H')}_f00{int(times[i])}.png"
    elif int(times[i]) >= 10 and int(times[i]) < 100:
        filename = f"gfs_gph_500_{valid_time.strftime('%m%d%Y%H')}_f0{int(times[i])}.png"
    else:
        filename = f"gfs_gph_500_{valid_time.strftime('%m%d%Y%H')}_f{int(times[i])}.png"
    
    # Saves our frame to our graphics directory
    fig.savefig(f"{target_folder_500_conus}/{filename}", bbox_inches='tight')
    
    plt.close(fig)
    
commit_and_push(target_folder_500_conus, "GFS 500mb Geopotential Height Global Updated")
    
print(f"GFS 0.25x0.25 Degree 500mb Geopotential Height CONUS Saved To: f:{target_folder_500_conus}")
