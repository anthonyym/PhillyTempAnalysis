"""Read in CSV file noaa_philly_1940-07-01_to_2026-07-01_4348082.csv with pandas
Sample:
"STATION","NAME","DATE","ACMH","ACSH","AWND","FMTM","FRGT","PGTM","PRCP","PSUN","SNOW","SNWD","TAVG","TMAX","TMIN","TOBS","TSUN","WDF1","WDF2","WDF5","WDFG","WDFM","WESD","WSF1","WSF2","WSF5","WSFG","WSFM","WT01","WT02","WT03","WT04","WT05","WT06","WT07","WT08","WT09","WT10","WT11","WT13","WT14","WT15","WT16","WT17","WT18","WT19","WT21","WT22","WV03"
"USW00013739","PHILADELPHIA INTERNATIONAL AIRPORT, PA US","1940-07-01",,,,,,,"0.00",,"0.0","0.0",,"76","56",,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,
"""

import numpy as np
import pandas as pd
import plotly.express as px

df = pd.read_csv("noaa_philly_1940-07-01_to_2026-07-01_4348082.csv")


####################################################################################################################
# make new column for year
df['YEAR'] = pd.to_datetime(df['DATE']).dt.year

# get the annual average TMAX temperature
# since data starts at July 1940 and ends July 2026, disregard incomplete years
df = df[(df['YEAR'] > 1940) & (df['YEAR'] < 2026)]
df_annual_avg = df.groupby('YEAR')['TMAX'].mean().reset_index()
fig = px.line(df_annual_avg, x='YEAR', y='TMAX', title='Annual Average Maximum Temperature')

# add a linear trendline based on the annual averages
coefficients = np.polyfit(df_annual_avg['YEAR'], df_annual_avg['TMAX'], 1)
trendline_y = np.polyval(coefficients, df_annual_avg['YEAR'])
fig.add_scatter(x=df_annual_avg['YEAR'], y=trendline_y, mode='lines', name='Trendline')
# add equation annotation for the trendline
m, b = coefficients
eq_text = f"y = {m:.3f}x + {b:.3f}"
# place the annotation near the last point of the trendline
last_x = int(df_annual_avg['YEAR'].iloc[-1])
last_y = float(trendline_y[-1])
fig.add_annotation(x=last_x, y=last_y, text=eq_text, showarrow=False,
                   xanchor='right', yanchor='bottom', bgcolor='rgba(255,255,255,0.7)')

fig.show()

####################################################################################################################

def find_heat_waves(df, threshold, temp_col, min_days):
    """Return a list of consecutive heat-wave segments for rows where temp_col >= threshold.
    min_days: The minimum number of consecutive days required to form a heat wave.
    """
    heat_waves = []
    current_heat_wave = []
    prev_temp = None

    for _, row in df.iterrows():
        temp = row[temp_col]
        if temp >= threshold:
            if prev_temp is None or prev_temp < threshold:
                if len(current_heat_wave) >= min_days:
                    heat_waves.append(current_heat_wave)
                current_heat_wave = [row]
            else:
                current_heat_wave.append(row)
        else:
            if len(current_heat_wave) >= min_days:
                heat_waves.append(current_heat_wave)
                current_heat_wave = []

        prev_temp = temp

    if len(current_heat_wave) >= min_days:
        heat_waves.append(current_heat_wave)

    return heat_waves


def print_heat_waves(heat_waves, temp_col='TMAX'):
    print(F"Heat Waves where TMAX >= {THRESHOLD}°F:")
    count = 1
    for heat_wave in heat_waves:
        print(f"Heat Wave {count}:")
        for row in heat_wave:
            print(f"  {row['DATE']}: {row[temp_col]}")
        count += 1


THRESHOLD = 100
TEMP_COL = 'TMAX'
MIN_DAYS = 3
heat_waves = find_heat_waves(df, threshold=THRESHOLD, temp_col=TEMP_COL, min_days=MIN_DAYS)
print_heat_waves(heat_waves, temp_col=TEMP_COL)
