# -*- coding: utf-8 -*-
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ===========================
# 1. 定義共用的資料讀取與過濾函式
# ===========================
def load_pes_data(filename, dopant_type, target_z, max_pe=4.6):
    """讀取 xyz 檔案，萃取碳骨架、取代基(F/Cl)與特定 Z 高度的 Na 能量數據"""
    print(f"Reading data from {filename}...")
    with open(filename, "r") as f:
        lines = f.readlines()[2:]  # 跳過前兩行標頭

    data = []
    for line in lines:
        parts = line.split()
        data.append([parts[0], float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])])

    df = pd.DataFrame(data, columns=['type', 'x', 'y', 'z', 'pe'])
    
    # 分離骨架數據
    c_df = df[df['type'] == 'C']
    dopant_df = df[df['type'] == dopant_type]
    
    # 篩選 Na 數據
    df_na = df[(df['type'] == 'Na') & (np.isclose(df['z'], target_z, atol=0.1)) & (df['pe'] <= max_pe)]
    
    return c_df, dopant_df, df_na

# ===========================
# 2. 參數設定與資料載入
# ===========================
TARGET_Z = 4
CONTOUR_LEVELS = np.linspace(-1.0, 0, 60)

# 載入 6F-HBC 與 6Cl-HBC 數據
c_df_F, f_df, na_df_F = load_pes_data("6F_HBC_PES_Fixed.xyz", "F", TARGET_Z)
c_df_Cl, cl_df, na_df_Cl = load_pes_data("6Cl_HBC_PES_Fixed.xyz", "Cl", TARGET_Z)

# ===========================
# 3. 繪製雙拼子圖與共用 Colorbar
# ===========================
fig, axes = plt.subplots(nrows=1, ncols=2, figsize=(16, 7))

# --- 子圖 1: 6F-HBC ---
ax1 = axes[0]
contour1 = ax1.tricontourf(na_df_F['x'].values, na_df_F['y'].values, na_df_F['pe'].values, 
                           levels=CONTOUR_LEVELS, cmap='magma', extend='both')

# 碳骨架 (灰色浮水印)
ax1.scatter(c_df_F['x'], c_df_F['y'], c='gray', s=15, alpha=0.25, edgecolors='none', zorder=4, label='Carbon')
# 氟原子 (配合 3D 圖的矢車菊藍)
ax1.scatter(f_df['x'], f_df['y'], c='cornflowerblue', s=80, edgecolors='black', linewidths=1.5, zorder=5, label='Fluorine')

# 💡 標題簡化，移除層間距與多餘資訊
ax1.set_title('6F-HBC', fontsize=18, fontweight='bold', pad=15)
ax1.set_xlabel('X Coordinate (Å)', fontsize=14, fontweight='bold')
ax1.set_ylabel('Y Coordinate (Å)', fontsize=14, fontweight='bold')
ax1.axis('equal')
ax1.legend(loc='upper right', framealpha=0.8)

# --- 子圖 2: 6Cl-HBC ---
ax2 = axes[1]
contour2 = ax2.tricontourf(na_df_Cl['x'].values, na_df_Cl['y'].values, na_df_Cl['pe'].values, 
                           levels=CONTOUR_LEVELS, cmap='magma', extend='both')

# 碳骨架 (灰色浮水印)
ax2.scatter(c_df_Cl['x'], c_df_Cl['y'], c='gray', s=15, alpha=0.25, edgecolors='none', zorder=4, label='Carbon')
# 氯原子 (配合 3D 圖的粉綠色)
ax2.scatter(cl_df['x'], cl_df['y'], c='lightgreen', s=80, edgecolors='black', linewidths=1.5, zorder=5, label='Chlorine')

# 💡 標題簡化，移除層間距與多餘資訊
ax2.set_title('6Cl-HBC', fontsize=18, fontweight='bold', pad=15)
ax2.set_xlabel('X Coordinate (Å)', fontsize=14, fontweight='bold')
ax2.axis('equal')
ax2.legend(loc='upper right', framealpha=0.8)

# ===========================
# 4. 加入共用 Colorbar
# ===========================
cbar = fig.colorbar(contour1, ax=axes.ravel().tolist(), shrink=0.85, aspect=20, pad=0.03)
cbar.set_label('Adsorption Potential Energy (eV)', fontsize=14, fontweight='bold')

# 💡 已移除整張圖的總大標題 (Suptitle)

# 儲存與顯示
plt.savefig(f"Combined_PES_Contour_Clean.png", dpi=300, bbox_inches='tight')
print("🎉 乾淨版學術雙拼 PES 組圖繪製完成！")
plt.show()