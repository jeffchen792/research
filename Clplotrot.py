# -*- coding: cp950 -*-
import numpy as np
import matplotlib.pyplot as plt
import os as os

here = os.path.dirname(__file__)
txt_path = os.path.join(here, "Cl_compare_rot.txt")
data = np.loadtxt(txt_path, skiprows=1)

# Columns: [0] angle (DeepMD), [1] DeepMD energy,
#          [2] angle (DFT),    [3] DFT energy
angles_deep = data[:, 0]
deepmd = data[:, 1]
angles_dft = data[:, 2]
dft = data[:, 3]

# 2) Sanity check: DeepMD angles and DFT angles should match
if not np.allclose(angles_deep, angles_dft):
    raise ValueError("Angle columns for DeepMD and DFT do not match.")

angles = angles_deep  # use a single angle array


def catmull_rom_periodic(x, y, samples_per_seg=50):
    
    x = np.asarray(x, float)
    y = np.asarray(y, float)

    # Check that x is evenly spaced
    dx = x[1] - x[0]
    if not np.allclose(np.diff(x), dx):
        raise ValueError("x must be evenly spaced for this implementation.")

    n = len(x)
    xs, ys = [], []

    for i in range(n):
        # Periodic indexing for control points
        p0 = y[(i - 1) % n]
        p1 = y[i % n]
        p2 = y[(i + 1) % n]
        p3 = y[(i + 2) % n]

        # Local parameter t in [0, 1)
        t = np.linspace(0.0, 1.0, samples_per_seg, endpoint=False)

        # Standard Catmull�VRom spline coefficients
        a = 2 * p1
        b = -p0 + p2
        c = 2 * p0 - 5 * p1 + 4 * p2 - p3
        d = -p0 + 3 * p1 - 3 * p2 + p3

        y_seg = 0.5 * (a + b * t + c * t**2 + d * t**3)

        # Step in x between current knot and the next
        if i < n - 1:
            step = x[i + 1] - x[i]
        else:
            # Last segment: wrap from x[-1] to x[0] + period
            # Here the period is assumed to be (x[-1] - x[0] + dx)
            period = (x[-1] - x[0] + dx)
            step = x[0] + period - x[-1]

        x_seg = x[i] + t * step

        xs.append(x_seg)
        ys.append(y_seg)

    xs = np.concatenate(xs)
    ys = np.concatenate(ys)

    # Keep one full period: [x[0], x[0] + period)
    period_min = x[0]
    period_max = x[0] + (x[-1] - x[0] + dx)  # e.g., 0 to 60 for 0,10,...,60
    mask = (xs >= period_min) & (xs < period_max)

    return xs[mask], ys[mask]


# 3) Build smooth curves for DeepMD and DFT
xf_d, yf_d = catmull_rom_periodic(angles, deepmd, samples_per_seg=40)
xf_f, yf_f = catmull_rom_periodic(angles, dft, samples_per_seg=40)

# 4) Plot results
plt.figure(figsize=(7.2, 5.2))

# Smoothed curves
plt.plot(xf_d, yf_d, label="DeepMD (smooth)", color="C0")   # blue
plt.plot(xf_f, yf_f, label="DFT (smooth)",    color="C1")   # orange

# Original data points
plt.scatter(angles, deepmd, marker="o", label="DeepMD data", color="C0")
plt.scatter(angles, dft,    marker="s", label="DFT data",    color="C1")

plt.xlabel("Angle (deg)")
plt.ylabel("Energy (eV)")
plt.title("6Cl-HBC Twist Energy comparison")
plt.grid(True, linestyle="--", linewidth=0.6, alpha=0.7)
plt.legend()
plt.tight_layout()
plt.savefig("Cl_rotational_compare.png", dpi=220)
plt.show()