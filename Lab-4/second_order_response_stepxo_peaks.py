# second_order_underdamped_stepxo
# xo and step response
from matplotlib import pyplot as plt
import numpy as np
from scipy.signal import find_peaks
import math

# wn = undamped natural frequency
# x0 = initial condition for x
# u0 = magnitude of step input
# The following will plot response for the set conditions
wn = 1.0 # undamped natural frequency
Ncyc = 10 # number of cycles
tf = Ncyc*2*math.pi/wn # final time
dt = 0.001
t = np.linspace(0,tf,math.floor(tf/dt))
zeta = 0.1 # damping coefficient
wd = wn*math.sqrt(1-zeta**2) # damped natural frequency
psid = math.atan(math.sqrt(1-zeta**2)/zeta)
xu = np.zeros(len(t))
x0 = 1.0 # initial condtion
u0 = 0.0 # magnitude of step input
for i in range(len(t)):
	A = math.exp(-zeta*wn*t[i])/math.sqrt(1-zeta**2)
	xic = A*math.sin(wd*t[i]+psid)
	xu[i] = xic*(x0-u0)+u0

# the following returns indices of the peaks in an ndarray
peak_indices, _ = find_peaks(xu, height=0.01)
# to create a list of these indices
npeaks = [peak_indices[i] for i in range(len(peak_indices))]
# and then time and angle lists for just the peaks
tp = [t[npeaks[i]] for i in range(len(npeaks))]
Ap = [xu[npeaks[i]] for i in range(len(npeaks))]

print(tp)

# add code to find time between peaks

fig1 = plt.figure(1, dpi=128, figsize=(10, 6))
plt.plot(t, xu, c='red', alpha=0.5)
plt.plot(tp, Ap, "x")

# Format plot.
title = "2nd order system IC decay response"
plt.title(title, fontsize=20)
plt.xlabel("Time (sec)", fontsize=16)
plt.ylabel("Amplitude", fontsize=16)
plt.tick_params(axis='both', which='major', labelsize=16)

plt.show()

