import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy.fft import fft

# Read a data file and plot the data
# currently just reads (time,voltage) data from potentiometer example

plt.close('all') # close all plots

# --------------------------------------
# Load and select data
# --------------------------------------
fileName = "test3.csv" # set to your specific filename

# Read csv file
data = pd.read_csv(fileName)

# Extract data from dataframe
t  = np.array(data.Time)
v = np.array(data.voltage)

# Set T1 and T2 to plot data over times of interest
# Plot all data: 
T1,T2 = 4.775, 15
# or choose specific endpoints as below:
# T1,T2 = 1.05, 3.8
# the next lines determine the index values for your specified times
it1 = np.nonzero(t > T1)[0][0]
it2 = np.nonzero(t < T2)[0][-1]

# create new arrays for values between T1 and T2
T  = t[it1:it2] - t[it1] # Resets time to zero seconds
V = v[it1:it2]
V = V - np.mean(V)
ang = V*.07783319005814491 - 1.6137414738722047


m = .257
g = 9.81
lc = .13572
j = .007996


b = .001
To = .0152 #tune these 2 later for friction?


def comp_pemdulum(x, t, m, g, j, lc, b, To):
    theta, omega = x[0], x[1]
    tau_theta = (-g*np.sin(theta)*lc*m-To*np.sign(omega)-b*omega)
    theta_dot = omega
    omega_dot = tau_theta/j
    y = tau_theta

    return np.array([theta_dot, omega_dot]), y



def rk4fixed(f, x0, t, args=()):
    import numpy
    n = len(t)
    x = numpy.zeros((n, len(x0)))
    x[0] = x0
    for i in range(n - 1):
        h = t[i+1] - t[i]
        k1, _ = f(x[i], t[i], *args)
        k2, _ = f(x[i] + k1 * h / 2., t[i] + h / 2., *args)
        k3, _ = f(x[i] + k2 * h / 2., t[i] + h / 2., *args)
        k4, _ = f(x[i] + k3 * h, t[i] + h, *args)
        x[i+1] = x[i] + (h / 6.) * (k1 + 2*k2 + 2*k3 + k4)
    return x


x0 = np.array([np.pi/2, 0.0])
t = np.linspace(0, 10, 1000)
sol = rk4fixed(comp_pemdulum, x0, t, args=(m, g, j, lc, b, To))

# --------------------------------------
# Plots
# --------------------------------------
# Plot voltage vs time
plt.plot(T,V, label='Experimental Data')
plt.plot(t, -sol[:,0], label='Simulation Data')
plt.xlabel('Time [s]')
plt.ylabel('Voltage [V]')
plt.legend()
plt.show()

omega = -sol[:,1]

tau_b = -b * omega
tau_c = -To * np.sign(omega)
tau_f = tau_b + tau_c

plt.figure()
plt.plot(t, tau_f)
plt.xlabel('Time [s]')
plt.ylabel('Torque [N·m]')
plt.title('Total Friction Torque vs Time')

plt.figure()
plt.plot(t, tau_b, label='Linear Damping Torque')
plt.plot(t, tau_c, label='Coulomb Friction Torque')
plt.xlabel('Time [s]')
plt.ylabel('Torque [N·m]')
plt.title('Friction Torque Components vs Time')
plt.legend()
plt.grid(True)
plt.show()