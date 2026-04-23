import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 設定學術字體
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']

# ---------------------------------------------------------
# [Station 0: 參數設定]
# ---------------------------------------------------------
E_HOST_DEEPMD = -14590.797
E_BULK_NA_PER_ATOM_DEEPMD = -1.5295925
filename = "F_all_gcmc_data.txt"

try:
    # ---------------------------------------------------------
    # [Station 1: 讀取與前處理]
    # ---------------------------------------------------------
    # 強制讀取所有欄位，確保不漏
    df_raw = pd.read_csv(filename, sep=r'\s+', header=None, names=range(10), on_bad_lines='skip')
    
    df = pd.DataFrame()
    # 欄位對應 (Loop, PE, Na, Capacity, Volume, Mu)
    df['Loop'] = pd.to_numeric(df_raw[0], errors='coerce')
    df['PE']   = pd.to_numeric(df_raw[1], errors='coerce')
    df['Na']   = pd.to_numeric(df_raw[2], errors='coerce')
    df['Capacity'] = pd.to_numeric(df_raw[3], errors='coerce')
    df['Mu']   = pd.to_numeric(df_raw[5], errors='coerce')
    
    df.dropna(subset=['Loop', 'PE', 'Na', 'Capacity', 'Mu'], inplace=True)

    # 計算 E_int
    numerator = df['PE'] - E_HOST_DEEPMD - (df['Na'] * E_BULK_NA_PER_ATOM_DEEPMD)
    denominator = df['Na']
    df['E_int'] = np.where(denominator > 0, numerator / denominator, np.nan)

    # ---------------------------------------------------------
    # [Station 2: 統計濃縮 (The Executive Summary Logic)]
    # ---------------------------------------------------------
    unique_mus = sorted(df['Mu'].unique())
    results = []

    for mu in unique_mus:
        # 取出該 mu 的所有數據
        sub_df = df[df['Mu'] == mu].sort_values(by='Loop')
        n_points = len(sub_df)
        
        if n_points < 2: continue
        
        # [核心邏輯] 只取後 50% (Equilibrium State)
        start_idx = int(n_points * 0.5)
        equilibrated_data = sub_df.iloc[start_idx:]
        
        # 計算平均值與標準差 (誤差棒)
        avg_capacity = equilibrated_data['Capacity'].mean()
        std_capacity = equilibrated_data['Capacity'].std()
        
        avg_e_int = equilibrated_data['E_int'].mean()
        std_e_int = equilibrated_data['E_int'].std()

        results.append({
            'Mu': mu,
            'Avg_Capacity': avg_capacity,
            'Avg_E_int': avg_e_int,
            'Std_Capacity': std_capacity,
            'Std_E_int': std_e_int
        })

    results_df = pd.DataFrame(results)
    
    # ---------------------------------------------------------
    # [Station 3: 雙軸繪圖 (Dual-Axis Plot)]
    # ---------------------------------------------------------
    fig, ax1 = plt.subplots(figsize=(8, 6))

    x = results_df['Mu']

    # --- 左軸: Capacity (Blue) ---
    color_cap = '#1f77b4' # 經典藍
    ax1.set_xlabel(r'Chemical Potential ($\mu$) [eV]', fontsize=14, fontweight='bold')
    ax1.set_ylabel('Average Capacity [mAh/g]', color=color_cap, fontsize=14, fontweight='bold')
    
    # 畫帶有誤差棒的折線圖
    lns1 = ax1.errorbar(x, results_df['Avg_Capacity'], yerr=results_df['Std_Capacity'], 
                 fmt='o-', color=color_cap, linewidth=2, markersize=8, 
                 capsize=5, label='Avg. Capacity', alpha=0.9)
    
    ax1.tick_params(axis='y', labelcolor=color_cap, labelsize=12)
    ax1.tick_params(axis='x', labelsize=12)
    ax1.grid(True, linestyle='--', alpha=0.3)

    # --- 右軸: Intercalation Energy (Red) ---
    ax2 = ax1.twinx()  # 共享 X 軸
    color_eng = '#d62728' # 經典紅
    ax2.set_ylabel(r'Avg. Intercalation Energy ($E_{int}$) [eV]', color=color_eng, fontsize=14, fontweight='bold')
    
    lns2 = ax2.errorbar(x, results_df['Avg_E_int'], yerr=results_df['Std_E_int'], 
                 fmt='s--', color=color_eng, linewidth=2, markersize=8, 
                 capsize=5, label=r'Avg. $E_{int}$', alpha=0.9)
    
    ax2.tick_params(axis='y', labelcolor=color_eng, labelsize=12)

    # --- 美化與輸出 ---
    #plt.title('6F-HBC Adsorption Isotherm & Energetics', fontsize=18, fontweight='bold', pad=20)
    plt.tight_layout()
    
    plt.savefig('6F-HBC_capacity_mu.png', dpi=300)
    print("🎉 終極圖表已生成: 6F-HBC_capacity_mu.png")
    plt.show()

except Exception as e:
    print(f"❌ 發生錯誤: {e}")