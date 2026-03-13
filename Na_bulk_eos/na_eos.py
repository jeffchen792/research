import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import make_interp_spline

# ---------------------------------------------------------
# [參數設定區]
# ---------------------------------------------------------
# X 軸 (Lattice Constant) 設定: 21個點, 從 3.807 到 4.653
num_points = 21
lc_start = 3.64037
lc_end = 4.44935

# 全域字體設定 (維持原樣)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']

def parse_energies(filename):
    energies = []
    try:
        with open(filename, 'r') as f:
            for line in f:
                parts = line.split()
                # 這裡可以根據你實際 EOS 輸出的格式微調，預設抓取每行最後一個數字或第二個欄位
                if len(parts) >= 2:
                    try: 
                        energies.append(float(parts[1]))
                    except ValueError:
                        continue
                elif len(parts) == 1:
                    try:
                        energies.append(float(parts[0]))
                    except ValueError:
                        continue
    except FileNotFoundError:
        print(f"錯誤：找不到檔案 {filename}")
        return []
    return energies

# =========================================================
# [核心邏輯 1: 讀取數據與生成 X 軸]
# =========================================================
# 1. 讀取數據 (請替換為你實際存放 EOS 能量的 txt 檔名)
# 檔案內應該要剛好有 21 個能量值，對應從小到大的 lattice constant
pbe_energies = parse_energies('eos_dft_energy.txt') 
deepmd_energies = parse_energies('eos_deepmd_energy.txt')

# 防呆檢查：確保有讀到 21 個點
if len(pbe_energies) < num_points:
    print(f"警告: DFT 數據不足 {num_points} 點，使用假數據進行排版預覽")
    # 預覽用假數據 (呈現標準的拋物線 EOS 形狀)
    lattice_constants = np.linspace(lc_start, lc_end, num_points)
    pbe_energies = 5 * (lattice_constants - 4.23)**2 - 100
    deepmd_energies = 5 * (lattice_constants - 4.23)**2 - 99.8
else:
    pbe_energies = pbe_energies[:num_points]
    deepmd_energies = deepmd_energies[:num_points]
    lattice_constants = np.linspace(lc_start, lc_end, num_points)

# =========================================================
# [核心邏輯 2: 繪圖 (保留原版面配置)]
# =========================================================
fig, ax1 = plt.subplots(figsize=(12, 9))

# --- 繪圖: DFT (點) ---
l1, = ax1.plot(lattice_constants, pbe_energies, 'o', color='navy', markersize=10, label='DFT (EOS)', zorder=5)

# --- 繪圖: DeepMD (線 - 平滑化) ---
# 使用 Spline 將 21 個點插值平滑成 300 個點
lc_smooth = np.linspace(lattice_constants.min(), lattice_constants.max(), 300)
try:
    spl_dist = make_interp_spline(lattice_constants, deepmd_energies, k=3)
    pe_smooth = spl_dist(lc_smooth)
except Exception as e:
    print("平滑化失敗，使用原始折線:", e)
    pe_smooth = deepmd_energies
    lc_smooth = lattice_constants

l2, = ax1.plot(lc_smooth, pe_smooth, '-', color='deepskyblue', linewidth=3, label='DeepMD (EOS)', zorder=4)

# =========================================================
# [排版與標籤設定 (保留原風格)]
# =========================================================

# --- 軸標籤與刻度 ---
ax1.set_xlabel(r'Lattice Constant ($\AA$)', fontsize=20, fontweight='bold', labelpad=10, color='navy')
ax1.set_ylabel('Potential Energy (eV)', fontsize=20, fontweight='bold', labelpad=10, color='navy')
ax1.tick_params(axis='x', colors='navy', labelsize=16, width=2)
ax1.tick_params(axis='y', colors='navy', labelsize=16, width=2)

# 動態設定 Y 軸範圍 (給上下留點空白，避免點貼在邊緣)
y_min = min(min(pbe_energies), min(deepmd_energies))
y_max = max(max(pbe_energies), max(deepmd_energies))
y_margin = (y_max - y_min) * 0.3
if y_margin == 0: y_margin = 1
ax1.set_ylim(y_min - y_margin, y_max + y_margin) 

# --- 標題 ---
plt.title(r'Bulk Na Equation of State (EOS)', fontsize=24, fontweight='bold', pad=30)

# --- 合併圖例 ---
lines = [l1, l2]
labels = [l.get_label() for l in lines]
# 放在圖表上方正中央，保持原本的設計感
ax1.legend(lines, labels, loc='upper center', fontsize=16, ncol=2, frameon=True, shadow=True)

# --- 網格 ---
ax1.grid(True, linestyle='--', alpha=0.4)

plt.tight_layout()
plt.savefig('EOS_Compare.png', dpi=300)
print("✅ 成功繪製 EOS 圖表: EOS_Compare.png")
plt.show()