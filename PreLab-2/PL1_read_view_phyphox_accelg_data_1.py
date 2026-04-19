#-----------------------------------------------------------------
# ME 144L Example code for reading csv file from phyphox
# 1/22/25
# This program assumes sample data file "raw_data_accelg.csv" 
# is stored in the same working directory
#-----------------------------------------------------------------

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.fftpack
from scipy import signal

plt.close('all') # closes any open plots

#-----------------------------------------------------------------
# Read comma-separated values (CSV) file
#-----------------------------------------------------------------
filename  = 'raw_data_accelg.csv'
# note: edit the column names
csvdata   = pd.read_csv(filename)
print('Data read...')

#-----------------------------------------------------------------
# Index into the columns using the renamed column header names
#-----------------------------------------------------------------
Tcsv = np.array(csvdata['Time (s)'])
accx   = np.array(csvdata['accx (m/s^2)'])
accy   = np.array(csvdata['accy (m/s^2)'])
accz   = np.array(csvdata['accz (m/s^2)'])
acct   = np.array(csvdata['acct (m/s^2)'])

# Add to this ....
mean_x = np.mean(accx)
mean_y = np.mean(accy)
mean_z = np.mean(accz)
mean_t = np.mean(acct)

std_x = np.std(accx)
std_y = np.std(accy)
std_z = np.std(accz)
std_t = np.std(acct)

print('Acceleration Statistics:')
print(f'Mean accx = {mean_x:.4f} m/s^2')
print(f'Mean accy = {mean_y:.4f} m/s^2')
print(f'Mean accz = {mean_z:.4f} m/s^2')
print(f'Mean acct = {mean_t:.4f} m/s^2')
print()
print(f'Std accx  = {std_x:.4f} m/s^2')
print(f'Std accy  = {std_y:.4f} m/s^2')
print(f'Std accz  = {std_z:.4f} m/s^2')
print(f'Std acct  = {std_t:.4f} m/s^2')