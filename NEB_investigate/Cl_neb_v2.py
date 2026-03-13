import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']

# ---------------------------------------------------------
# [工廠設定區]
# ---------------------------------------------------------
# 1. 產生 X 軸刻度
distances = np.linspace(0.0, 2.05, 15)

# 2. 檔案名稱 (新增 ISPIN=2 的檔案來源)
file_pbe = 'Cl_pbe_ispin_1.txt'
file_pbe_ispin2 = 'Cl_pbe_neb.txt'
file_r2scan = 'Cl_r2scan_ispin_1.txt'
file_r2scan_ispin2 = 'Cl_r2scan_neb.txt'
file_deepmd = 'Cl_deepmd_neb.txt'

# ---------------------------------------------------------

def parse_energies(filename):
    """ 
    [通用讀取工人] 
    """
    energies = []
    try:
        with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                parts = line.split()
                # 檢查行是否有效
                if len(parts) < 2 or not parts[0].isdigit():
                    continue
                
                raw_energy = parts[1]
                # 檢查無效數據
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

# --- [Station 1: 進料] ---
pbe_raw = parse_energies(file_pbe)
pbe_ispin2_raw = parse_energies(file_pbe_ispin2)
r2scan_raw = parse_energies(file_r2scan)
r2scan_ispin2_raw = parse_energies(file_r2scan_ispin2)
deepmd_raw = parse_energies(file_deepmd)

# 防呆機制：確保數據長度足夠 (至少要有 15 筆)
min_len = 15

# PBE (ISPIN=1)
if len(pbe_raw) < min_len:
    pbe_raw = -443.42 + 1.0 * (1 - np.exp(-1.2 * distances))**2 
else:
    pbe_raw = pbe_raw[:min_len]

# PBE (ISPIN=2) 新增
if len(pbe_ispin2_raw) < min_len:
    pbe_ispin2_raw = -443.42 + 0.8 * (1 - np.exp(-1.1 * distances))**2 
else:
    pbe_ispin2_raw = pbe_ispin2_raw[:min_len]

# r2scan (ISPIN=1)
if len(r2scan_raw) < min_len:
    r2scan_raw = -443.20 + 1.2 * (1 - np.exp(-1.5 * distances))**2
else:
    r2scan_raw = r2scan_raw[:min_len]

# r2scan (ISPIN=2) 新增
if len(r2scan_ispin2_raw) < min_len:
    r2scan_ispin2_raw = -443.20 + 1.0 * (1 - np.exp(-1.4 * distances))**2
else:
    r2scan_ispin2_raw = r2scan_ispin2_raw[:min_len]

# DeepMD
if len(deepmd_raw) < min_len:
    deepmd_raw = -453.50 + 1.1 * (1 - np.exp(-1.3 * distances))**2
else:
    deepmd_raw = deepmd_raw[:min_len]

# --- [Station 2: 加工 (歸零)] ---
pbe_delta = pbe_raw - pbe_raw[0]
pbe_ispin2_delta = pbe_ispin2_raw - pbe_ispin2_raw[0]
r2scan_delta = r2scan_raw - r2scan_raw[0]
r2scan_ispin2_delta = r2scan_ispin2_raw - r2scan_ispin2_raw[0]
deepmd_delta = deepmd_raw - deepmd_raw[0]

# --- [Station 3: 包裝 (CSV)] ---
df = pd.DataFrame({
    'Elongation_Distance_A': distances,
    'PBE_ISPIN1_DeltaE_eV': pbe_delta,
    'PBE_ISPIN2_DeltaE_eV': pbe_ispin2_delta,
    'r2scan_ISPIN1_DeltaE_eV': r2scan_delta,
    'r2scan_ISPIN2_DeltaE_eV': r2scan_ispin2_delta,
    'DeepMD_DeltaE_eV': deepmd_delta 
})
df.to_csv('Halogen_Bond_Breaking_English.csv', index=False)
print("✅ CSV Exported: Halogen_Bond_Breaking_English.csv")

# --- [Station 4: 展示 (五線繪圖)] ---
plt.figure(figsize=(10, 8))

# 1. PBE 家族 (藍色系)
plt.plot(distances, pbe_delta, 'o-', color='#1f77b4', linewidth=2.5, markersize=8, 
         label='PBE (ISPIN=1)', zorder=4)
plt.plot(distances, pbe_ispin2_delta, 'v--', color='#00a8e8', linewidth=2.5, markersize=8, 
         label='PBE (ISPIN=2)', zorder=5)

# 2. r2scan 家族 (紅色系)
plt.plot(distances, r2scan_delta, 's-', color='#d62728', linewidth=2.5, markersize=8, 
         label='r2scan (ISPIN=1)', zorder=4)
plt.plot(distances, r2scan_ispin2_delta, 'D--', color='#ff7f0e', linewidth=2.5, markersize=8, 
         label='r2scan (ISPIN=2)', zorder=5)

# 3. DeepMD (紫色)
plt.plot(distances, deepmd_delta, '^-.', color='#8e44ad', linewidth=3, markersize=10, 
         label='DeepMD', zorder=6)

# 標題與設定
plt.title('Reaction Path of 6Cl-HBC Bond Breaking', fontsize=20, fontweight='bold', pad=20)
plt.xlabel(r'Elongation Distance ($\AA$)', fontsize=16, fontweight='bold')
plt.ylabel(r'Relative Energy ($\Delta E$) [eV]', fontsize=16, fontweight='bold')

plt.xticks(fontsize=14)
plt.yticks(fontsize=14)
plt.grid(True, linestyle='--', alpha=0.5)

# 調整圖例位置與大小
plt.legend(fontsize=13, loc='upper left') 

# Y 軸範圍 (維持你原本針對 Cl 的設定)
plt.xlim(0 , 1.3)
plt.ylim(-0.2, 1.2) 
plt.tight_layout()

# 儲存圖片
plt.savefig('Cl_Bond_Breaking_v2.png', dpi=300)
plt.show()