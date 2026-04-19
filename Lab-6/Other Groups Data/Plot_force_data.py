import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import glob

plt.close('all')

# calibration parameters
m_bungee_g = 10
cal_slope  = 0.00032369786465301934
cal_int    = -101.66357990706028

# measured stretch values (cm)
stretch_cm = np.array([0,0.5,0.9,1.1,2.7,3.7,6.6,11.2,26])
stretch_m = stretch_cm/100

# find all static data files
files = sorted(
    glob.glob('LoadCell_static_data_*.csv'),
    key=lambda x: int(x.split('_')[-1].replace('g.csv',''))
)

avg_forces = []

for filename in files:
    data = pd.read_csv(filename)
    t = np.array(data.Time)
    f = np.array(data.Force)
    
    # select time window
    T1, T2 = 0, 8
    it1 = np.nonzero(t > T1)[0][0]
    it2 = np.nonzero(t < T2)[0][-1]
    f = f[it1:it2]
    
    # convert counts → force
    f_N = ((f*cal_slope + cal_int) - m_bungee_g)/1000.*9.81
    avg_force = np.mean(f_N)
    avg_forces.append(avg_force)

avg_forces = np.array(avg_forces)

# Find indices corresponding to 0.066 m and 0.26 m
start_idx = np.nonzero(stretch_m >= 0.066)[0][0]
end_idx = np.nonzero(stretch_m >= 0.26)[0][0]

dx = stretch_m[end_idx] - stretch_m[start_idx]
dF = avg_forces[end_idx] - avg_forces[start_idx]

k = dF / dx

print(f"Estimated stiffness between {stretch_m[start_idx]:.3f} m and {stretch_m[end_idx]:.3f} m: k = {k:.2f} N/m")

# Plot
plt.figure()
plt.scatter(stretch_m, avg_forces, label='Measured Data')
plt.plot(stretch_m, avg_forces)
plt.plot([stretch_m[start_idx], stretch_m[end_idx]], 
         [avg_forces[start_idx], avg_forces[end_idx]], 
         'r', linewidth=3, label='Slope used for stiffness')
plt.xlabel('Stretch (m)')
plt.ylabel('Average Static Force (N)')
plt.title('Measured Static Force vs Stretch with Slope')
plt.grid()
plt.legend()
plt.show()