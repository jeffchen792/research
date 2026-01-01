#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
force_parityplot.py
Parity plot for train (blue) and validation (orange) force.
Updated: Text statistics are colored to match data points (Blue/Orange).
"""
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import math
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']
def load_numeric(path):
    """
    Robust loader:
    - reads lines, splits tokens, tries to convert to float
    - keeps only rows that have >= 2 numeric columns
    - returns Nx2 array (ref, pred) using the first two numeric columns
    """
    rows = []
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        for ln in f:
            ln = ln.strip()
            if not ln or ln.startswith('#'):
                continue
            toks = ln.split()
            nums = []
            for t in toks:
                try:
                    nums.append(float(t))
                except Exception:
                    # skip tokens that are not numbers (robust)
                    pass
            if len(nums) >= 2:
                rows.append([nums[0], nums[1]])
    if len(rows) == 0:
        raise RuntimeError(f"No usable numeric rows with >=2 columns found in {path}")
    return np.array(rows, dtype=float)

def stats(ref, pred):
    ref = np.asarray(ref).ravel()
    pred = np.asarray(pred).ravel()
    n = ref.size
    diff = pred - ref
    rmse = math.sqrt(np.mean(diff**2)) if n > 0 else float("nan")
    mae = float(np.mean(np.abs(diff))) if n > 0 else float("nan")
    # R^2 robust
    ss_res = float(np.sum((ref - pred)**2))
    ss_tot = float(np.sum((ref - np.mean(ref))**2))
    r2 = float('nan') if ss_tot == 0.0 else 1.0 - ss_res/ss_tot
    try:
        a, b = np.polyfit(ref, pred, 1)
    except Exception:
        a, b = float('nan'), float('nan')
    return {"n": n, "rmse": rmse, "mae": mae, "r2": r2, "slope": a, "intercept": b}

def main():
    # 1. Define file paths
    train_file = Path("train_parity_force.txt")
    valid_file = Path("valid_parity_force.txt")
    out_file = Path("train_valid_force_parity.png")

    if not train_file.exists():
        print("Train file not found:", train_file)
        return
    if not valid_file.exists():
        print("Valid file not found:", valid_file)
        return

    # 2. Load Data
    train = load_numeric(train_file)   # -> Nx2 (ref,pred)
    valid = load_numeric(valid_file)

    tref, tpred = train[:,0], train[:,1]
    vref, vpred = valid[:,0], valid[:,1]

    # 3. Plot Bounds
    all_ref = np.concatenate([tref, vref])
    all_pred = np.concatenate([tpred, vpred])
    mn = float(min(np.nanmin(all_ref), np.nanmin(all_pred)))
    mx = float(max(np.nanmax(all_ref), np.nanmax(all_pred)))
    if mn == mx:
        mx = mn + 1.0
    pad = 0.05 * (mx - mn + 1e-12)

    # 4. Statistics
    st_t = stats(tref, tpred)
    st_v = stats(vref, vpred)

    # 5. Visualization Assembly
    # Define Colors
    c_train = "#1f77b4"  # Blue
    c_valid = "#ff7f0e"  # Orange

    plt.figure(figsize=(7,7))
    
    # Scatter Plots
    plt.scatter(tref, tpred, s=8, alpha=0.6, label=f"train (n={st_t['n']})", color=c_train)
    plt.scatter(vref, vpred, s=8, alpha=0.5, label=f"valid (n={st_v['n']})", color=c_valid)
    
    # Diagonal Line
    plt.plot([mn-pad, mx+pad], [mn-pad, mx+pad], '--', color="gray", linewidth=1)

    # Regression Lines
    xs = np.array([mn-pad, mx+pad])
    if not math.isnan(st_t['slope']):
        plt.plot(xs, st_t['slope']*xs + st_t['intercept'], '-', color='k', linewidth=0.3)
    if not math.isnan(st_v['slope']):
        plt.plot(xs, st_v['slope']*xs + st_v['intercept'], '-', color='k', linewidth=0.3)

    # Layout
    plt.xlim(mn-pad, mx+pad)
    plt.ylim(mn-pad, mx+pad)
    plt.xlabel("Reference force (eV/Å)", fontsize=16, fontweight='bold',labelpad=5) # Updated unit common for force
    plt.ylabel("Predicted force (eV/Å)", fontsize=16, fontweight='bold',labelpad=5)
    plt.title("Force Parity Plot: Train vs Validation", fontsize=20, fontweight='bold',pad=10)
    #plt.legend(loc="upper left")
    plt.legend(loc='upper left',frameon=True,prop={'size': 14, 'weight': 'bold'})
    plt.grid(alpha=0.2)

    # 6. Colored Statistics Text
    txt_t = fr"train   RMSE={st_t['rmse']:.4g} MAE={st_t['mae']:.4g} $R^2$={st_t['r2']:.4g}"
    txt_v = fr"valid   RMSE={st_v['rmse']:.4g} MAE={st_v['mae']:.4g} $R^2$={st_v['r2']:.4g}"
    
    ax = plt.gca()

    # Train Text (Blue)
    ax.text(0.98, 0.12, txt_t, 
            transform=ax.transAxes, 
            fontsize=14, 
            color=c_train, 
            fontweight='bold',
            va='bottom', ha='right', 
            bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.9, edgecolor=c_train))

    # Valid Text (Orange)
    ax.text(0.98, 0.03, txt_v, 
            transform=ax.transAxes, 
            fontsize=14, 
            color=c_valid, 
            fontweight='bold',
            va='bottom', ha='right', 
            bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.9, edgecolor=c_valid))

    plt.tight_layout()
    plt.savefig(out_file, dpi=200)
    plt.close()
    print("Saved:", out_file)

if __name__ == "__main__":
    main()