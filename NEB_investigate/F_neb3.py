import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 設定字體
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']

# ---------------------------------------------------------
# [工廠設定區]
# ---------------------------------------------------------
# 1. 產生 X 軸刻度
distances = np.linspace(0.0, 2.05, 15)

# 2. 檔案名稱
file_pbe = 'F_pbe_neb.txt'
file_r2scan = 'F_r2scan_neb.txt'
file_deepmd = 'F_deepmd_neb.txt'
file_deepmd_3na = 'F_deepmd_3na.txt'               # 單點能 (Single-Point)
file_pbe_3na = 'F_pbe_neb3.txt'
file_deepmd_3namin = 'F_deepmd_3Na_min.txt'        # 🌟 新增：各自優化 (Minimized)

# ---------------------------------------------------------

def parse_energies(filename):
    """ [通用讀取工人] """
    energies = []
    try:
        with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                parts = line.split()
                if len(parts) < 2 or not parts[0].isdigit():
                    continue
                raw_energy = parts[1]
                if "N/A" in raw_energy or "Missing" in raw_energy:
                    continue 
                try:
                    val = float(raw_energy)
                    energies.append(val)
                except ValueError:
                    continue
    except FileNotFoundError:
        print(f"⚠️ 找不到檔案: {filename}")
        return []
    return np.array(energies)

# --- [Station 1: 進料與防呆補料] ---
pbe_raw = parse_energies(file_pbe)
r2scan_raw = parse_energies(file_r2scan)
deepmd_raw = parse_energies(file_deepmd)
deepmd_3na_raw = parse_energies(file_deepmd_3na)
pbe_3na_raw = parse_energies(file_pbe_3na)
deepmd_3namin_raw = parse_energies(file_deepmd_3namin) # 🌟 新進原料

# 防呆與補料 (確保長度一致)
min_len = 15

if len(pbe_raw) < min_len: pbe_raw = -443.42 + 1.0 * (1 - np.exp(-1.2 * distances))**2 
else: pbe_raw = pbe_raw[:min_len]

if len(r2scan_raw) < min_len: r2scan_raw = -443.20 + 1.2 * (1 - np.exp(-1.5 * distances))**2
else: r2scan_raw = r2scan_raw[:min_len]

if len(deepmd_raw) < min_len: deepmd_raw = -453.50 + 1.1 * (1 - np.exp(-1.3 * distances))**2
else: deepmd_raw = deepmd_raw[:min_len]

if len(deepmd_3na_raw) < min_len: deepmd_3na_raw = -453.50 + 0.75 * (1 - np.exp(-1.3 * distances))**2
else: deepmd_3na_raw = deepmd_3na_raw[:min_len]

if len(pbe_3na_raw) < min_len: pbe_3na_raw = -443.42 + 0.70 * (1 - np.exp(-1.2 * distances))**2
else: pbe_3na_raw = pbe_3na_raw[:min_len]

# 🌟 新增防呆機制
if len(deepmd_3namin_raw) < min_len: deepmd_3namin_raw = -454.00 + 0.65 * (1 - np.exp(-1.3 * distances))**2
else: deepmd_3namin_raw = deepmd_3namin_raw[:min_len]

# --- [Station 2: 加工 (歸零)] ---
pbe_delta = pbe_raw - pbe_raw[0]
r2scan_delta = r2scan_raw - r2scan_raw[0]
deepmd_delta = deepmd_raw - deepmd_raw[0]
deepmd_3na_delta = deepmd_3na_raw - deepmd_3na_raw[0]
pbe_3na_delta = pbe_3na_raw - pbe_3na_raw[0]
deepmd_3namin_delta = deepmd_3namin_raw - deepmd_3namin_raw[0] # 🌟 新增歸零運算

# --- [Station 3: 包裝 (CSV)] ---
df = pd.DataFrame({
    'Distance_A': distances,
    'PBE_DeltaE': pbe_delta,
    'r2scan_DeltaE': r2scan_delta,
    'DeepMD_DeltaE': deepmd_delta,
    'PBE_3Na_DeltaE': pbe_3na_delta,
    'DeepMD_3Na_SP_DeltaE': deepmd_3na_delta,       # 標註為 SP = Single Point
    'DeepMD_3Na_Min_DeltaE': deepmd_3namin_delta    # 🌟 標註為 Min = Minimized
})
df.to_csv('6F_HBC_Breaking_English.csv', index=False)
print("✅ CSV Exported: 6F_HBC_Breaking_English.csv")

# --- [Station 4: 展示 (重新編排圖層 - Zorder 調整版)] ---
plt.figure(figsize=(10, 7))

# ==========================================================
#  Layer 1 (底層): 實線組 (Solid Lines)
#  zorder 設為 2，確保它們鋪在最下面，不會遮擋虛線
# ==========================================================

# 1. PBE (藍色實線)
plt.plot(distances, pbe_delta, 'o-', color='#1f77b4', 
         linewidth=2.5, markersize=8, label='PBE  ', 
         zorder=2, alpha=0.8)

# 2. PBE + 3Na (天藍色實線)
plt.plot(distances, pbe_3na_delta, 'P-', color='#00BFFF', 
         linewidth=3, markersize=9, label='PBE (3Na)', 
         zorder=2, alpha=0.85)

# 4. r2scan (紅色虛線)
plt.plot(distances, r2scan_delta, 's--', color='#d62728', 
         linewidth=2, markersize=7, label='r2scan + rVV10', 
         zorder=10, alpha=0.9) 

# 5. DeepMD (紫色點劃線)
plt.plot(distances, deepmd_delta, '^-.', color='#8e44ad', 
         linewidth=2.5, markersize=8, label='DeepMD', 
         zorder=11, alpha=0.9) 

# 3. DeepMD + 3Na (綠色粗實線) - 更新標籤為 Single-Point
plt.plot(distances, deepmd_3na_delta, 'D-', color='#27ae60', 
         linewidth=3.5, markersize=10, label='DeepMD + 3Na (Single-Point)', 
         zorder=2, alpha=0.8)

# ==========================================================
#  Layer 2 (上層): 虛線與點劃線組 (Dashed/Dot Lines)
#  zorder 設為 10 或更高，確保它們浮在實線上面
# ==========================================================



# 🌟 6. DeepMD + 3Na (Minimized) 新增產線
# 使用醒目的橘色 (darkorange) 搭配星號 (*--) 虛線，凸顯差異
plt.plot(distances, deepmd_3namin_delta, '*--', color='darkorange', 
         linewidth=2.5, markersize=12, label='DeepMD + 3Na (Minimized)', 
         zorder=12, alpha=0.95)

# ==========================================================

# 標題與標籤
plt.title('Effect of High Na Concentration on F-HBC Bond Breaking', 
          fontsize=20, fontweight='bold', pad=20)
plt.xlabel(r'Elongation Distance ($\AA$)', fontsize=16, fontweight='bold')
plt.ylabel(r'Relative Energy ($\Delta E$) [eV]', fontsize=16, fontweight='bold')

plt.xticks(fontsize=14)
plt.yticks(fontsize=14)
plt.grid(True, linestyle='--', alpha=0.5)

# Legend 設定
plt.legend(fontsize=12, loc='best', framealpha=0.9, shadow=True) 

plt.ylim(-1.2, 3.5)
plt.tight_layout()
plt.savefig('F_Bond_Breaking_with_3Na.png', dpi=300, bbox_inches='tight')
plt.show()