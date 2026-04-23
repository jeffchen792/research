import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ===========================
# 1. 檔案讀取與解析 (跳過 .xyz 的前兩行)
# ===========================
INPUT_FILE = "6Cl_HBC_PES_Fixed.xyz"
print(f"Reading data from {INPUT_FILE}...")

with open(INPUT_FILE, "r") as f:
    lines = f.readlines()[2:]  # 跳過前兩行系統標頭

# 將數據拆解並放入 DataFrame
data = []
for line in lines:
    parts = line.split()
    data.append([parts[0], float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])])

df = pd.DataFrame(data, columns=['type', 'x', 'y', 'z', 'pe'])
print(f"Total atoms loaded: {len(df)}")

# ===========================
# 2. 萃取骨架與篩選鈉原子切片
# ===========================
# 抓取第一幀的分子骨架 (碳與氟)
c_df = df[df['type'] == 'C']
cl_df = df[df['type'] == 'Cl']

# 設定你要觀察的 Z 軸切片高度 (這份檔案有 1.7, 2.1, 2.5, 2.9... 等高度)
# 這裡我們取 Z = 1.7 示範 (通常能量最低)
TARGET_Z = 4


# 篩選條件：只要 Na，且高度符合 TARGET_Z，且能量小於 0 (剔除極高排斥能)
df_na = df[(df['type'] == 'Na') & (np.isclose(df['z'], TARGET_Z, atol=0.1)) & (df['pe'] <= 4.6)]
print(f"Valid Na points for Z={TARGET_Z}: {len(df_na)}")

x = df_na['x'].values
y = df_na['y'].values
pe = df_na['pe'].values

# ===========================
# 3. 繪製 2D 等高線圖與骨架疊加
# ===========================
fig, ax = plt.subplots(figsize=(10, 8))

# 畫 2D 能量等高線 (類似助理的 plot_trisurf，但這是 2D 版)
# cmap='magma' 讓低能量(深井)呈現暗色，高能量呈現亮色
contour = ax.tricontourf(x, y, pe, levels=np.linspace(-1.0, 0, 60), cmap='magma', extend='both')

# 加入 Colorbar (標示精準的 eV 單位)
cbar = fig.colorbar(contour, ax=ax, shrink=0.8)
cbar.set_label('Adsorption Potential Energy (eV)', fontsize=14, fontweight='bold')

# 💡【精華步驟】：將骨架精準對齊疊加在 PES 上
ax.scatter(c_df['x'], c_df['y'], c='black', s=20, alpha=0.6, edgecolors='none', zorder=4, label='Carbon')
ax.scatter(cl_df['x'], cl_df['y'], c='cyan', s=80, edgecolors='black', linewidths=1.5, zorder=5, label='Chlorine')

# 圖表美化
ax.set_title(f'2D Adsorption PES of 6Cl-HBC (Z = {TARGET_Z} Å)', fontsize=18, fontweight='bold', pad=15)
ax.set_xlabel('X Coordinate (Å)', fontsize=14, fontweight='bold')
ax.set_ylabel('Y Coordinate (Å)', fontsize=14, fontweight='bold')
ax.axis('equal') # 確保分子不會變形
ax.legend(loc='upper right', framealpha=0.8)

plt.tight_layout()
plt.savefig(f"Cl_PES_Contour_Z_{TARGET_Z}.png", dpi=300, bbox_inches='tight')
print("🎉 學術級 2D PES 繪製完成！")
plt.show()