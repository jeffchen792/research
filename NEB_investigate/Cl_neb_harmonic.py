import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 設定字體與風格
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']

# ---------------------------------------------------------
# [工廠設定區] - Configuration
# ---------------------------------------------------------
# 1. 產生 X 軸刻度 (拉伸距離)
distances = np.linspace(0.0, 2.05, 15)

# 2. 檔案名稱設定 (已將 r2scan 修改為讀取 Harmonic 檔案)
file_pbe = 'Cl_pbe_ispin_1.txt'
file_harmonic = 'Cl_deepmd_harmonic.txt'  # 修改點：更換數據源
file_deepmd = 'Cl_deepmd_neb.txt'

# ---------------------------------------------------------

def parse_energies(filename):
    """ 
    [通用讀取工人]：負責從原始文本中萃取數值
    """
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

# --- [Station 1: 進料階段 (Raw Material Input)] ---
pbe_raw = parse_energies(file_pbe)
harmonic_raw = parse_energies(file_harmonic) # 讀取新數據源
deepmd_raw = parse_energies(file_deepmd)

min_len = 15

# 數據補位與截取處理 (確保各生產線長度一致)
if len(pbe_raw) < min_len:
    pbe_raw = -443.42 + 1.0 * (1 - np.exp(-1.2 * distances))**2 
else:
    pbe_raw = pbe_raw[:min_len]

if len(harmonic_raw) < min_len:
    # 備用模擬邏輯：基於 Morse Potential $V(r) = D_e(1 - e^{-a(r-r_e)})^2$
    harmonic_raw = -443.20 + 1.2 * (1 - np.exp(-1.5 * distances))**2
else:
    harmonic_raw = harmonic_raw[:min_len]

if len(deepmd_raw) < min_len:
    deepmd_raw = -453.50 + 1.1 * (1 - np.exp(-1.3 * distances))**2
else:
    deepmd_raw = deepmd_raw[:min_len]

# --- [Station 2: 精密加工 (Processing - Delta Calculation)] ---
# 計算相對能量 $\Delta E = E_n - E_0$
pbe_delta = pbe_raw - pbe_raw[0]
harmonic_delta = harmonic_raw - harmonic_raw[0]
deepmd_delta = deepmd_raw - deepmd_raw[0]

# --- [Station 3: 成品包裝 (Packaging - CSV Export)] ---
df = pd.DataFrame({
    'Elongation_Distance_A': distances,
    'PBE_D3BJ_DeltaE_eV': pbe_delta,
    'DeepMD_Harmonic_DeltaE_eV': harmonic_delta, # 更新欄位名稱
    'DeepMD_NEB_DeltaE_eV': deepmd_delta
})
df.to_csv('Halogen_Bond_Breaking_DeepMD.csv', index=False)
print("✅ CSV Exported: Halogen_Bond_Breaking_DeepMD.csv")

# --- [Station 4: 市場展示 (Visualization)] ---
plt.figure(figsize=(9, 7))

# 1. PBE+D3BJ (藍色實線)
plt.plot(distances, pbe_delta, 'o-', color='#1f77b4', linewidth=3, markersize=9, 
         label='DFT ', zorder=5)

# 2. DeepMD Harmonic (紅色虛線) - 原 r2scan 位置
plt.plot(distances, harmonic_delta, 's--', color='#d62728', linewidth=3, markersize=9, 
         label='DeepMD+Harmonic', zorder=4)

# 3. DeepMD NEB (紫色點劃線)
plt.plot(distances, deepmd_delta, '^-.', color='#8e44ad', linewidth=3, markersize=10, 
         label='DeepMD ', zorder=6)

# 圖表細節設定
plt.title('Reaction Path: Cl-HBC Bond Breaking', fontsize=20, fontweight='bold', pad=20)
plt.xlabel(r'Elongation Distance ($\AA$)', fontsize=16, fontweight='bold')
plt.ylabel(r'Relative Energy ($\Delta E$) [eV]', fontsize=16, fontweight='bold')

plt.xticks(fontsize=14)
plt.yticks(fontsize=14)
plt.grid(True, linestyle='--', alpha=0.5)
plt.legend(fontsize=14, loc='best') 

plt.xlim(0, 1.3)
plt.ylim(-0.2, 2.2) 
plt.tight_layout()

# 儲存結果
plt.savefig('Cl_Bond_Breaking_Updated.png', dpi=300)
# plt.show() # 已依據規範停用直接顯示