#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
energy_parityplot_nosklearn.py
Parity plot for train (blue) and validation (orange) energy — no scikit-learn required.
Updated: Text statistics are now colored to match the data points.
"""
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import math
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']
def load_numeric(path):
    """Load numeric data from a file, handling comments and 1D arrays."""
    arr = np.loadtxt(path, comments="#")
    if arr.ndim == 1:
        arr = arr.reshape(1, -1)
    return arr

def is_natoms_col(col):
    """Heuristic to check if the 3rd column looks like number of atoms (integers > 0)."""
    rounded = np.rint(col)
    is_int = np.abs(col - rounded) < 1e-6
    return (np.sum(is_int) >= 0.5 * len(col)) and np.all(col > 0)

def prepare_energy(data):
    """
    Parse the input data array.
    Expected format: [Reference, Predicted, (Optional) Natoms]
    Returns: ref, pred, per_atom_boolean
    """
    if data.shape[1] >= 3 and is_natoms_col(data[:,2].astype(float)):
        natoms = data[:,2].astype(float)
        ref = data[:,0].astype(float) / natoms
        pred = data[:,1].astype(float) / natoms
        per_atom = True
    else:
        ref = data[:,0].astype(float)
        pred = data[:,1].astype(float)
        per_atom = False
    return ref, pred, per_atom

def compute_r2(ref, pred):
    """Compute R^2 robustly (returns nan if constant reference)."""
    ref = np.asarray(ref).ravel()
    pred = np.asarray(pred).ravel()
    ss_res = float(np.sum((ref - pred)**2))
    ss_tot = float(np.sum((ref - np.mean(ref))**2))
    if ss_tot == 0.0:
        return float('nan')
    return 1.0 - ss_res / ss_tot

def stats(ref, pred):
    """Calculate RMSE, MAE, R2, Slope, Intercept."""
    ref = np.asarray(ref).ravel()
    pred = np.asarray(pred).ravel()
    n = ref.size
    diff = pred - ref
    rmse = math.sqrt(np.mean(diff**2)) if n > 0 else float("nan")
    mae = float(np.mean(np.abs(diff))) if n > 0 else float("nan")
    r2 = compute_r2(ref, pred)
    try:
        a, b = np.polyfit(ref, pred, 1)
    except Exception:
        a, b = float("nan"), float("nan")
    return {"n": n, "rmse": rmse, "mae": mae, "r2": r2, "slope": a, "intercept": b}

def main():
    # 1. Define file paths
    train_file = Path("train_parity_energy.txt")
    valid_file = Path("valid_parity_energy.txt")
    out_file = Path("train_valid_energy__parity.png")

    if not train_file.exists() or not valid_file.exists():
        print("Required files not found: train_parity_energy.txt and/or valid_parity_energy.txt")
        return

    # 2. Load Data
    train_data = load_numeric(train_file)
    valid_data = load_numeric(valid_file)

    # 3. Process Data (Per atom or Total)
    tref, tpred, tpa = prepare_energy(train_data)
    vref, vpred, vpa = prepare_energy(valid_data)
    
    per_atom = tpa or vpa
    if tpa != vpa:
        print("Warning: train/valid per-atom detection differs; proceeding with per-atom if any.")

    # 4. Determine Plot Limits
    all_ref = np.concatenate([tref, vref])
    all_pred = np.concatenate([tpred, vpred])
    mn = float(min(np.nanmin(all_ref), np.nanmin(all_pred)))
    mx = float(max(np.nanmax(all_ref), np.nanmax(all_pred)))
    if mn == mx:
        mx = mn + 1.0
    pad = 0.05 * (mx - mn + 1e-12) # Slightly increased padding

    # 5. Compute Statistics
    st_t = stats(tref, tpred)
    st_v = stats(vref, vpred)

    # 6. Plotting
    # Define Colors
    c_train = "#1f77b4"  # Blue
    c_valid = "#ff7f0e"  # Orange

    plt.figure(figsize=(7,7))

    # Scatter Plots
    plt.scatter(tref, tpred, s=8, alpha=0.6, label=f"train (n={st_t['n']})", color=c_train, )
    plt.scatter(vref, vpred, s=8, alpha=0.5, label=f"valid (n={st_v['n']})", color=c_valid, )

    # Diagonal Line (Ideal)
    plt.plot([mn-pad, mx+pad], [mn-pad, mx+pad], '-', color="gray", linewidth=1)

    # Regression Lines
    xs = np.array([mn-pad, mx+pad])
    if not math.isnan(st_t['slope']):
        plt.plot(xs, st_t['slope']*xs + st_t['intercept'], '-', color='k', linewidth=0.3)
    if not math.isnan(st_v['slope']):
        plt.plot(xs, st_v['slope']*xs + st_v['intercept'], '-', color='k', linewidth=0.3)

    # Layout Settings
    plt.xlim(mn-pad, mx+pad)
    plt.ylim(mn-pad, mx+pad)
    
    xlabel = "Reference energy per atom (eV)" if per_atom else "Reference energy (eV)"
    ylabel = "Predicted energy per atom (eV)" if per_atom else "Predicted energy (eV)"
    plt.xlabel(xlabel, fontsize=16, fontweight='bold', labelpad=5)
    plt.ylabel(ylabel, fontsize=16, fontweight='bold', labelpad=5)
    plt.title("Energy Parity Plot: Train vs Validation", fontsize=20, fontweight='bold' , pad=10)
    #plt.legend(loc="upper left" , fontsize=14 , fontweight='bold')
    plt.legend(loc='upper left',frameon=True,prop={'size': 14, 'weight': 'bold'})
    plt.grid(alpha=0.2)

    # 7. Add Colored Statistics Text
    txt_t = fr"train   RMSE={st_t['rmse']:.4g} MAE={st_t['mae']:.4g} $R^2$={st_t['r2']:.4g}"
    txt_v = fr"valid   RMSE={st_v['rmse']:.4g} MAE={st_v['mae']:.4g} $R^2$={st_v['r2']:.4g}"
    
    # Get Current Axes
    ax = plt.gca()

    # Train Text (Blue)
    ax.text(0.98, 0.12, txt_t, 
            transform=ax.transAxes, 
            fontsize=14, 
            fontweight='bold',
            color=c_train, 
            va='bottom', ha='right', 
            bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.9, edgecolor=c_train))

    # Valid Text (Orange)
    ax.text(0.98, 0.03, txt_v, 
            transform=ax.transAxes, 
            fontsize=14, 
            fontweight='bold',
            color=c_valid, 
            va='bottom', ha='right', 
            bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.9, edgecolor=c_valid))

    plt.tight_layout()
    plt.savefig(out_file, dpi=200)
    plt.close()
    print("Saved:", out_file)

if __name__ == "__main__":
    main()