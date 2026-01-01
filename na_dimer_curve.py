#!/usr/bin/env python3
import sys, csv
import os
import numpy as np
import matplotlib.pyplot as plt

# ===== minimal knobs =====
INPUT  = "Na_dimer.txt"   # 仍然當作「檔名」
CSVOUT = "Na_dimer.csv"
PNGOUT = "Na_dimer_pe_curve.png"
YMIN, YMAX, YSTEP = None, None, 0.5  # e.g., YMIN=-2, YMAX=1, YSTEP=0.2
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']

def parse_file(path):
    rows = []
    # 使用 errors="ignore" 防止編碼錯誤
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for ln in f:
            s = ln.strip()
            if not s or s.startswith("#"):
                continue
            nums = []
            for tok in s.split():
                try:
                    nums.append(float(tok))
                except Exception:
                    pass
            if not nums:
                continue
            # 補齊 nan 以防缺數據
            while len(nums) < 4:
                nums.append(np.nan)
            rows.append(nums[:4])
    if not rows:
        raise RuntimeError("No numeric data found in input.")
    return np.array(rows, dtype=float)  # [d_deep, E_deep, d_dft, E_dft]

def save_csv(a, path):
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["Distance_DeepMD_A", "Energy_DeepMD_eV",
                    "Distance_DFT_A",    "Energy_DFT_eV"])
        w.writerows(a.tolist())

def extract_series(a, ix_d, ix_e):
    m = ~np.isnan(a[:, ix_d]) & ~np.isnan(a[:, ix_e])
    xy = a[m][:, [ix_d, ix_e]]
    if xy.size == 0:
        return np.array([]), np.array([])
    idx = np.argsort(xy[:, 0])
    return xy[idx, 0], xy[idx, 1]

# === smooth curve helper ===
def smooth_series(x, y, npts=400):
    if x.size < 2:
        return x, y
    xs = np.linspace(x.min(), x.max(), npts)
    ys = np.interp(xs, x, y)
    return xs, ys

def main():
    # 這支 .py 檔所在的資料夾
    here = os.path.dirname(__file__)

    # 如果有給參數就用參數，沒給就用預設 INPUT
    if len(sys.argv) > 1:
        path = sys.argv[1]
        if not os.path.isabs(path):
            path = os.path.join(here, path)
    else:
        path = os.path.join(here, INPUT)

    data = parse_file(path)

    # 輸出檔也放在同一個資料夾
    csv_path = os.path.join(here, CSVOUT)
    png_path = os.path.join(here, PNGOUT)
    save_csv(data, csv_path)

    x1, y1 = extract_series(data, 0, 1)  # DeepMD
    x2, y2 = extract_series(data, 2, 3)  # DFT

    plt.figure()

    # --- 修改區開始 ---
    
    # 1. DeepMD: 使用平滑曲線 (Line)
    if x1.size:
        xs1, ys1 = smooth_series(x1, y1)
        # DeepMD 只畫線，拿掉 marker
        plt.plot(xs1, ys1, "-", color="tab:blue", linewidth=2, label="DeepMD")

    # 2. DFT: 使用原始數據點 (Points)
    if x2.size:
        # DFT 不做平滑，直接畫原始點，並使用圓點 'o'
        plt.plot(x2, y2, "o", color="tab:orange", markersize=8, label="DFT")

    # --- 修改區結束 ---

    plt.xlabel("Distance ($\AA$)", fontsize=14, fontweight='bold', labelpad=5)
    plt.ylabel("Interaction energy (eV)", fontsize=14, fontweight='bold', labelpad=5)
    plt.title("Na dimer interaction energy", fontsize=16, fontweight='bold', pad=10)
    plt.grid(False) # 關閉格線
    plt.legend(fontsize=12) # 顯示圖例

    ax = plt.gca()
    # 設定 Y 軸範圍與刻度
    if (YMIN is not None) or (YMAX is not None):
        ax.set_ylim(YMIN, YMAX)
    if YSTEP is not None:
        import matplotlib.ticker as mticker
        ax.yaxis.set_major_locator(mticker.MultipleLocator(YSTEP))
        ax.yaxis.set_minor_locator(mticker.AutoMinorLocator(2))

    plt.tight_layout()
    plt.savefig(png_path, dpi=200)
    print("Wrote:", csv_path)
    print("Wrote:", png_path)

if __name__ == "__main__":
    main()