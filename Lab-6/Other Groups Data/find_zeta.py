import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
from sklearn.linear_model import LinearRegression

plt.close('all')

# %% Section 1: Beam Parameters and Calculations

L = .3556  # [m] put your own value pls 
h = 0.00317   # [m]
w = 0.0255    # [m]
E = 68.9e9        # [Pa]
I = (1/12)*w*h**3 # [m^3]
rho = 2700        # [kg/m^3]
Mbeam = L*h*w*rho # [kg]
Mlump = (65.49 + 3.5)/1000 

# Calculate Theoretical Stiffness
Kth = 3*E*I/(L**3)

# Calculate Natural Frequency Bounds
wn_th_min = np.sqrt(Kth/(Mbeam+Mlump))
wn_th_DH  = np.sqrt(Kth/(0.23*Mbeam+Mlump))
wn_th_max = np.sqrt(Kth/(Mlump))

# %% Section 2: Read CSV File and Calibrate Raw Data

filename = 'LoadCellIMU_500g_dynamic.csv'
data = pd.read_csv(filename)

time = np.array(data.Time)
F = np.array(data.Force)  # [counts]

F = F - np.mean(F)

# %% Section 3: Analyze Data Subset

T1, T2 = 0, 10
it1 = np.nonzero(time > T1)[0][0]
it2 = np.nonzero(time < T2)[0][-1]

Tz, Az = time[it1:it2], F[it1:it2]

dist = 30

Az_its, _ = find_peaks(Az, height=0, distance=dist)
Az_peaks  = Az[Az_its]
Tz_peaks  = Tz[Az_its]

# ── FIX 1: print how many peaks were found so you can diagnose dist/window ──
print(f"Peaks found in window [{T1}, {T2}] s with distance={dist}: {len(Az_peaks)}")

# ── FIX 2: cap N to the number of usable peaks (need A0 + N more peaks) ─────
N_requested = 6
N = min(N_requested, len(Az_peaks) - 1)

if N < 2:
    raise ValueError(
        f"Only {len(Az_peaks)} peak(s) found — need at least 3. "
        "Try: (a) lowering 'dist', (b) widening [T1, T2], or "
        "(c) checking that the force signal is actually oscillating."
    )

print(f"Using N = {N} peaks for log-decrement regression.")

Tz_avg = np.mean(np.diff(Tz_peaks))
wd_exp = 2*np.pi/Tz_avg

# Solve for zeta
Nvec   = np.arange(1, N+1, 1)
A0     = Az_peaks[0]
lnA0An = np.log(A0 / Az_peaks[Nvec])   # no longer out-of-bounds

# Reshape for sklearn
Nvec   = Nvec.reshape(-1, 1)
lnA0An = lnA0An.reshape(-1, 1)

# Linear Regression (no intercept = standard log-decrement)
Zmodel = LinearRegression(fit_intercept=False).fit(Nvec, lnA0An)
ZR2    = Zmodel.score(Nvec, lnA0An)
Beta   = float(Zmodel.coef_[0][0])
Zint   = float(Zmodel.intercept_)

# Damping ratio:  ζ = δ / sqrt(4π² + δ²)
zeta   = Beta / np.sqrt(4*np.pi**2 + Beta**2)

wn_exp = wd_exp / np.sqrt(1 - zeta**2)

# Effective mass and damping coefficient
m_eff   = Kth / wn_exp**2
m_diff  = m_eff - Mlump
mb_diff = (m_diff / Mbeam) * 100
bexp    = 2*wn_exp*zeta*m_eff

# %% All Print Commands
print('---------------------------------------------------------')
print('Theoretical Stiffness and Natural Frequency Bounds:')
print("Theoretical Stiffness [N/m] = %3.2f"  % Kth)
print("Omega_n Min [rad/s] = %3.6f"           % wn_th_min)
print("Omega_n DH  [rad/s] = %3.6f"           % wn_th_DH)
print("Omega_n Max [rad/s] = %3.6f"           % wn_th_max)
print('---------------------------------------------------------')
print("Experimental Signal Freq. [Hz] = %3.4f" % (1/Tz_avg))
print("Experimental period [s]        = %3.4f" % Tz_avg)
print("Damped Natural Freq. [rad/s]   = %3.4f" % wd_exp)
print('---------------------------------------------------------')
print("Beta (slope) = % 3.5f" % Beta)
print("R squared    = % 3.5f" % ZR2)
print("Zeta         = % 3.5f" % zeta)
print('---------------------------------------------------------')
print("Omega_d Exp [rad/s] = %3.6f" % wd_exp)
print("Omega_n Exp [rad/s] = %3.6f" % wn_exp)
print('---------------------------------------------------------')
print("Effective Mass [kg] = %3.6f"                              % m_eff)
print("Percentage of beam mass in Effective Mass [%%] = %3.2f"   % mb_diff)
print("(Compare to DH Method value of 23%)")
print('---------------------------------------------------------')
print("Damping Coefficient, b [N*s/m] = %3.5f" % bexp)
print('---------------------------------------------------------')

# %% Section 4: Plots

plt.figure()
plt.plot(Tz, Az, label='Force (zero-mean)')
plt.plot(Tz_peaks, Az_peaks, 'rx', label='Detected peaks')
plt.grid()
plt.legend()
plt.xlabel('Time [s]')
plt.ylabel('Force (zero-mean) [counts]')
plt.title('Force vs Time')
plt.show()

plt.figure()
plt.plot(Nvec, lnA0An, 'o')
plt.plot(Nvec, Nvec*Beta)
plt.grid()
plt.xlim([0, N+1])
plt.xlabel('Peak Number')
plt.ylabel('ln(A0/An)')
plt.legend(["ln(A0/An)", "Regression"])
plt.title(f'Log Decrement  —  ζ = {zeta:.5f}')
plt.show()