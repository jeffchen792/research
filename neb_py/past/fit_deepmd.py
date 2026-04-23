import pandas as pd
import numpy as np
from scipy.optimize import curve_fit
import matplotlib.pyplot as plt

# ==========================================================
# [工廠設定區] - 字體與版面全域設定
# ==========================================================
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']
plt.rcParams['axes.linewidth'] = 1.5  

def spring_potential(x, k):
    return 0.5 * k * x**2

# --- [Station 1: 原料進場與擷取] ---
# 讀取新的感測器數據
df_f = pd.read_csv('6F_HBC.csv')
df_cl = pd.read_csv('6Cl_HBC.csv')

# 定義要擬合的 Y 軸資料來源 (這裡使用 PBE_D3BJ，可視需求改為 DeepMD_DeltaE_eV)
y_col_name = 'DeepMD_DeltaE_eV'
label_name = 'DeePMD'

# 擷取 Pts 2-4 作為擬合目標 (Index 1 到 3)
x_f_target = df_f['Elongation_Distance_A'].iloc[1:4].values
y_f_target = df_f[y_col_name].iloc[1:4].values

x_cl_target = df_cl['Elongation_Distance_A'].iloc[1:4].values
y_cl_target = df_cl[y_col_name].iloc[1:4].values

# --- [Station 2: 數學加工 (Curve Fit)] ---
popt_f_target, _ = curve_fit(spring_potential, x_f_target, y_f_target)
popt_cl_target, _ = curve_fit(spring_potential, x_cl_target, y_cl_target)

k_f_target_ev = popt_f_target[0]
k_cl_target_ev = popt_cl_target[0]

# --- [Station 3: F-HBC 獨立出圖] ---
plt.figure(figsize=(7, 6), dpi=300)

# 將擬合線的 X 範圍限縮到 1.0
x_fit_f = np.linspace(0, 1.0, 100)

# 背景所有數據
plt.scatter(df_f['Elongation_Distance_A'], df_f[y_col_name], 
            color='dimgray', s=80, alpha=0.7, label=f'{label_name}', zorder=1)
# 擬合曲線
plt.plot(x_fit_f, spring_potential(x_fit_f, k_f_target_ev), '--', 
         color='#d62728', linewidth=2.5, label=f'Harmonic Potential Fit ({k_f_target_ev:.2f} eV/$\AA^2$)', zorder=2)
# 擬合目標點 (亮藍色)
plt.scatter(x_f_target, y_f_target, 
            color='#1f77b4', s=100, edgecolor='black', linewidth=1.2, 
            label='Fitted Range (Pts 2-4)', zorder=3)

plt.xlabel(r"Elongation Distance ($\AA$)", fontsize=16, fontweight='bold')
plt.ylabel(r"Relative Energy ($\Delta E$) [eV]", fontsize=16, fontweight='bold')
plt.tick_params(axis='both', which='major', labelsize=14, width=1.5, length=6)
plt.grid(True, linestyle='--', alpha=0.5)
plt.legend(fontsize=13, loc='upper left', framealpha=0.9, shadow=True)

# 鎖定 X 軸與 Y 軸範圍
plt.xlim(0, 1.0)
plt.ylim(-0.5, 3.5)

plt.tight_layout()
plt.savefig('fit_F_HBC_deepmd.png', bbox_inches='tight')
plt.close() # 關閉畫布

# --- [Station 4: Cl-HBC 獨立出圖] ---
plt.figure(figsize=(7, 6), dpi=300)

# 將擬合線的 X 範圍限縮到 1.0
x_fit_cl = np.linspace(0, 1.0, 100)

# 背景所有數據
plt.scatter(df_cl['Elongation_Distance_A'], df_cl[y_col_name], 
            color='dimgray', s=80, alpha=0.7, label=f'{label_name}', zorder=1)
# 擬合曲線
plt.plot(x_fit_cl, spring_potential(x_fit_cl, k_cl_target_ev), '--', 
         color='#d62728', linewidth=2.5, label=f'Harmonic Potential Fit ({k_cl_target_ev:.2f} eV/$\AA^2$)', zorder=2)
# 擬合目標點 (翡翠綠)
plt.scatter(x_cl_target, y_cl_target, 
            color='#27ae60', s=100, edgecolor='black', linewidth=1.2, 
            label='Fitted Range (Pts 2-4)', zorder=3)

plt.xlabel(r"Elongation Distance ($\AA$)", fontsize=16, fontweight='bold')
plt.ylabel(r"Relative Energy ($\Delta E$) [eV]", fontsize=16, fontweight='bold')
plt.tick_params(axis='both', which='major', labelsize=14, width=1.5, length=6)
plt.grid(True, linestyle='--', alpha=0.5)
plt.legend(fontsize=13, loc='upper left', framealpha=0.9, shadow=True)

# 鎖定 X 軸與 Y 軸範圍
plt.xlim(0, 1.0)
plt.ylim(-0.5, 3.5)

plt.tight_layout()
plt.savefig('fit_Cl_HBC_deepmd.png', bbox_inches='tight')
plt.close()

print("✅ 出貨完成！已成功輸出限縮 X 軸版本的 'fit_F_HBC_PBE.png' 與 'fit_Cl_HBC_PBE.png'")