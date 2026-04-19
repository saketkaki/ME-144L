#
# Flywheel decay - read tachometer sensor data
#
import numpy as np
from scipy import signal
import pandas as pd
import matplotlib.pyplot as plt

def main():
    print('Reading and plotting...')
    plt.close('all') # closes any open plots
    filename  = 'flywheel_decay_data_case_3.csv'
    csvdata   = pd.read_csv(filename)
    print('Data read...')
    t = np.array(csvdata['Time (sec)'])
    Vtach = np.array(csvdata['Vtach (V)'])

    plt.rcParams["figure.figsize"] = [7.00, 7.00]
    plt.rcParams["figure.autolayout"] = True
    fig, ax1 = plt.subplots()
    ax1.plot(t, Vtach, 'k', label='Vtach')
    ax1.legend(loc="upper right")
    plt.xlabel('Time (sec)')
    plt.tight_layout()
    plt.show()

    estimated_bias = 0.0
    J = 633.58
    level_to_find = 0.37*(Vtach[0]-estimated_bias)
    crossings  = find_level_crossings(Vtach, level_to_find)
    print(Vtach[crossings])
    print(f"Mean value at level: {np.mean(Vtach[crossings])}")
    tau_mean = np.mean(t[crossings])
    print(f"Mean tau = {tau_mean} sec")
    print(f"Estimated B = {J/tau_mean}")


    x = np.array([0,28,9,21,55,36,34,59, \
    50,30,55,45,30,30,24,1, \
    0,1,-22,-33,-26,-43,-58,-28, \
    -49,-71,-41,-51,-59,-21,-16,-26, \
    -1,21,8,25,53,40,38,52, \
    50,28,54,52,14,30,26,6, \
    0,-9,-31,-31,-13,-44,-55,-43, \
    -50,-61,-37,-36,-55,-21,-18,20])

    fs = 64  # sampling frequency (Hz)
    t = np.arange(len(x)) / fs
    dt = 1/fs

    plt.scatter(t,x)
    plt.show()



    # -------------------------------
    # FFT computation (pre-lab style)
    # -------------------------------

    import scipy.fftpack
    xk = scipy.fftpack.fft(x)

    Nk = len(xk)                 # number of FFT points
    df = 1/(dt * Nk)             # frequency resolution

    print(f"The frequency spacing is {df:.2f} Hz")

    # Discrete frequency values (positive frequencies only)
    fk = [k * df for k in range(Nk//2)]

    # Magnitude spectrum
    Mx = [abs(xk[i]) for i in range(Nk//2)]

    # Plot spectrum
    plt.figure(figsize=(8,4))
    plt.bar(fk, Mx, alpha=0.5)
    plt.title('Frequency Spectrum of Signal')
    plt.xlabel('Frequency (Hz)')
    plt.ylabel('Magnitude')
    plt.grid()
    plt.tight_layout()
    plt.show()


    # Choose cutoff frequency based on FFT
    R = 1
    C = 0.09
    tau = R * C
    fc = 1 / (2 * np.pi * tau)

    print(f"Chosen cutoff frequency fc = {fc} Hz")
    print(f"Time constant tau = {tau:.4f} sec")

    # Continuous-time transfer function
    num_c = [1]
    den_c = [tau, 1]

    sys_c = signal.TransferFunction(num_c, den_c)

    # Convert CT filter to DT filter
    sys_d = signal.cont2discrete((num_c, den_c), dt, method='zoh')
    b0 = sys_d[0][0][0]
    print(f"b0 = {b0}")
    b1 = sys_d[0][0][1] # b1
    print(f"b1 = {b1}")
    a0 = sys_d[1][0]
    print(f"a0 = {a0}")
    a1 = sys_d[1][1] # a1
    print(f"a1 = {a1}")

    # Allocate filtered signal
    xf = np.zeros(Nk)

    # Initial condition
    xf[0] = x[0]

    # Difference equation (PRE-LAB FORM)
    for k in range(1, Nk):
        xf[k] = -a1 * xf[k-1] + b0 * x[k] + b1 * x[k-1]

    plt.figure(figsize=(8,4))
    plt.plot(t, x, label='Original Signal', alpha=0.6)
    plt.plot(t, xf, label='Filtered Signal')
    plt.xlabel('Time (sec)')
    plt.ylabel('Amplitude')
    plt.title('Exercise 4 – Low-Pass Filtered Signal')
    plt.legend()
    plt.grid()
    plt.tight_layout()
    plt.show()


# Define some of the subroutines
def find_level_crossings(signal, level=0):
    """
    Finds the indices in a signal array where the value crosses a specified level.
    
    Args:
        signal (list or np.array): The input data series.
        level (int or float): The threshold level to detect crossings.

    Returns:
        np.array: Indices of elements before which a crossing occurs.
    """
    # Compare the signal to the level to get a boolean array
    # Subtracting the level shifts the data so we can look for "zero crossings"
    signs = np.sign(np.array(signal) - level)
    
    # numpy.diff finds the difference between consecutive elements.
    # Where signs change (e.g., from -1 to 1 or 1 to -1), the difference is non-zero.
    # numpy.where returns the indices where this condition is true.
    crossing_indices = np.where(np.diff(signs))[0]
    
    return crossing_indices

main()
