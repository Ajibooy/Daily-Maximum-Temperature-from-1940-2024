import os
import xarray as xr
import pandas as pd
import matplotlib.pyplot as plt

# --- Config ---
data_dir = 'C:/Users/Aina Ajibola/Desktop/New folder'
lat_baku = 40.4
lon_baku = 49.9

# Initialize an empty DataFrame to store all temperature data for 1940-2024
all_temperature_data = pd.DataFrame()

# --- Loop through each year from 1940 to 2024 ---
for year in range(1940, 2025):
    filepath = os.path.join(data_dir, f"warm_temp_{year}.nc")  # Ensure this matches your filename
    
    # --- Check if file exists ---
    if not os.path.exists(filepath):
        print(f"File not found for {year}: {filepath}")
        continue
    
    # --- Open dataset ---
    ds = xr.open_dataset(filepath)
    print(f"Processing data for {year}...")
    
    # --- Select nearest grid point for Baku ---
    ds_point = ds.sel(latitude=lat_baku, longitude=lon_baku, method='nearest')

    # --- Define date range for summer months (June, July, August) ---
    dates = pd.date_range(f'{year}-06-01', f'{year}-08-31', freq='D')

    # --- Filter the dataset for the selected dates ---
    ds_summer = ds_point.sel(valid_time=slice(dates[0], dates[-1]))

    # --- Get Daily Maximum Temperature for each day ---
    # Extract maximum temperature across the time dimension for each day
    daily_max_temperature = ds_summer['t2m'].resample(valid_time='1D').max()

    # --- Convert temperature from Kelvin to Celsius ---
    daily_max_temperature_celsius = daily_max_temperature - 273.15

    # --- Convert to pandas DataFrame for easy handling ---
    temperature_df = daily_max_temperature_celsius.to_dataframe().reset_index()
    temperature_df = temperature_df[['valid_time', 't2m']].rename(columns={'valid_time': 'Date', 't2m': 'Max Temperature (°C)'})

    # Add year as a new column
    temperature_df['Year'] = year

    # Append the data for this year to the master DataFrame
    all_temperature_data = pd.concat([all_temperature_data, temperature_df])

    # Close the dataset
    ds.close()

# --- Display the combined DataFrame ---
print(all_temperature_data)

# --- Plot the daily maximum temperatures for all years ---
plt.figure(figsize=(15, 8))

# Plot each year with the same blue color
plt.plot(all_temperature_data['Date'], all_temperature_data['Max Temperature (°C)'], color='blue', alpha=0.7)

# Add labels and title
plt.xlabel('Date')
plt.ylabel('Max Temperature (°C)')
plt.title(f'Daily Maximum Temperature in Baku (1940-2024)')

# Set x-axis date format and rotation
plt.xticks(rotation=45)

# Add grid
plt.grid(True)

# Add a legend with a single entry for temperature
plt.legend(['Temperature'], loc='upper left')

# Show plot with tight layout
plt.tight_layout()
plt.show()
