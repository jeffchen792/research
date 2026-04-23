import pandas as pd
import numpy as np
from scipy.optimize import curve_fit
import matplotlib.pyplot as plt
from settings import apply_academic_style, NEB_MATERIALS

# ==========================================================
# [工廠設定區] 
# ==========================================================
# 套用全局字體與排版
apply_academic_style()
plt.rcParams['axes.linewidth'] = 1.5  

def spring_potential(x, k):
    """物理模型：諧振子勢能"""
    return 0.5 * k * x**2

# --- [切換開關] ---
# 只要改這裡，就能決定這次要 Fit 哪一條線 (PBE 或 DeepMD)
Y_COL_NAME = 'PBE_D3BJ_DeltaE_eV'  # 若要 fit MD，改為 'DeepMD_DeltaE_eV'
LABEL_NAME = 'PBE-D3BJ'            # 若要 fit MD，改為 'DeePMD'
OUT_SUFFIX = 'PBE'                 # 檔名後綴

# ==========================================================
# [生產線啟動] 
# ==========================================================
for mat_name, config in NEB_MATERIALS.items():
    print(f"🔄 開始擬合產線: {mat_name} ...")
    
    # --- [Station 1: 原料進場與擷取] ---
    try:
        df = pd.read_csv(config['out_csv'])
    except FileNotFoundError:
        print(f"❌ 找不到 {config['out_csv']}，請先執行 plot_neb.py 產生資料。")
        continue

    # 擷取 Pts 2-4 作為擬合目標 (Index 1 到 3)
    x_target = df['Elongation_Distance_A'].iloc[1:4].values
    y_target = df[Y_COL_NAME].iloc[1:4].values

    # --- [Station 2: 數學加工 (Curve Fit)] ---
    popt, _ = curve_fit(spring_potential, x_target, y_target)
    k_val_ev = popt[0]

    # --- [Station 3: 獨立出圖] ---
    plt.figure(figsize=(7, 6), dpi=300)

    # 擬合曲線的 X 範圍限縮到 1.0
    x_fit = np.linspace(0, 1.0, 100)

    # 1. 背景所有數據 (暗灰色)
    plt.scatter(df['Elongation_Distance_A'], df[Y_COL_NAME], 
                color='dimgray', s=80, alpha=0.7, label=f'{LABEL_NAME}', zorder=1)
    
    # 2. 擬合曲線 (紅色虛線)
    plt.plot(x_fit, spring_potential(x_fit, k_val_ev), '--', 
             color='#d62728', linewidth=2.5, label=f'Harmonic Fit ({k_val_ev:.2f} eV/$\AA^2$)', zorder=2)
    
    # 3. 擬合目標點 (高亮顏色，用材料專屬的或預設色)
    # 這裡可以根據檔名動態換色，6F 用藍色，6Cl 用綠色
    highlight_color = '#1f77b4' if "6F" in mat_name else '#27ae60'
    plt.scatter(x_target, y_target, 
                color=highlight_color, s=100, edgecolor='black', linewidth=1.2, 
                label='Fitted Range (Pts 2-4)', zorder=3)

    # 版面設定
    plt.xlabel(r"Elongation Distance ($\AA$)", fontweight='bold')
    plt.ylabel(r"Relative Energy ($\Delta E$) [eV]", fontweight='bold')
    plt.tick_params(axis='both', which='major', width=1.5, length=6)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(loc='upper left', framealpha=0.9, shadow=True)

    # 鎖定範圍 (與你原本腳本一致)
    plt.xlim(0, 1.0)
    plt.ylim(-0.5, 3.5)
    plt.tight_layout()

    # 產出檔名自動化，例如：fit_6F-HBC_PBE.png
    out_png_name = f"fit_{mat_name}_{OUT_SUFFIX}.png"
    plt.savefig(out_png_name, bbox_inches='tight')
    plt.close() 

    print(f"✅ 擬合完成！K值 = {k_val_ev:.2f} | 輸出圖檔: {out_png_name}\n" + "-"*30)