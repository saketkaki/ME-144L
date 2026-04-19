import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
from sklearn.linear_model import LinearRegression

plt.close('all')

# =============================================================================
# Section 1: Load and Calibrate Force Data
# =============================================================================

filename = 'LoadCellIMU_500g_dynamic.csv'
data = pd.read_csv(filename)

t = np.array(data.Time)
f = np.array(data.Force)   # raw ADC counts

# Time window of interest
T1, T2 = 0, 8
it1 = np.nonzero(t > T1)[0][0]
it2 = np.nonzero(t < T2)[0][-1]
time = t[it1:it2]
f    = f[it1:it2]

# Calibration and unit conversion
m_bungee_g = 10                           # mass of bungee cord, grams
cal_slope  =  0.00032369786465301934      # g / count
cal_int    = -101.66357990706028          # g

m_weight   = 0.500                        # hanging mass, kg

# Convert raw counts → Newtons
# (counts → grams via calibration, subtract bungee tare, → kg, → N)
f_N = ((f * cal_slope + cal_int) - m_bungee_g) / 1000.0 * 9.81

# Remove static weight to isolate the dynamic (oscillatory) component
f_static   = np.mean(f_N)                # equilibrium force ≈ m_weight * g
f_dynamic  = f_N - f_static             # zero-mean dynamic force signal

# =============================================================================
# Section 2: Peak Detection on Dynamic Force Signal
# =============================================================================

# Tune 'distance' (minimum samples between peaks) to match your sample rate
# and oscillation frequency.  Start with ~5 and adjust if peaks look wrong.
PEAK_DISTANCE = 30

peak_idx, _ = find_peaks(f_dynamic, height=0, distance=PEAK_DISTANCE)
peak_vals   = f_dynamic[peak_idx]
peak_times  = time[peak_idx]

# Damped period and frequency from average inter-peak spacing
T_avg  = np.mean(np.diff(peak_times))
wd_exp = 2.0 * np.pi / T_avg           # damped natural frequency, rad/s

# =============================================================================
# Section 3: Log-Decrement Linear Regression for Zeta
# =============================================================================

# Use up to N peaks (reduce if fewer peaks are available in your data)
N = min(30, len(peak_vals) - 1)
if N < 2:
    raise ValueError(
        "Not enough peaks found. Lower PEAK_DISTANCE or widen the time window."
    )

Nvec   = np.arange(1, N + 1)
A0     = peak_vals[0]
lnA0An = np.log(A0 / peak_vals[Nvec])  # ln(A0 / An) for n = 1 … N

# Reshape for sklearn
Nvec_col   = Nvec.reshape(-1, 1)
lnA0An_col = lnA0An.reshape(-1, 1)

# Force regression through the origin (no intercept) — standard log-decrement
model = LinearRegression(fit_intercept=False).fit(Nvec_col, lnA0An_col)
R2    = model.score(Nvec_col, lnA0An_col)
Beta  = float(model.coef_)             # slope = log decrement δ per cycle

# Damping ratio from log decrement:  ζ = δ / sqrt(4π² + δ²)
zeta   = Beta / np.sqrt(4 * np.pi**2 + Beta**2)

# Undamped natural frequency
wn_exp = wd_exp / np.sqrt(1.0 - zeta**2)

# Effective stiffness and damping coefficient
k_eff = m_weight * wn_exp**2
b_exp = 2.0 * wn_exp * zeta * m_weight

# =============================================================================
# Section 4: Print Results
# =============================================================================

print('=' * 55)
print('  Log-Decrement Damping Analysis — Bungee + 500 g Mass')
print('=' * 55)
print(f"  Static equilibrium force      : {f_static:.4f} N")
print(f"  Peaks found                   : {len(peak_vals)}")
print(f"  Peaks used (N)                : {N}")
print('-' * 55)
print(f"  Average damped period  Td     : {T_avg:.4f} s")
print(f"  Damped nat. freq.   wd        : {wd_exp:.4f} rad/s  "
      f"({wd_exp/(2*np.pi):.4f} Hz)")
print('-' * 55)
print(f"  Log-decrement slope  β (δ)    : {Beta:.5f}")
print(f"  R²                            : {R2:.5f}")
print(f"  Damping ratio        ζ        : {zeta:.5f}")
print('-' * 55)
print(f"  Undamped nat. freq. wn        : {wn_exp:.4f} rad/s  "
      f"({wn_exp/(2*np.pi):.4f} Hz)")
print(f"  Effective stiffness k         : {k_eff:.4f} N/m")
print(f"  Damping coefficient b         : {b_exp:.5f} N·s/m")
print('=' * 55)

# =============================================================================
# Section 5: Plots
# =============================================================================

fig, axes = plt.subplots(3, 1, figsize=(9, 9))
fig.suptitle('Bungee Log-Decrement Damping Analysis — 500 g', fontsize=13)

# ── Plot 1: Full calibrated force signal ─────────────────────────────────────
axes[0].plot(time, f_N, color='steelblue', lw=0.8, label='Measured force')
axes[0].axhline(f_static, color='gray', ls='--', lw=1,
                label=f'Static equilibrium ({f_static:.3f} N)')
axes[0].set_ylabel('Force [N]')
axes[0].set_xlabel('Time [s]')
axes[0].set_title('Calibrated Force Signal')
axes[0].legend(fontsize=9)
axes[0].grid(True, alpha=0.35)

# ── Plot 2: Dynamic signal with detected peaks ────────────────────────────────
axes[1].plot(time, f_dynamic, color='steelblue', lw=0.8, label='Dynamic force (static removed)')
axes[1].plot(peak_times[:N+1], peak_vals[:N+1], 'rx', ms=7, label='Peaks used')
axes[1].axhline(0, color='gray', ls='--', lw=0.8)
# Exponential decay envelope
t_env = np.linspace(peak_times[0], peak_times[N], 200)
envelope = A0 * np.exp(-zeta * wn_exp * (t_env - peak_times[0]))
axes[1].plot(t_env, envelope, 'r--', lw=1.2, alpha=0.7, label='Decay envelope')
axes[1].set_ylabel('Dynamic Force [N]')
axes[1].set_xlabel('Time [s]')
axes[1].set_title(f'Dynamic Signal — Peaks & Decay Envelope  (ζ = {zeta:.4f})')
axes[1].legend(fontsize=9)
axes[1].grid(True, alpha=0.35)

# ── Plot 3: Log-decrement regression ─────────────────────────────────────────
axes[2].plot(Nvec, lnA0An, 'o', color='steelblue', ms=5, label='ln(A₀/Aₙ)')
axes[2].plot(Nvec, Nvec * Beta, 'r-', lw=1.5,
             label=f'Regression  slope = {Beta:.4f}  R² = {R2:.4f}')
axes[2].set_xlabel('Peak Number n')
axes[2].set_ylabel('ln(A₀ / Aₙ)')
axes[2].set_title(f'Log-Decrement Regression — ζ = {zeta:.4f}')
axes[2].set_xlim([0, N + 1])
axes[2].legend(fontsize=9)
axes[2].grid(True, alpha=0.35)

plt.tight_layout()
plt.show()