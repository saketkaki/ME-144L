
# # assume you have already read in this:
# # Tcsv = np.array(csvdata['Time (s)'])
# # accx   = np.array(csvdata['accx (m/s^2)'])
# # accy   = np.array(csvdata['accy (m/s^2)'])
# # accz   = np.array(csvdata['accz (m/s^2)'])
# # acct   = np.array(csvdata['acct (m/s^2)'])

# # import pandas as pd
# # filename = 'raw_data_accelg.csv'
# # csvdata = pd.read_csv(filename)

# # Tcsv = np.array(csvdata['Time (s)'])
# # accx = np.array(csvdata['accx (m/s^2)'])
# # accy = np.array(csvdata['accy (m/s^2)'])
# # accz = np.array(csvdata['accz (m/s^2)'])

# from PL1_read_view_phyphox_accelg_data_1 import Tcsv, accx, accy, accz

# # make sure you have done:
# import scipy.fftpack
# import matplotlib.pyplot as plt
# import numpy as np

# # spectrum computations
# # First, compute the FFT
# # this is just for the x-acceleration
# accxk = scipy.fftpack.fft(accx)
# Nk = len(accxk) # in a FFT only Nk/2 of the points are unique
# dt = Tcsv[1]-Tcsv[0] # a way to get the sample time from time array
# df = 1/(dt*Nk) # this is the frequency interval
# print(f"The frequency spacing is {df} Hz")

# # Now, compute the discrete frequency values
# fk = [k*df for k in range(Nk//2)]
# # compute the magnitude; accxk are complex values
# Maccx = [abs(accxk[i]) for i in range(Nk//2)]
# # You can now plot Maccx vs. fk

# # NOTES:
# # If you want the two-sided power-spectral density (PSD):
# # Saccx = [(dt/Nk)*abs(accxk[i]) for i in range(Nk//2)]
# # multiply by 2 to get the one-sided PSD, Gaccx

# # Plot the spectrum (focus on positive frequencies)
# plt.figure(figsize=(8, 4))
# plt.bar(fk, Maccx, label='Maccx', alpha = 0.5)
# plt.title('Frequency Spectrum')
# plt.xlabel('Frequency (Hz)')
# plt.ylabel('Maccx')
# plt.grid()
# plt.show()


import scipy.fftpack
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

filename = 'raw_data_accelg.csv'
csvdata = pd.read_csv(filename)

Tcsv = np.array(csvdata['Time (s)'])
accx = np.array(csvdata['accx (m/s^2)'])
accy = np.array(csvdata['accy (m/s^2)'])
accz = np.array(csvdata['accz (m/s^2)'])

# Spectrum computations for all three components
# Compute the FFT for each acceleration component
accxk = scipy.fftpack.fft(accx)
accyk = scipy.fftpack.fft(accy)
acczk = scipy.fftpack.fft(accz)

Nk = len(accxk)  # Number of points (same for all components)
dt = Tcsv[1] - Tcsv[0]  # Sample time
df = 1/(dt*Nk)  # Frequency interval
print(f"The frequency spacing is {df:.4f} Hz")

# Compute discrete frequency values (only positive frequencies)
fk = [k*df for k in range(Nk//2)]

# Compute magnitude spectrum for each component
Maccx = [abs(accxk[i]) for i in range(Nk//2)]
Maccy = [abs(accyk[i]) for i in range(Nk//2)]
Maccz = [abs(acczk[i]) for i in range(Nk//2)]

# Create figure with 3 subplots for x, y, z components
fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)

# Plot x-component spectrum
axes[0].bar(fk, Maccx, label='X-component', alpha=0.5, color='blue')
axes[0].set_ylim(0, 1.5)
axes[0].set_ylabel('Magnitude (m/s²)')
axes[0].set_title('Frequency Spectrum - X Acceleration Component')
axes[0].grid(True, alpha=0.3)
axes[0].legend()

# Plot y-component spectrum
axes[1].bar(fk, Maccy, label='Y-component', alpha=0.5, color='green')
axes[1].set_ylim(0, 1.5)
axes[1].set_ylabel('Magnitude (m/s²)')
axes[1].set_title('Frequency Spectrum - Y Acceleration Component')
axes[1].grid(True, alpha=0.3)
axes[1].legend()

# Plot z-component spectrum
axes[2].bar(fk, Maccz, label='Z-component', alpha=0.5, color='red')
axes[2].set_ylim(0, 1.5)
axes[2].set_xlabel('Frequency (Hz)')
axes[2].set_ylabel('Magnitude (m/s²)')
axes[2].set_title('Frequency Spectrum - Z Acceleration Component')
axes[2].grid(True, alpha=0.3)
axes[2].legend()

plt.tight_layout()
plt.show()