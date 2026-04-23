# plot_capacity_mu.py
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import settings  # 🌟 引入中央大腦

# ==========================================
# [Station 0: 總控台 (唯一需要修改的地方)]
# ==========================================
TARGET = "6Cl-HBC"  # 👈 輸入 "6F-HBC" 或 "6Cl-HBC" 即可切換
# ==========================================

# 1. 注入全域字體與美學設定
settings.apply_academic_style()

# 2. 向中央大腦索取該材料的參數
params = settings.MATERIALS[TARGET]
filename = params["filename"]
E_HOST_DEEPMD = params["E_HOST"]
E_BULK_NA_PER_ATOM_DEEPMD = settings.E_BULK_NA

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
    df['Mu']   = pd.to_numeric(df_raw[8], errors='coerce')
    
    df.dropna(subset=['Loop', 'PE', 'Na', 'Capacity', 'Mu'], inplace=True)

    numerator = df['PE'] - E_HOST_DEEPMD - (df['Na'] * E_BULK_NA_PER_ATOM_DEEPMD)
    denominator = df['Na']
    df['E_int'] = np.where(denominator > 0, numerator / denominator, np.nan)

    # ---------------------------------------------------------
    # [Station 2: 統計濃縮]
    # ---------------------------------------------------------
    unique_mus = sorted(df['Mu'].unique())
    results = []

    for mu in unique_mus:
        sub_df = df[df['Mu'] == mu].sort_values(by='Loop')
        n_points = len(sub_df)
        if n_points < 2: continue
        
        # 只取後 50%
        equilibrated_data = sub_df.iloc[int(n_points * 0.5):]
        
        results.append({
            'Mu': mu,
            'Avg_Capacity': equilibrated_data['Capacity'].mean(),
            'Avg_E_int': equilibrated_data['E_int'].mean(),
            'Std_Capacity': equilibrated_data['Capacity'].std(),
            'Std_E_int': equilibrated_data['E_int'].std()
        })

    results_df = pd.DataFrame(results)
    
    # ---------------------------------------------------------
    # [Station 3: 雙軸繪圖]
    # ---------------------------------------------------------
    fig, ax1 = plt.subplots(figsize=settings.PLOT_CONFIG["figsize"])
    x = results_df['Mu']

    color_cap = params.get("color_cap", "#1f77b4") # 從 settings 讀取或給預設值
    color_eng = params.get("color_strain", "#d62728") # 使用紅色系代表能量

    # 左軸: Capacity
    ax1.set_xlabel(r'Chemical Potential ($\mu$) [eV]', fontweight='bold')
    ax1.set_ylabel('Average Capacity [mAh/g]', color=color_cap, fontweight='bold')
    
    ax1.errorbar(x, results_df['Avg_Capacity'], yerr=results_df['Std_Capacity'], 
                 fmt='o-', color=color_cap, linewidth=2, markersize=8, 
                 capsize=5, label='Avg. Capacity', alpha=0.9)
    
    ax1.tick_params(axis='y', labelcolor=color_cap)
    ax1.grid(True, linestyle='--', alpha=0.3)

    # 右軸: Binding Energy (已修正標籤)
    ax2 = ax1.twinx()  
    ax2.set_ylabel(r'Avg. Binding Energy ($E_{b}$) [eV]', color=color_eng, fontweight='bold')
    
    ax2.errorbar(x, results_df['Avg_E_int'], yerr=results_df['Std_E_int'], 
                 fmt='s--', color=color_eng, linewidth=2, markersize=8, 
                 capsize=5, label=r'Avg. $E_{b}$', alpha=0.9)
    
    ax2.tick_params(axis='y', labelcolor=color_eng)

    plt.tight_layout()
    fmt = settings.PLOT_CONFIG["format"]
    output_file = f'{TARGET}_capacity_mu.{fmt}'

    plt.savefig(output_file, 
                format=fmt,
                dpi=settings.PLOT_CONFIG["dpi"], 
                bbox_inches=settings.PLOT_CONFIG["bbox_inches"])
    print(f"🎉 終極圖表已自動生成: {output_file}")
    plt.show()

except Exception as e:
    print(f"❌ 發生錯誤: {e}")