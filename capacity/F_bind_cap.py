import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 設定學術字體
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']

# ---------------------------------------------------------
# [Station 0: 參數設定]
# ---------------------------------------------------------
filename = "F_all_gcmc_data.txt"
MANUAL_V0 = 17966.622
E_HOST_DEEPMD = -14590.797
E_BULK_NA_PER_ATOM_DEEPMD = -1.5295925
SMOOTH_WINDOW = 40  # 稍微調大一點，讓線條更滑順

try:
    # ---------------------------------------------------------
    # [Station 1: 讀取與前處理]
    # ---------------------------------------------------------
    df_raw = pd.read_csv(filename, sep=r'\s+', header=None, names=range(10), on_bad_lines='skip')
    
    df = pd.DataFrame()
    df['Loop'] = pd.to_numeric(df_raw[0], errors='coerce')
    df['PE']   = pd.to_numeric(df_raw[1], errors='coerce')
    df['Na']   = pd.to_numeric(df_raw[2], errors='coerce')
    df['Capacity'] = pd.to_numeric(df_raw[3], errors='coerce')
    df['Volume']   = pd.to_numeric(df_raw[4], errors='coerce')
    df['Mu']   = pd.to_numeric(df_raw[5], errors='coerce')
    
    df.dropna(inplace=True)

    numerator = df['PE'] - E_HOST_DEEPMD - (df['Na'] * E_BULK_NA_PER_ATOM_DEEPMD)
    denominator = df['Na']
    df['E_int'] = np.where(denominator > 0, numerator / denominator, np.nan)
    df['Strain'] = (df['Volume'] - MANUAL_V0) / MANUAL_V0 * 100

    # ---------------------------------------------------------
    # [Station 2: 數據展開與排序]
    # ---------------------------------------------------------
    dense_data = []
    unique_mus = sorted(df['Mu'].unique())
    for mu in unique_mus:
        sub_df = df[df['Mu'] == mu].sort_values(by='Loop')
        if len(sub_df) < 10: continue
        start_idx = int(len(sub_df) * 0.5)
        equilibrated_data = sub_df.iloc[start_idx:].copy()
        dense_data.append(equilibrated_data)

    plot_df = pd.concat(dense_data)
    plot_df.sort_values(by='Capacity', inplace=True)

    # ---------------------------------------------------------
    # [Station 3: 平滑化 (The Polishing Station)]
    # ---------------------------------------------------------
    plot_df['E_int_Smooth'] = plot_df['E_int'].rolling(window=SMOOTH_WINDOW, center=True).mean()
    plot_df['Strain_Smooth'] = plot_df['Strain'].rolling(window=SMOOTH_WINDOW, center=True).mean()

    # ---------------------------------------------------------
    # [Station 4: 繪圖 (Pro Style)]
    # ---------------------------------------------------------
    fig, ax1 = plt.subplots(figsize=(8, 6))

    x = plot_df['Capacity']
    
    # 配色優化 (Academic Colors)
    color_eng = '#00429d'   # 深海藍 (更沈穩)
    color_strain = '#d62728' # 磚紅色 (經典且對比強)

    # --- 左軸: Intercalation Energy ---
    # 1. 背景雲 (原始數據) - alpha 極低
    ax1.plot(x, plot_df['E_int'], 'o', color=color_eng, markersize=1, alpha=0.1, label='_nolegend_')
    
    # 2. 平滑曲線 (主角) - 不寫 Moving Average，只寫物理量
    ax1.plot(x, plot_df['E_int_Smooth'], '-', color=color_eng, linewidth=2, label='Binding Energy')
    
    ax1.set_xlabel(r'Capacity (mAhg$^{-1}$)', fontsize=14, fontweight='bold')
    ax1.set_ylabel('Binding Energy (eV)', color=color_eng, fontsize=14, fontweight='bold')
    ax1.tick_params(axis='y', labelcolor=color_eng, labelsize=12, width=2)
    
    # 邊框加粗並變色
    ax1.spines['left'].set_color(color_eng)
    ax1.spines['left'].set_linewidth(2)
    ax1.spines['bottom'].set_linewidth(2)
    ax1.spines['top'].set_linewidth(2)

    # --- 右軸: Volume Strain ---
    ax2 = ax1.twinx()
    
    # 1. 背景雲
    ax2.plot(x, plot_df['Strain'], 's', color=color_strain, markersize=1, alpha=0.1, label='_nolegend_')
    
    # 2. 平滑曲線 (虛線)
    ax2.plot(x, plot_df['Strain_Smooth'], '--', color=color_strain, linewidth=2, label='Volume Expansion')

    ax2.set_ylabel('Volume Expansion (%)', color=color_strain, fontsize=14, fontweight='bold', rotation=270, labelpad=20)
    ax2.tick_params(axis='y', labelcolor=color_strain, labelsize=12, width=2)
    
    ax2.spines['right'].set_color(color_strain)
    ax2.spines['right'].set_linewidth(2)
    ax2.spines['top'].set_visible(False)

    # 統一圖例
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper center', fontsize=12, frameon=True)

    plt.tight_layout()
    plt.savefig('6F-HBC_Publication_Ready.png', dpi=300)
    print("🎉 最終發表級圖表已生成: 6F-HBC_Publication_Ready.png")
    plt.show()

except Exception as e:
    print(f"❌ 發生錯誤: {e}")