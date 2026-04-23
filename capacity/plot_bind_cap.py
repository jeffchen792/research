# plot_bind_cap.py
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import settings  # 🌟 引入你的中央大腦

# ==========================================
# [Station 0: 總控台 (唯一需要修改的地方)]
# ==========================================
TARGET = "6Cl-HBC"  # 👈 只要在這裡輸入 "6F-HBC" 或 "6Cl-HBC"，腳本就會自動變形！
# ==========================================

# 1. 注入全域字體與美學設定
settings.apply_academic_style()

# 2. 向中央大腦索取該材料的所有參數
params = settings.MATERIALS[TARGET]
filename = params["filename"]
MANUAL_V0 = params["V0"]
E_HOST_DEEPMD = params["E_HOST"]
E_BULK_NA_PER_ATOM_DEEPMD = settings.E_BULK_NA

SMOOTH_WINDOW = 40  

try:
    # ---------------------------------------------------------
    # [Station 1 & 2 & 3: 讀取、展開、平滑化] 
    # (此區塊的計算邏輯完全不用動，完美繼承)
    # ---------------------------------------------------------
    print(f"正在讀取 {TARGET} 的數據 ({filename}) ...")
    df_raw = pd.read_csv(filename, sep=r'\s+', header=None, names=range(9), on_bad_lines='skip')
    
    df = pd.DataFrame()
    df['Loop'] = pd.to_numeric(df_raw[0], errors='coerce')
    df['PE']   = pd.to_numeric(df_raw[1], errors='coerce')
    df['Na']   = pd.to_numeric(df_raw[2], errors='coerce')
    df['Capacity'] = pd.to_numeric(df_raw[3], errors='coerce')
    df['Volume']   = pd.to_numeric(df_raw[4], errors='coerce')
    df['Mu']   = pd.to_numeric(df_raw[8], errors='coerce')
    df.dropna(inplace=True)

    numerator = df['PE'] - E_HOST_DEEPMD - (df['Na'] * E_BULK_NA_PER_ATOM_DEEPMD)
    denominator = df['Na']
    df['E_int'] = np.where(denominator > 0, numerator / denominator, np.nan)
    df['Strain'] = (df['Volume'] - MANUAL_V0) / MANUAL_V0 * 100

    dense_data = []
    for mu in sorted(df['Mu'].unique()):
        sub_df = df[df['Mu'] == mu].sort_values(by='Loop')
        if len(sub_df) < 10: continue
        equilibrated_data = sub_df.iloc[int(len(sub_df) * 0.5):].copy()
        dense_data.append(equilibrated_data)

    plot_df = pd.concat(dense_data).sort_values(by='Capacity')
    plot_df['E_int_Smooth'] = plot_df['E_int'].rolling(window=SMOOTH_WINDOW, center=True).mean()
    plot_df['Strain_Smooth'] = plot_df['Strain'].rolling(window=SMOOTH_WINDOW, center=True).mean()

    # ---------------------------------------------------------
    # [Station 4: 繪圖 (自動讀取配色與輸出檔名)]
    # ---------------------------------------------------------
    fig, ax1 = plt.subplots(figsize=settings.PLOT_CONFIG["figsize"])
    x = plot_df['Capacity']
    
    # 直接從中央大腦讀取該材料的專屬配色
    color_eng = params["color_eng"]   
    color_strain = params["color_strain"] 

    # 左軸: Binding Energy (已修正名稱)
    ax1.plot(x, plot_df['E_int'], 'o', color=color_eng, markersize=1, alpha=0.05, label='_nolegend_')
    ax1.plot(x, plot_df['E_int_Smooth'], '-', color=color_eng, linewidth=2, label='Binding Energy')
    
    ax1.set_xlabel(r'Capacity (mAhg$^{-1}$)', fontweight='bold')
    ax1.set_ylabel('Binding Energy (eV)', color=color_eng, fontweight='bold')
    ax1.tick_params(axis='y', labelcolor=color_eng, width=2)
    
    ax1.spines['left'].set_color(color_eng)
    ax1.spines['left'].set_linewidth(2)
    ax1.spines['bottom'].set_linewidth(2)
    ax1.spines['top'].set_linewidth(2)

    # 右軸: Volume Strain
    ax2 = ax1.twinx()
    ax2.plot(x, plot_df['Strain'], 's', color=color_strain, markersize=1, alpha=0.05, label='_nolegend_')
    ax2.plot(x, plot_df['Strain_Smooth'], '--', color=color_strain, linewidth=2, label='Volume Expansion')

    ax2.set_ylabel('Volume Expansion (%)', color=color_strain, fontweight='bold', rotation=270, labelpad=20)
    ax2.tick_params(axis='y', labelcolor=color_strain, width=2)
    
    ax2.spines['right'].set_color(color_strain)
    ax2.spines['right'].set_linewidth(2)
    ax2.spines['top'].set_visible(False)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper center', frameon=True)
    ax1.set_ylim(-1,5)   # 👈 左軸：結合能範圍 (可依需求自己微調數字)
    ax2.set_ylim(0, 50)   # 👈 右軸：體積膨脹率範圍 (可依需求自己微調數字)

    # 🌟 自動根據 TARGET 生成專屬檔名！
    plt.tight_layout()
    fmt = settings.PLOT_CONFIG["format"]
    output_file = f'{TARGET}_Binding_and_Strain.{fmt}'

    plt.savefig(output_file, 
                format=fmt,
                dpi=settings.PLOT_CONFIG["dpi"], 
                bbox_inches=settings.PLOT_CONFIG["bbox_inches"])
    print(f"🎉 {TARGET} 的圖表已自動生成: {output_file}")
    plt.show()

except Exception as e:
    print(f"❌ 發生錯誤: {e}")