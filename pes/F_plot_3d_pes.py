import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ===========================
# 1. 檔案讀取與解析 (跳過 .xyz 的前兩行)
# ===========================
INPUT_FILE = "6F_HBC_PES_Fixed.xyz"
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
f_df = df[df['type'] == 'F']

# 設定你要觀察的 Z 軸切片高度 (這份檔案有 1.7, 2.1, 2.5, 2.9... 等高度)
# 這裡我們取 Z = 1.7 示範 (通常能量最低)
TARGET_Z = 4.0


# 篩選條件：只要 Na，且高度符合 TARGET_Z，且能量小於 0 (剔除極高排斥能)
df_na = df[(df['type'] == 'Na') & (np.isclose(df['z'], TARGET_Z, atol=0.1)) & (df['pe'] <= 4.6)]
print(f"Valid Na points for Z={TARGET_Z}: {len(df_na)}")

x = df_na['x'].values
y = df_na['y'].values
pe = df_na['pe'].values
# ===========================
# 3. 繪製 3D 能量曲面圖與骨架投影
# ===========================
print("開始繪製 3D PES 曲面圖...")

# 建立 3D 畫布
fig = plt.figure(figsize=(12, 9))
ax = fig.add_subplot(111, projection='3d') # 宣告為 3D 座標軸

# 1. 繪製 3D 能量山谷曲面 (使用 plot_trisurf)
# cmap='magma' 維持原本色系，antialiased=True 讓曲面更滑順
surf = ax.plot_trisurf(x, y, pe, cmap='magma', vmin=-1.0, vmax=0.0, 
                       linewidth=0, antialiased=True, alpha=0.85)

# 加入 Colorbar
cbar = fig.colorbar(surf, ax=ax, shrink=0.6, pad=0.1)
cbar.set_label('Adsorption Potential Energy (eV)', fontsize=12, fontweight='bold')

# 2. 💡【精華步驟】：將分子骨架投影在 3D 圖的「最底部」
# 計算能量最小值，並往下偏移一點點作為投影平面，避免被山谷擋住
z_projection = np.min(pe) - 0.5 

# 畫出碳與氟原子 (強制將它們的 Z 座標設定為 z_projection)
ax.scatter(c_df['x'], c_df['y'], np.full(len(c_df), z_projection), 
           c='black', s=15, alpha=0.5, edgecolors='none', label='Carbon')
ax.scatter(f_df['x'], f_df['y'], np.full(len(f_df), z_projection), 
           c='cyan', s=60, edgecolors='black', linewidths=1.0, label='Fluorine')

# 3. 圖表視角與美化
ax.set_title(f'3D Adsorption PES of 6F-HBC (Z = {TARGET_Z} Å)', fontsize=18, fontweight='bold', pad=20)
ax.set_xlabel('X Coordinate (Å)', fontsize=12, fontweight='bold')
ax.set_ylabel('Y Coordinate (Å)', fontsize=12, fontweight='bold')
ax.set_zlabel('Energy (eV)', fontsize=12, fontweight='bold')

# 設定初始觀看視角 (仰角 elev, 方位角 azim)
ax.view_init(elev=20, azim=-30) 

ax.legend(loc='upper right', framealpha=0.8)

plt.tight_layout()
plt.savefig(f"PES_3D_Surface_Z_{TARGET_Z}.png", dpi=300, bbox_inches='tight')
print("🎉 學術級 3D PES 繪製完成！")
plt.show()