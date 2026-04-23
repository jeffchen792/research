# plot_capacity_all.py
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import matplotlib
import numpy as np
import settings  # 🌟 引入中央大腦
import sys
from pathlib import Path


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

try:
    # ---------------------------------------------------------
    # [Station 1: 讀取數據]
    # ---------------------------------------------------------
    df_raw = pd.read_csv(filename, sep=r'\s+', header=None, names=range(10), on_bad_lines='skip')
    df = pd.DataFrame()
    df['Loop'] = pd.to_numeric(df_raw[0], errors='coerce')
    df['Capacity'] = pd.to_numeric(df_raw[3], errors='coerce')
    df['Mu'] = pd.to_numeric(df_raw[8], errors='coerce')
    df.dropna(inplace=True)
    
    # ---------------------------------------------------------
    # [Station 2: 時序焊接與分段]
    # ---------------------------------------------------------
    unique_mus = sorted(df['Mu'].unique())
    segments = [] 
    current_loop_offset = 0

    for mu in unique_mus:
        sub_df = df[df['Mu'] == mu].sort_values(by='Loop')
        n_points = len(sub_df)
        if n_points == 0: continue

        shifted_loops = np.arange(1, n_points + 1) + current_loop_offset
        
        segments.append({
            'x': shifted_loops,
            'y': sub_df['Capacity'].values,
            'mu': mu,
            'start_idx': current_loop_offset
        })
        current_loop_offset += n_points

    # ---------------------------------------------------------
    # [Station 3: 美學繪圖]
    # ---------------------------------------------------------
    plt.figure(figsize=settings.PLOT_CONFIG["figsize"])

    try:
        colormap = matplotlib.colormaps['plasma'].resampled(len(segments))
    except AttributeError:
        colormap = cm.get_cmap('plasma', len(segments))

    for i, seg in enumerate(segments):
        color = colormap(i) 
        plt.plot(seg['x'], seg['y'], color=color, linewidth=1.5, alpha=0.9)
        
        if i > 0:
            prev_seg = segments[i-1]
            plt.plot([prev_seg['x'][-1], seg['x'][0]], 
                     [prev_seg['y'][-1], seg['y'][0]], 
                     color=color, linewidth=1.5, alpha=0.9)

        if i < len(segments) - 1:
            plt.axvline(x=seg['x'][-1], color='gray', linestyle=':', alpha=0.3)

    # 設定 Colorbar
    sm = plt.cm.ScalarMappable(cmap=colormap, norm=plt.Normalize(vmin=min(unique_mus), vmax=max(unique_mus)))
    sm.set_array([])
    cbar = plt.colorbar(sm, ax=plt.gca(), pad=0.02)
    cbar.set_label(r'Chemical Potential ($\mu$)', fontweight='bold')

    plt.xlabel('Loop', fontweight='bold')
    plt.ylabel('Capacity (mAh/g)', fontweight='bold')
    plt.grid(True, linestyle='--', alpha=0.3)
    plt.tight_layout()
    fmt = settings.PLOT_CONFIG["format"]
    output_file = f'{TARGET}_capacity_all.{fmt}'

    plt.savefig(output_file, 
                format=fmt,
                dpi=settings.PLOT_CONFIG["dpi"], 
                bbox_inches=settings.PLOT_CONFIG["bbox_inches"])
    print(f"✅ 圖片已自動生成：{output_file}")
    plt.show()

except FileNotFoundError:
    print(f"❌ 找不到檔案: {filename}")
except Exception as e:
    print(f"❌ 發生錯誤: {e}")