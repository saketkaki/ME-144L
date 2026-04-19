
# Here is code snipped for a digital filter design based on
# a simple 1st order low-pass RC (analog) circuit

# you must have at least done 
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import signal

# also, note that the digital filter will assume
# a sample time, dt, and this code needs to be added to
# other code that has data you will filter (at the end)
# 

# 1. Define low-pass G(s): G(s) = 1 / (taut*s + 1))
# where taut = the time constant. For example, for RC circuit, 
# taut = R*C, and the cutoff frequency is wc = 1/taut
# The numerator is [1], the denominator is [taut, 1]
R, C = 1, 2 # example numbers
tau = R*C
fc = 1/(2*np.pi*tau) # frequency cut-off in Hz
print(f"Frequency cut-off is {fc} Hz")
# 2. define the CT numerator and denominator
num_c = [1]
den_c = [tau, 1]
# 3. now, create the continuous-time (CT)
# transfer function (TF):
sys_c = signal.TransferFunction(num_c, den_c)

# Assume using the sampling time from data above
filename = 'raw_data_accelg.csv'
csvdata = pd.read_csv(filename)

Tcsv = np.array(csvdata['Time (s)'])
accx = np.array(csvdata['accx (m/s^2)'])
accy = np.array(csvdata['accy (m/s^2)'])
accz = np.array(csvdata['accz (m/s^2)'])

t = Tcsv
Nk = len(t)
dt = t[1] - t[0]


# 4. Now, convert to a discrete-time (DT) system
# using the cont2discrete function in scipy.signal package
# note: you can use either 'bilinear' or 'zoh' method
sys_d = signal.cont2discrete((num_c, den_c), dt, method='zoh')
# 5. The following extracts the coefficients and prints them out
b0 = sys_d[0][0][0]
print(f"b0 = {b0}")
b1 = sys_d[0][0][1] # b1
print(f"b1 = {b1}")
a0 = sys_d[1][0]
print(f"a0 = {a0}")
a1 = sys_d[1][1] # a1
print(f"a1 = {a1}")

# end of design part - these coefficients can also
# be used to code up the filter in Arduino

# Now you can implement the digital filter as difference
# equations as follows

accx_f = np.zeros(Nk)
accy_f = np.zeros(Nk)
accz_f = np.zeros(Nk)

# Initial conditions
accx_f[0] = accx[0]
accy_f[0] = accy[0]
accz_f[0] = accz[0]

for k in range(1, Nk):
    accx_f[k] = -a1 * accx_f[k-1] + b0 * accx[k] + b1 * accx[k-1]
    accy_f[k] = -a1 * accy_f[k-1] + b0 * accy[k] + b1 * accy[k-1]
    accz_f[k] = -a1 * accz_f[k-1] + b0 * accz[k] + b1 * accz[k-1]

# to filter a signal 'x'
# assume you have time vector 't'
# xf = np.zeros(len(t))
# xf[0] = x[0] # need to give it an initial value (pad)
# Now apply the digital filter
# assume you have Nk points in x and t
# for k in range(1,Nk):
# 	xf[k] = -a1*xf[k-1] + b0*x[k] + b1*x[k-1]

# Plot original and filtered acceleration (X, Y, Z)
# -------------------------------------------------
plt.figure(figsize=(10, 9))

plt.subplot(3, 1, 1)
plt.plot(t, accx, label='Original X', alpha=0.6)
plt.plot(t, accx_f, label='Filtered X')
plt.ylabel('Acceleration (m/s^2)')
plt.title('X-Acceleration')
plt.grid()
plt.legend()

plt.subplot(3, 1, 2)
plt.plot(t, accy, label='Original Y', alpha=0.6)
plt.plot(t, accy_f, label='Filtered Y')
plt.ylabel('Acceleration (m/s^2)')
plt.title('Y-Acceleration')
plt.grid()
plt.legend()

plt.subplot(3, 1, 3)
plt.plot(t, accz, label='Original Z', alpha=0.6)
plt.plot(t, accz_f, label='Filtered Z')
plt.xlabel('Time (s)')
plt.ylabel('Acceleration (m/s^2)')
plt.title('Z-Acceleration')
plt.grid()
plt.legend()

plt.tight_layout()
plt.show()

# that's it!
# You can apply this simple low-pass digital filter
# to any signal.
# Keep in mind, it is just 1st order and you 
# need to redesign it if you want a different 
# cutoff frequency. Just go back up and change
# R and/or C, for example