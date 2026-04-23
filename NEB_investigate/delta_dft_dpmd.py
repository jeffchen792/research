import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']

# ---------------------------------------------------------
# [工廠設定區：雙生產線佈署]
# ---------------------------------------------------------
# 1. 產生 X 軸刻度 (考量到要看長程衰減，建議距離抓長一點)
distances = np.linspace(0.0, 2.05, 15)

# 2. 檔案名稱配置
# -- 6F 產線 --
file_F_pbe = 'F_pbe_ispin_1.txt'
file_F_deepmd = 'F_deepmd_neb.txt'

# -- 6Cl 產線 --
file_Cl_pbe = 'Cl_pbe_ispin_1.txt'
file_Cl_deepmd = 'Cl_deepmd_neb.txt'

# ---------------------------------------------------------
# [通用讀取工人]
# ---------------------------------------------------------
def parse_energies(filename, mock_base=0.0):
    """讀取能量並提供防呆機制"""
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
                    energies.append(float(raw_energy))
                except ValueError:
                    continue
    except FileNotFoundError:
        print(f"⚠️ 找不到檔案: {filename}，載入測試用模擬數據...")
        # 防呆：若無檔案，生成合理範圍的測試曲線以確保程式能跑
        energies = mock_base + 1.2 * (1 - np.exp(-1.3 * distances))**2 
        
    return np.array(energies)

# ---------------------------------------------------------
# [Station 1: 雙線進料與長度裁切]
# ---------------------------------------------------------
min_len = len(distances)

# 載入 6F 數據
F_pbe_raw = parse_energies(file_F_pbe, mock_base=-443.42)[:min_len]
F_deepmd_raw = parse_energies(file_F_deepmd, mock_base=-443.30)[:min_len]

# 載入 6Cl 數據
Cl_pbe_raw = parse_energies(file_Cl_pbe, mock_base=-480.10)[:min_len]
Cl_deepmd_raw = parse_energies(file_Cl_deepmd, mock_base=-480.05)[:min_len]

# ---------------------------------------------------------
# [Station 2: 加工 (歸零計算 Delta E)]
# ---------------------------------------------------------
F_pbe_delta = F_pbe_raw - F_pbe_raw[0]
F_deepmd_delta = F_deepmd_raw - F_deepmd_raw[0]

Cl_pbe_delta = Cl_pbe_raw - Cl_pbe_raw[0]
Cl_deepmd_delta = Cl_deepmd_raw - Cl_deepmd_raw[0]

# ---------------------------------------------------------
# [Station 2.5: 殘差計算 (Delta PBE - Delta DeepMD)]
# ---------------------------------------------------------
F_diff = F_pbe_delta - F_deepmd_delta
Cl_diff = Cl_pbe_delta - Cl_deepmd_delta

# ---------------------------------------------------------
# [Station 3: 雙線包裝 (匯出 CSV 供後續 LJ Fitting)]
# ---------------------------------------------------------
df = pd.DataFrame({
    'Elongation_Distance_A': distances,
    '6F_PBE_DeltaE': F_pbe_delta,
    '6F_DeepMD_DeltaE': F_deepmd_delta,
    '6F_Diff_eV': F_diff,
    '6Cl_PBE_DeltaE': Cl_pbe_delta,
    '6Cl_DeepMD_DeltaE': Cl_deepmd_delta,
    '6Cl_Diff_eV': Cl_diff
})
df.to_csv('HBC_Functional_Groups_Diff.csv', index=False)
print("✅ CSV Exported: HBC_Functional_Groups_Diff.csv")

# ---------------------------------------------------------
# [Station 4: 最終展示區]
# ---------------------------------------------------------
plt.figure(figsize=(10, 7))

# 繪製 6F 殘差曲線 (藍色系)
plt.plot(distances, F_diff, 'o-', color='#1f77b4', linewidth=3, markersize=8, 
         label='6F-HBC (PBE - DeePMD)')

# 繪製 6Cl 殘差曲線 (橘色系，採用對比色突出差異)
plt.plot(distances, Cl_diff, 's--', color='#ff7f0e', linewidth=3, markersize=8, 
         label='6Cl-HBC (PBE - DeePMD)')

# 零點基準線
plt.axhline(0, color='black', linestyle=':', linewidth=2, alpha=0.5)

# 標題與版面設定
plt.title('Residual Energy Comparison: 6F vs 6Cl', fontsize=20, fontweight='bold', pad=20)
plt.xlabel(r'Elongation Distance ($\AA$)', fontsize=16, fontweight='bold')
plt.ylabel(r'$\Delta E_{\text{PBE}} - \Delta E_{\text{DeePMD}}$ [eV]', fontsize=16, fontweight='bold')

# 設定可視範圍 (為了看清長程 LJ 衰減，X 軸放到 1.5 左右尤佳)
#plt.xlim(0, 1.5)
plt.xticks(fontsize=14)
plt.yticks(fontsize=14)
plt.grid(True, linestyle='--', alpha=0.5)
plt.legend(fontsize=14, loc='best') 

plt.tight_layout()
plt.savefig('Residual_Comparison_6F_6Cl.png', dpi=300)
plt.show()